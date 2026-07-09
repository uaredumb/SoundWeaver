/**
 * SoundWeaver -- Vanilla JS Sound Manager
 * -------------------------------------------------------------
 * Framework-agnostic manager for real, pre-recorded UI sounds.
 * Plays ONLY real audio files (mp3/ogg/wav/webm or inline base64
 * data URIs). It never synthesizes audio.
 *
 * Usage:
 *   import { SoundManager } from "./soundManager.js";
 *
 *   const sfx = new SoundManager({
 *     sounds: {
 *       "click-soft-tap":   "/sounds/click-soft-tap.mp3",
 *       "success-warm-chime": "data:audio/mpeg;base64,....",
 *     },
 *     volume: 0.5,
 *     preload: true,
 *   });
 *
 *   button.addEventListener("click", () => sfx.play("click-soft-tap", { volume: 0.35 }));
 *   muteBtn.addEventListener("click", () => sfx.toggleMute());
 */

const STORAGE_KEY = "soundweaver:prefs";

function readPrefs() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}");
  } catch {
    return {};
  }
}
function writePrefs(p) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(p));
  } catch {
    /* ignore */
  }
}
function reducedMotion() {
  return (
    typeof window !== "undefined" &&
    window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches
  );
}

export class SoundManager {
  constructor({
    sounds = {},
    volumes = {},
    volume = 0.5,
    enabled = true,
    preload = true,
    respectReducedMotion = true,
  } = {}) {
    const prefs = readPrefs();
    this.sounds = sounds;
    this.volumes = volumes; // id -> recommended 0..1
    this.pool = {};
    this.masterVolume = prefs.masterVolume ?? volume;
    this.muted = prefs.muted ?? false;
    this.enabled =
      prefs.enabled ?? (respectReducedMotion ? !reducedMotion() : enabled);

    if (preload) this.preloadAll();
  }

  preloadAll() {
    if (typeof Audio === "undefined") return;
    for (const [id, url] of Object.entries(this.sounds)) {
      if (this.pool[id]) continue;
      const a = new Audio();
      a.preload = "auto";
      a.src = url;
      this.pool[id] = a;
    }
  }

  register(id, url) {
    this.sounds[id] = url;
    if (typeof Audio !== "undefined") {
      const a = new Audio();
      a.preload = "auto";
      a.src = url;
      this.pool[id] = a;
    }
  }

  play(id, { volume, rate = 1 } = {}) {
    if (!this.enabled || this.muted) return;
    if (typeof Audio === "undefined") return;
    const url = this.sounds[id];
    if (!url) {
      console.warn(`[SoundWeaver] Unknown sound id "${id}".`);
      return;
    }
    const base = this.pool[id];
    const node = base ? base.cloneNode(true) : new Audio(url);
    const perSound = volume ?? this.volumes[id] ?? 0.5;
    node.volume = Math.min(1, Math.max(0, perSound * this.masterVolume));
    node.playbackRate = rate;
    const p = node.play();
    if (p && typeof p.catch === "function") p.catch(() => {});
  }

  setVolume(v) {
    this.masterVolume = Math.min(1, Math.max(0, v));
    this._persist();
  }
  setEnabled(on) {
    this.enabled = !!on;
    this._persist();
  }
  mute() {
    this.muted = true;
    this._persist();
  }
  unmute() {
    this.muted = false;
    this._persist();
  }
  toggleMute() {
    this.muted = !this.muted;
    this._persist();
    return this.muted;
  }

  _persist() {
    writePrefs({
      masterVolume: this.masterVolume,
      muted: this.muted,
      enabled: this.enabled,
    });
  }
}
