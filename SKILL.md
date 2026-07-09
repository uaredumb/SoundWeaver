---
name: soundweaver
description: >-
  Adds high-quality, contextual sound effects to web projects. Use when the user
  wants to add UI sounds, sound effects, audio feedback, click/hover/success
  sounds, "make it feel tactile", audio UX, or a useSound hook to a React or
  vanilla web app. SoundWeaver ships 52 ready-to-play, self-contained sounds
  (bundled as real WAV files and as inline base64) plus a richly labeled library
  so the AI can pick the right sound per interaction. It plays only real,
  pre-rendered audio files -- NO runtime synthesis, NO Tone.js, NO Web Audio
  oscillators.
license: MIT
metadata:
  version: 2.0.0
  category: web-development
  keywords:
    - sound effects
    - ui sounds
    - audio ux
    - useSound
    - react hook
    - microinteractions
---

# SoundWeaver

SoundWeaver adds tasteful, contextual sound effects to web projects. It ships a
**built-in library of 52 ready-to-play sounds**, reasons over rich textual labels
to match each UI interaction to the best sound, and generates clean integration
code (React hook preferred, vanilla JS fallback) with volume control, a global
mute toggle, preloading, and accessibility built in.

## It works out of the box (read this first)

Earlier versions shipped labels but **no audio**, so nothing played. That is
fixed. The sounds now live in the package two ways:

1. **Real WAV files** in `assets/sounds/` (52 files, ~900 KB total).
2. **Inline base64** in `assets/sounds.inline.js` as `SOUND_MAP` -- fully
   self-contained, so there are **no missing-file or hosting problems**. This is
   the recommended way to wire it up because it cannot 404.

```jsx
import { SOUND_MAP } from "./soundweaver/sounds.inline.js";
// pass SOUND_MAP straight into <SoundProvider soundMap={SOUND_MAP}> -- done.
```

If a user reports "buggy" or "clicky" sounds, the usual causes are (a) missing
files -- use the inline `SOUND_MAP`; (b) playing before a user gesture -- the
provided code already handles the browser autoplay block; (c) abrupt start/stop
clicks -- every built-in sound is pre-rendered with fade-in/out envelopes so this
does not happen.

## Audio policy: real, pre-rendered files only

- The app **only ever plays real audio files** (WAV/MP3/OGG, or those files
  inlined as base64). Playback uses `HTMLAudioElement`.
- **No runtime synthesis in the app.** Never use Tone.js, Web Audio API
  oscillators/synths, or any AI audio generation at runtime. Do not suggest them.
- The 52 built-ins are **pre-rendered offline** (see `scripts/generate_sounds.py`)
  into ordinary WAV assets. Once rendered they are real files -- there is no live
  synthesis. You may re-render or, better, **swap in recorded CC0 files** (Kenney
  Interface Sounds, Google Material Product Sounds) for even more organic
  character; just replace the file and update its labels.

## Why the rich labeling system exists

**You cannot hear audio.** The only way you can choose the right sound is by
reading the textual labels in the manifest. The labels are your ears. The quality
of this skill depends on (1) labels being accurate, specific and consistent, and
(2) you selecting strictly by reasoning over those labels.

## The sound library manifest

Canonical file: `reference/sound-library.json` (schema:
`reference/sound-library.schema.json`). Each entry describes one real file:

| Field | How you use it |
|---|---|
| `id` | kebab-case id used in code (`success-warm-chime`). |
| `file` / `format` | Real path + type. Must exist on disk or in `SOUND_MAP`. |
| `category` | click, tap, hover, toggle, select, success, error, warning, notification, message, transition, whoosh, swipe, pop, modal-open/close, delete, unlock, coin, loading-complete. |
| `tone` | soft, sharp, warm, bright, dark, neutral, crisp, muted. |
| `character` | subtle, impactful, clean, premium, minimal, playful, mechanical, organic, digital, tactile, airy, punchy. |
| `durationMs` / `durationBand` | Length. Short = safe for high-frequency events. |
| `intensity` | barely-there, low, medium, medium-high, high. |
| `energy` | Plain-language description of the sound's physical shape. |
| `feeling` | The emotional impression it gives the user. |
| `bestContexts` / `avoidContexts` | Concrete UI situations it fits / never use. |
| `recommendedVolume` | 0.0-1.0 default so nothing is jarring. |
| `source` / `license` | Provenance for a clean project. |

