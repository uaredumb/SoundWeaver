# SoundWeaver 🔊

High-quality, contextual **real** sound effects for web projects — 52 ready-to-play,
self-contained UI sounds plus a richly labeled library and drop-in React / vanilla-JS
integration.

- **Works out of the box.** Sounds ship as real `.wav` files *and* inlined base64
  (`assets/sounds.inline.js`), so there are no missing-file or hosting problems.
- **No runtime synthesis.** Plays real, pre-rendered audio via `HTMLAudioElement` —
  no Tone.js, no Web Audio oscillators, no AI audio at runtime.
- **Click-free.** Every sound is rendered with fade-in/out envelopes.
- **Accessible.** Global mute, per-sound volumes, master volume, `prefers-reduced-motion`
  respected, preference persisted.

## Get it

```bash
git clone https://github.com/uaredumb/SoundWeaver.git
```

Or install it as a Claude Code plugin — see [Install as a Claude Code plugin](#install-as-a-claude-code-plugin) below.

## Demo

Open [`test.html`](./test.html) locally to hear all 52 sounds on a labeled grid
with a volume slider and mute.

The full marketing/demo site (interactive sound board grouped by category, usage
snippets, install guide) lives in the separate
[`soundweaver-site`](https://github.com/uaredumb/soundweaver-site) repo, kept
apart from this one so this repo stays a clean, installable skill package.

## Install as a Claude Code plugin

```
/plugin marketplace add uaredumb/SoundWeaver
/plugin install soundweaver@uaredumb
```

This registers the `uaredumb` marketplace (defined in
[`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json)) and installs the
`soundweaver` plugin (defined in [`.claude-plugin/plugin.json`](./.claude-plugin/plugin.json)),
which wraps the root [`SKILL.md`](./SKILL.md) so Claude Code picks it up automatically for
audio-UX work.

## Quick start (React)

```jsx
import { SoundProvider, useSound, useSoundControls } from "./assets/useSound.jsx";
import { SOUND_MAP, VOLUME_MAP } from "./assets/sounds.inline.js";

function App() {
  return (
    <SoundProvider soundMap={SOUND_MAP} volumeMap={VOLUME_MAP} defaultVolume={0.5}>
      <PayButton />
    </SoundProvider>
  );
}

function PayButton() {
  const click = useSound("click-crisp-primary");
  const success = useSound("success-warm-chime");
  const error = useSound("error-soft-thud");
  return (
    <button onClick={async () => { click(); (await submit()) ? success() : error(); }}>
      Pay now
    </button>
  );
}
```

## Quick start (vanilla JS)

```js
import { SoundManager } from "./assets/soundManager.js";
import { SOUND_MAP, VOLUME_MAP } from "./assets/sounds.inline.js";

const sfx = new SoundManager({ sounds: SOUND_MAP, volumes: VOLUME_MAP, volume: 0.5 });
saveBtn.addEventListener("click", () => sfx.play("success-subtle-ping"));
muteBtn.addEventListener("click", () => sfx.toggleMute());
```

## What's included

| Path | What it is |
|---|---|
| `assets/sounds/*.wav` | 52 real, pre-rendered sound files |
| `assets/sounds.inline.js` | `SOUND_MAP` + `VOLUME_MAP` (base64, self-contained) |
| `assets/useSound.jsx` | React `SoundProvider` + `useSound` + `useSoundControls` |
| `assets/soundManager.js` | Framework-agnostic sound manager |
| `reference/sound-library.json` | The labeled manifest (source of truth) |
| `reference/sound-library.schema.json` | JSON Schema for the manifest |
| `test.html` | Click-to-play board for every sound |
| `scripts/` | Regenerate sounds, manifest, inline map, and test page |
| `SKILL.md` | Claude / Claude Code skill definition |
| `.claude-plugin/plugin.json` | Plugin manifest (wraps `SKILL.md` for Claude Code) |
| `.claude-plugin/marketplace.json` | Marketplace catalog (`uaredumb`) so the plugin is installable |

## The 52 sounds

Clicks/taps, hover, toggles/checkboxes, select/nav, success, error/warning,
notification/message, modals/drawers/popovers, whoosh/swipe/transition, delete,
and gamification (coin, xp, unlock, achievement, level-up, pop). See
[`reference/sound-library.json`](./reference/sound-library.json) for the full
list with tone, character, duration, intensity, feeling, and recommended contexts.

## Regenerating / customizing

```bash
pip install numpy
python3 scripts/generate_sounds.py     # re-render the WAVs
python3 scripts/build_manifest.py       # rebuild manifest + inline map
python3 scripts/build_test_page.py      # rebuild test.html
```

Prefer recorded sounds? Drop a CC0 file (e.g. from
[Kenney Interface Sounds](https://kenney.nl/assets/interface-sounds)) into
`assets/sounds/`, update its labels in the manifest, and re-run `build_manifest.py`.

## License

MIT — see [LICENSE](./LICENSE). The bundled sounds are original, pre-rendered, and
free for commercial use. Any recorded sounds you swap in carry their own licenses.

## Also usable as a Claude skill

This repo doubles as a [Claude](https://claude.com) skill: `SKILL.md` at the root
lets Claude / Claude Code pick and wire up the right sounds automatically. Zip the
folder as `SoundWeaver.skill` to install it in Cowork.
