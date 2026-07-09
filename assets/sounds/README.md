# Sound Assets

This folder holds the 52 **real, pre-rendered** WAV files used by SoundWeaver.
They are generated offline by `scripts/generate_sounds.py` with fade-in/out
envelopes (so there are no clicks/pops) and are also inlined as base64 in
`assets/sounds.inline.js` for zero-setup, self-contained use.

## Swapping in recorded CC0 sounds (optional, for more organic character)

You can replace any WAV with a real recording from a CC0 pack:

- Kenney Interface Sounds (CC0): https://kenney.nl/assets/interface-sounds
- Google Material Product Sounds (CC-BY 4.0 -- attribution required):
  https://archive.org/details/material-design-sound-resources

Then: keep the same filename (or update `file` in the manifest), set the correct
`format`, update the labels to match the new sound, and re-run
`python3 scripts/build_manifest.py` (rebuilds the manifest + inline map).
Record the source/license for each file you add.