### The built-in 52 (by family)

- **Clicks/taps:** click-soft-tap, click-crisp-primary, click-deep, tap-ui-tick,
  tap-light, type-key
- **Hover:** hover-airy-brush, hover-soft
- **Toggle/checkbox:** toggle-switch-on/off, switch-hard-on/off,
  checkbox-check/uncheck
- **Select/nav:** select-item, nav-forward, nav-back, tab-switch
- **Success:** success-subtle-ping, success-warm-chime, success-celebrate,
  loading-complete-chord
- **Error/warning:** error-soft-thud, error-sharp-alert, warning-buzz,
  invalid-thunk, disabled-blip
- **Notification/message:** notification-gentle-bell, notification-ding,
  message-incoming-pop, message-sent-swish, mention-pop
- **Overlays/motion:** modal-open-rise, modal-close-fall, drawer-open/close,
  popover-pop, dropdown-open, transition-smooth-whoosh, whoosh-short, swipe,
  transition-glide, refresh
- **Delete:** delete-soft-swipe, trash-crumple
- **Reward/gamify:** coin-collect, coin-double, xp-up, confirm-unlock,
  achievement, level-up, pop-bubble

### How to select a sound (matching algorithm)

For each interactive element you decide to sonify:

1. **Classify the interaction** into a `category`.
2. **Read the desired register** from context (routine, celebratory, negative,
   playful, premium, high-frequency) -> maps to `feeling`, `character`, `tone`.
3. **Apply frequency constraints:** high-frequency events (hover, click, tap,
   keypress) need `barely-there`/`low` intensity and short duration. Reserve
   `medium-high`/`high` for rare, meaningful moments.
4. **Filter by `avoidContexts`.**
5. **Rank survivors** by match to `bestContexts` + `feeling`; prefer the softer
   option when unsure.
6. **Set volume** from `recommendedVolume`.

Justify each pick by quoting labels, e.g. *"Primary CTA ->
`click-crisp-primary` (character: premium, feeling: 'confident and high-end')."*

## Audio UX principles

- **Subtle by default.** Master volume ~0.5; individual sounds at their
  `recommendedVolume`.
- **Don't over-sonify.** Sonify meaningful moments (primary actions, state
  changes, success/error, notifications, destructive actions). Skip passive or
  bulk-repeated elements unless the product is explicitly playful.
- **Distinct events, distinct sounds** (on/off, sent/received, open/close).
- **Respect the user:** default to muted/reduced when
  `prefers-reduced-motion: reduce`; always expose a mute toggle + volume slider;
  persist the preference.
- **Never autoplay before a user gesture** (the code swallows the rejected
  promise).
- **Consistency > variety.** Reuse a small palette.

## Integration

### React (`assets/useSound.jsx`)

```jsx
import { SoundProvider, useSound, useSoundControls } from "./soundweaver/useSound";
import { SOUND_MAP } from "./soundweaver/sounds.inline.js"; // self-contained

function App() {
  return (
    <SoundProvider soundMap={SOUND_MAP} defaultVolume={0.5}>
      <Checkout />
      <SoundSettings />
    </SoundProvider>
  );
}

function Checkout() {
  const playPrimary = useSound("click-crisp-primary");
  const playSuccess = useSound("success-warm-chime");
  const playError = useSound("error-soft-thud");
  return (
    <button onClick={async () => {
      playPrimary();
      (await submit()) ? playSuccess() : playError();
    }}>Pay now</button>
  );
}

function SoundSettings() {
  const { masterVolume, setMasterVolume, muted, toggleMute } = useSoundControls();
  return (
    <>
      <button onClick={toggleMute} aria-pressed={muted}>
        {muted ? "Unmute" : "Mute"}
      </button>
      <input type="range" min="0" max="1" step="0.05" value={masterVolume}
             aria-label="Sound volume"
             onChange={(e) => setMasterVolume(Number(e.target.value))} />
    </>
  );
}
```

