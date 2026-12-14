# COMPARTMENT HIERARCHY — where every element lives (compartments/3)

Source: Hadi, main chat 2026-12-14 13:56 EST. His words: "compartmentalization doesn't necessarily means
many different files"; "at the unit level we can have a single file that has its beats and they are self
consistent"; "things that need to borrow metadata from another element they need to be in the same file or
define in the more objectively correct way"; files are "like puzzle pieces" that "can in principle form a
gigantic file"; speech at beat, SFX at beat or unit, background music "at the unit level. Or at the video
level" — "if you divide the for example, background music into every beat, you are introducing more
mechanics to be solved and you're making the objects more brokable". The whole film has ONE continuous
music track. Builds on the timing chain (Hadi 13:34–13:35, L-815): the audio is the only stored time source;
every visual event = {anchor, offset}; offsets are named standards.

Schema: `VISUAL_COMPARTMENTS.md` (compartments/3). Validator: `validate_visual_compartments.py`
(`--selftest`, `<unit file>`, `--root <root file>`). Converter: `to_compartments3.py`. Lesson: L-818.

## The rule in one line
A compartment is a story section (video → unit → beat) that is self-consistent on its own. Each element sits
at the SHALLOWEST level whose boundary it never crosses, and at the deepest level that still holds everything
it borrows from. Anything that borrows from another element lives in the same compartment.

## Placement table

| Element | Level | Why this level breaks least | May anchor to |
|---|---|---|---|
| Speech take + transcript + word table (+ take sha, take_dur, lead/tail) | **beat** (`beat.audio`) | The take is the beat's clock. Words are made FROM that take, so they live beside it: a take swap and its word table change in one block, sha-checked. Nothing else stores time. | — (it is the anchor source) |
| `pause_after_s` | **beat** (`beat.audio`) | It is the gap after THIS beat's audio; beat opens = previous open + dur + pause. One value, one place. | — (layout value) |
| SFX (one-shot) | **beat** (`beat.sfx`) | Hits a word or event of one beat; moves with that beat's take. | word / beat open / voice end / visual event of the same beat (`std:` offsets) |
| SFX (spans beats: whoosh across a transition, room tone of a unit) | **unit** (`unit.sfx`) | Crossing beats inside one unit is the unit's business; per-beat copies would need stitching. | `["@Bxxx", off]` openings or words of beats in this unit only |
| Music bed | **video** (root `video.music`) | ONE continuous track for the whole film (Hadi). Per-beat or per-unit splits add seams and stitching mechanics = breakable. Ducking is DERIVED from the speech blocks by the compiler, never stored. | unit/beat OPENINGS only (`"@B049"`, `"@unit-05"`, + bar/offset); never a word, never film seconds |
| Master loudness (LUFS, true peak, limiter) | **video** (root `video.master`) | A property of the final mix; one target for the film. | — |
| Timing standards (`std:<name>` offsets) | **video** (`standards/TIMING_STANDARDS.json`, referenced from root) | Changed in one place, re-times every event using it in every unit. | — (values) |
| Shared asset registry (path + sha) | **video** (root `video.assets`); unit-only assets in `unit.visual.assets` | An asset used by several units is defined once; a unit-only asset stays with its unit. Registry = union, ids unique. | — |
| Grade (colour/LUT) | **video** (root `video.grade`); a unit may override in `unit.visual.grade` only when its look changes | Film-wide look; overrides only where the story changes look. | — |
| Visual grammar, material, camera rig | **unit** (`unit.visual`) | Approved per unit PDF (VISUAL_GRAMMAR_STANDARD); every beat inherits; changing it per beat breaks consistency. | — (defaults) |
| Background | **unit** (`unit.visual.background`); a beat overrides ONLY when it changes | One void under 11 beats is one fact, not 11 copies that can drift. A beat repeating the unit background is refused. | — (spans the unit) |
| Carry spans (an object living across beats) | **unit** (`unit.visual.carry`, `nodes`); cross-unit hand-off = `carry_out` → next unit's `carry_in` | Lives across beats, so it belongs to the section that contains all of them; the end is a layer in the `until` beat. | `["@Bxxx", off]` beats of this unit; refs inside the carry span |
| Beat visual layers, camera keys, pulses, choreography | **beat** (`beat.visual`) | Timed by that beat's words; an audio swap re-times them by calculation. | word / beat open / voice end / another visual event in this beat or its declared carry |
| A/B variants | **at the level of the thing that varies** (beat visual: `beat.visual.variants`; whole-unit alternate: a second unit file named in root, one active) | Each variant must rejoin with the same `end_state`, so the surrounding compartments never change. | same as the element it replaces |

## The file rule
1. **Root = video level**: `{"schema": "compartments/3", "video": {units: [{id, include}], music, master,
   standards, assets, grade}}`. It holds the unit ORDER and one include per unit, plus the video-level items
   above. No beats, no inline units, no unit included twice.
2. **Exactly one file per unit** = `{"schema": "compartments/3", "unit": {id, visual, sfx, beats}}`. Each beat
   holds, together: its speech audio block with the words INLINE, its SFX, its visual layers. Nothing about a
   beat lives anywhere else.
3. **Anchors resolve only inside the same unit file.** The only cross-file references are video → unit/beat
   OPENINGS (music anchors, standards by name, assets by id), and the `carry_out` → `carry_in` state contract
   between neighbouring unit files (checked, not referenced).
4. **No side files in the target design**: no stretch files (`b001-005` …), no separate visual file
   (`visual/unit-NN.visual.json`), no onset files (`audio/onsets/*.json`). The onset generator writes the
   words INTO the unit file's beat audio block; `visual_audio_block.py` is that writer.
5. Files are puzzle pieces: inlining every include into the root gives one valid JSON with the same timing.

## What is wrong today (verified 2026-12-14 ~14:00 EST from files)
- Live tree `work/ag46314-live/system/scenes/section-zero/`: stretch files `b001-005` … `b031-035`
  (+B035.1) and `b036-040` holding B036–B039 only, which are not unit-aligned; `unit-04.json` holds B040–B048
  although Unit 4's approved scope starts at B036; the root defines U01–U04 INLINE and also includes
  `unit-04.json` (U04 twice). Speech clips sit in a unit-level list `audio_runs["audio-unit-05"]`, not in
  the beats.
- 195 onset files in `plans/context/audio/onsets/` hold the word tables outside the beats.
- `plans/context/visual/unit-0N.visual.json` (v1/v2) is a separate visual file that copies the beat audio
  block (two copies of the speech) and repeats the unit's void as a background in every beat.
- Onset generator drift: the first-word shift is applied to every word, so 6 word onsets fall past their take
  end (B053.1 w51–w52, B054 w24, B055 w71, B056 w24–w25) — refused by the validator.

## Migration (laned rows; staging only via stage_writer; each with a 1 ms identity check)
See `plans/jobs/ctx/` rows C3-MIGRATE-U01 … U14, C3-ROOT, C3-ONSET-DRIFT (listed in VISUAL_COMPARTMENTS.md
§ Rows). Each unit row: build `unit-NN.json` in compartments/3 on staging, validator exit 0, resolved film
timing of every beat open/end and every event equals the old tree to ≤1 ms, `scene_load.js` passes with the
generic include, the old pieces for that unit are removed from the include list in the same commit.
