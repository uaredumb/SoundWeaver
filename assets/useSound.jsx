/**
 * SoundWeaver -- React integration
 * -------------------------------------------------------------
 * Real, pre-recorded sound effects for UI interactions.
 * NO synthesis, NO Tone.js, NO Web Audio oscillators -- this
 * module ONLY plays real audio files via the HTMLAudioElement API.
 *
 * Exposes:
 *   <SoundProvider>            -- app-level provider (volume, mute, preload)
 *   useSound(soundId, opts)    -- play a single labeled sound
 *   useSoundControls()         -- volume / mute / enabled controls
 *
 * Sound IDs must exist in reference/sound-library.json.
 */

import {
  createContext,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
  useCallback,
} from "react";

/**
 * The sound map: { [id]: url }.
 * `url` may be:
 *   - a bundled asset import (recommended)         e.g. import click from "./sounds/click-soft-tap.mp3"
 *   - a public path                                e.g. "/sounds/click-soft-tap.mp3"
 *   - a self-contained data URI (base64 inlined)   e.g. "data:audio/mpeg;base64,..."
 * Inline base64 is preferred when you want zero external hosting/CORS issues.
 */
const SoundContext = createContext(null);

const STORAGE_KEY = "soundweaver:prefs";

function loadPrefs() {
  if (typeof window === "undefined") return {};
  try {
    return JSON.parse(window.localStorage.getItem(STORAGE_KEY) || "{}");
  } catch {
    return {};
  }
}

function savePrefs(prefs) {
  if (typeof window === "undefined") return;
  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(prefs));
  } catch {
    /* storage unavailable -- fail silent */
  }
}

/** Detect the user's reduced-motion / reduced-sound intent. */
function prefersReducedMotion() {
  if (typeof window === "undefined" || !window.matchMedia) return false;
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

export function SoundProvider({
  soundMap,
  volumeMap = {},
  children,
  defaultVolume = 0.5,
  defaultEnabled = true,
  preload = true,
  respectReducedMotion = true,
}) {
  const persisted = loadPrefs();

  const [masterVolume, setMasterVolume] = useState(
    persisted.masterVolume ?? defaultVolume
  );
  const [muted, setMuted] = useState(persisted.muted ?? false);
  const [enabled, setEnabled] = useState(
    persisted.enabled ?? (respectReducedMotion ? !prefersReducedMotion() : defaultEnabled)
  );

  // Pool of preloaded, reusable Audio elements keyed by sound id.
  const poolRef = useRef({});

  // Preload real audio files once.
  useEffect(() => {
    if (!preload || typeof Audio === "undefined") return;
    Object.entries(soundMap || {}).forEach(([id, url]) => {
      if (poolRef.current[id]) return;
      const audio = new Audio();
      audio.preload = "auto";
      audio.src = url;
      poolRef.current[id] = audio;
    });
  }, [soundMap, preload]);

  useEffect(() => {
    savePrefs({ masterVolume, muted, enabled });
  }, [masterVolume, muted, enabled]);

  const play = useCallback(
    (id, { volume, rate = 1 } = {}) => {
      if (!enabled || muted) return;
      if (typeof Audio === "undefined") return;
      const url = soundMap?.[id];
      if (!url) {
        if (process.env.NODE_ENV !== "production") {
          console.warn(`[SoundWeaver] Unknown sound id "${id}". Check the manifest.`);
        }
        return;
      }
      // Clone so rapid retriggers overlap cleanly instead of cutting off.
      const base = poolRef.current[id];
      const node = base ? base.cloneNode(true) : new Audio(url);
      const perSound = volume ?? volumeMap[id] ?? 0.5;
      node.volume = Math.min(1, Math.max(0, perSound * masterVolume));
      node.playbackRate = rate;
      // play() returns a promise that rejects if the user hasn't interacted yet.
      const p = node.play();
      if (p && typeof p.catch === "function") p.catch(() => {});
    },
    [enabled, muted, masterVolume, soundMap, volumeMap]
  );

  const value = useMemo(
    () => ({
      play,
      masterVolume,
      setMasterVolume,
      muted,
      setMuted,
      toggleMute: () => setMuted((m) => !m),
      enabled,
      setEnabled,
    }),
    [play, masterVolume, muted, enabled]
  );

  return <SoundContext.Provider value={value}>{children}</SoundContext.Provider>;
}

/**
 * useSound(id, opts) -> play()
 * `opts.volume` overrides the manifest's recommendedVolume for this call site.
 *
 * Example:
 *   const playClick = useSound("click-crisp-primary", { volume: 0.45 });
 *   <button onClick={playClick}>Continue</button>
 */
export function useSound(id, opts = {}) {
  const ctx = useContext(SoundContext);
  if (!ctx) {
    throw new Error("useSound must be used within a <SoundProvider>.");
  }
  const { play } = ctx;
  return useCallback(() => play(id, opts), [play, id, opts.volume, opts.rate]);
}

/** Controls for a settings panel: volume slider + mute toggle + enable switch. */
export function useSoundControls() {
  const ctx = useContext(SoundContext);
  if (!ctx) {
    throw new Error("useSoundControls must be used within a <SoundProvider>.");
  }
  const { masterVolume, setMasterVolume, muted, toggleMute, enabled, setEnabled } = ctx;
  return { masterVolume, setMasterVolume, muted, toggleMute, enabled, setEnabled };
}