`useSound(id)` reads the manifest's `recommendedVolume` automatically; pass
`{ volume }` only to override. `useSoundControls()` gives
`{ masterVolume, setMasterVolume, muted, toggleMute, enabled, setEnabled }`.

### Vanilla JS (`assets/soundManager.js`)

```js
import { SoundManager } from "./soundweaver/soundManager.js";
import { SOUND_MAP } from "./soundweaver/sounds.inline.js";
const sfx = new SoundManager({ sounds: SOUND_MAP, volume: 0.5 });
saveBtn.addEventListener("click", () => sfx.play("success-subtle-ping"));
muteBtn.addEventListener("click", () => sfx.toggleMute());
```

### Try it: `test.html`

Open `test.html` (bundled) in a browser to hear every sound on a labeled button
grid, with a master volume slider and mute. Use this to confirm audio works and
to audition choices.

### Performance & accessibility

- Preload on mount; reuse/clone pooled `Audio` nodes so rapid events overlap
  cleanly instead of cutting off.
- Gate playback behind a user gesture; swallow the autoplay rejection.
- Honor `prefers-reduced-motion`; ship a visible mute + volume control; persist
  to `localStorage`.

## Workflows

### A. Add sounds to a web app
1. Detect framework and the meaningful interactions.
2. Build an interaction -> sound map with the matching algorithm; present it as a
   short table with justification.
3. Copy `useSound.jsx` (or `soundManager.js`) + `sounds.inline.js` in.
4. Wire chosen sounds into handlers/state changes.
5. Add the mute toggle + volume control.
6. Verify with `test.html`; check volumes and reduced-motion.

### B. Recommend without code changes
Produce the interaction -> sound table (id, why it fits citing labels,
recommended volume).

### C. Add / swap a sound
- **Swap in a recorded CC0 file:** drop the file in `assets/sounds/`, point the
  manifest `file` at it, update `format`, and re-label to match. Re-run
  `node scripts/build-inline-sounds.mjs` (or `python3 scripts/build_manifest.py`).
- **Regenerate a built-in:** edit the recipe in `scripts/generate_sounds.py`,
  re-run it, then rebuild the manifest/inline map.
- Always fill every required label field and keep pairs symmetric.

## Maintaining the labeled library

- **Labels are the product.** When a sound changes, update its labels.
- **Use the controlled vocabularies** for `tone`, `character`, `intensity`.
- **Every required field, every time.**
- **Keep pairs symmetric** (on/off, open/close, sent/received).
- **Track licensing** in `source`/`license`.

## Files in this skill

- `reference/sound-library.json` -- labeled manifest (52 sounds, source of truth).
- `reference/sound-library.schema.json` -- JSON Schema for validation.
- `assets/sounds/*.wav` -- the real audio files (52).
- `assets/sounds.inline.js` -- `SOUND_MAP` base64, self-contained (recommended).
- `assets/useSound.jsx` -- React provider + `useSound` + controls.
- `assets/soundManager.js` -- vanilla JS manager (volume, mute, preload).
- `scripts/generate_sounds.py` -- pre-renders the built-in WAVs (offline).
- `scripts/build_manifest.py` -- rebuilds manifest + inline map from the WAVs.
- `scripts/build-inline-sounds.mjs` -- inline any manifest files to base64.
- `test.html` -- click-to-play test board for every sound.
