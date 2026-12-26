# Voice modes (generic player feature)

P063, 2026-12-11, from Hadi's request at 02:57 EST. The live player can play the same film with different voices.
The player code is video-agnostic. The variant keys, mode names and labels below are this video's data in the scene JSON.

## 1. Data (scene JSON)

**Per clip**, an optional `voices` map holds one take per voice:

```json
{"id": "voice-012", "beat": "B012", "at": 0.1, "asset": "voice-12", "gain": 0.8785,
 "voices": {"hadi": "voice-12", "ravi": "ravi-b012", "previous": null}}
```

Beat compartments (2026-12-13): a clip lives in its beat; `at` is the beat-local SPEECH onset, the one
sync point for every mode. The resolver places each variant file so its first word lands on `at`
(asset `speech_s` metadata). There is no per-variant `time` field — that copy caused the 1:24 drift.

- A value is an asset id, or `null` if there's no take yet.
- It can also be an object that overrides clip fields for that take only, e.g.
  `{"asset": "ravi-b012", "gain": 0.91, "sourceStart": 0.04}`. Any of `asset`, `gain`, `sourceStart`, `len`,
  `fadeIn`, `fadeOut`, `fadeCurve` can be overridden.
- `asset` stays on the clip. It is what an old player, or a scene without `voice_modes`, plays. Keep it equal to the
  default mode's pick so the default mode renders byte-identical to a player that ignores voices.

**Once, in the root**, `voice_modes` lists the modes:

```json
"voice_modes": {"default": "mixed", "modes": {
  "mixed": {"label": "My voice + Ravi", "order": ["hadi", "ravi", "previous"], "expect": "hadi"},
  "ravi":  {"label": "Ravi only",       "order": ["ravi", "hadi", "previous"], "expect": "ravi"}}}
```

- `order`: for each clip, the player uses the first key in this list that has a take. If none has a take, the clip
  is silent in that mode.
- `expect`: the voice this mode is meant to be in. A clip that falls back to another key is counted, and the loading
  page says how many ("3 lines not in this voice yet: the other voice fills in").
- `label`: the words on the buttons.

**Keys used in Section Zero:**

| key | meaning |
|---|---|
| `hadi` | Hadi's cloned-voice take of the **current** wording. A take of older wording never goes here. |
| `ravi` | Ravi's TTS take of the current wording. |
| `previous` | An older take of different wording, kept only until a current take exists. Section Zero uses it for B007, whose live take says the rejected "language models…transformer" line. |

## 2. One timeline for both modes (timing rule)

Picture, music, pulses and grade are timed once, in the JSON. They don't change with the voice mode.

- Where a Hadi take exists, the Ravi take is made **length-matched** to it, within ±3 % of the clip window. Use TTS
  speed first, then pad with silence. That way the same `time`, pulses and music duck serve both modes.
- Where only a Ravi take exists (wording still being iterated), the timeline follows the Ravi take. When Hadi's
  clone of the final wording arrives, it replaces it one for one (asset id only). If the clone's length differs,
  its beat grows/shrinks by derivation and everything after moves together — no retime tool, no stored seconds.
- Clone takes are **never** time-stretched (VOICE_FAL.md). Ravi takes aren't stretched either: change the speed
  setting and regenerate.
- The music duck follows the resolved clip windows, derived per mode from the one onset.
- The validator warns when a take is more than 0.15 s longer than its window (its end would be cut), or more than
  3 % shorter (timeline mismatch).

## 3. Player behaviour

- `audio.js`: `MuseAudio.applyVoiceMode(spec, mode)` picks one take per clip. The rest of the mix code never sees
  `voices`.
  - `create(spec, url, {voice})` loads only the chosen mode's files.
  - `eng.setVoice(mode)` loads any extra files, then switches. If it was playing, it carries on from the same moment.
  - `renderOffline(spec, url, {voice})` renders the chosen mode.
- `live.js`:
  - A two-button "Voice" choice sits under Play on the loading page: big targets, dyslexia-friendly, with a check
    mark on the active one.
  - The control bar has a voice button that switches mode on a tap.
  - `?voice=<mode>` in the URL picks the mode and is kept when you switch. The default is the scene's `default`.
  - Neither control appears unless the scene has `voice_modes` and at least one clip with `voices`.
- `player.html ?voice=` and `capture2.py --voice MODE` choose the mode for plain playback and for renders. Without
  it, the scene default is used.

## 4. Tools

- `tools/voice_variants.py ROOT.json --modes modes.json [--previous B007] [--skip B013-B031]` adds
  `voices: {hadi: <current asset>, ravi: null, previous: null}` to voice clips that don't have one yet.
  - `--previous`: beats whose current take is of older wording get `previous: <asset>` instead.
  - `--skip`: beats owned by another job are left alone.
  - It never changes `asset` or `time`.
- `tools/validate_scene.py` checks: the default names a mode; every mode has an `order`; every take's asset exists
  (error); a clip with no take at all (warning); one warning per mode counting fallbacks; take length against window.

## 5. Adding Ravi takes (P064 and later)

1. Name the files like the real takes, under `assets/audio/voice/placeholder-ravi/` (or the stretch's namespace),
   and register them in that stretch's fragment `assets`.
2. Set `voices.ravi` on the clip. Don't touch `asset`, `time` or `voices.hadi`.
3. For lines whose wording is being iterated: set `voices.hadi: null` and `voices.ravi: <take>`, and set `asset` to
   the Ravi take too, so every mode plays Ravi. Don't mix voices inside an iterated part (Hadi 02:32).
4. Run the validator. The "no ravi take yet" count should go down.
