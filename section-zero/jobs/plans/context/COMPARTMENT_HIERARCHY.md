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
| SFX (one-shot) | **beat** (`beat.sfx`) | Hits a word or event of one beat; moves with that beat's take. | any timed element in this unit file (`std:` offsets); resolved time inside the beat |
| SFX (spans beats: whoosh across a transition, room tone of a unit) | **unit** (`unit.sfx`) | Crossing beats inside one unit is the unit's business; per-beat copies would need stitching. | `["@Bxxx", off]` openings or words of beats in this unit only |
| Music bed | **video** (root `video.music`) | ONE continuous track for the whole film (Hadi). Per-beat or per-unit splits add seams and stitching mechanics = breakable. Ducking is DERIVED from the speech blocks by the compiler, never stored. | unit/beat OPENINGS only (`"@B049"`, `"@unit-05"`, + bar/offset); never a word, never film seconds |
| Master loudness (LUFS, true peak, limiter) | **video** (root `video.master`) | A property of the final mix; one target for the film. | — |
| Timing standards (`std:<name>` offsets) | **video** (`standards/TIMING_STANDARDS.json`, referenced from root) | Changed in one place, re-times every event using it in every unit. | — (values) |
| Shared asset registry (path + sha) | **video** (root `video.assets`); unit-only assets in `unit.visual.assets` | An asset used by several units is defined once; a unit-only asset stays with its unit. Registry = union, ids unique. | — |
| Grade (colour/LUT) | **video** (root `video.grade`); a unit may override in `unit.visual.grade` only when its look changes | Film-wide look; overrides only where the story changes look. | — |
| Visual grammar, material, camera rig | **unit** (`unit.visual`) | Approved per unit PDF (VISUAL_GRAMMAR_STANDARD); every beat inherits; changing it per beat breaks consistency. | — (defaults) |
| Background | **unit** (`unit.visual.background`); a beat overrides ONLY when it changes | One void under 11 beats is one fact, not 11 copies that can drift. A beat repeating the unit background is refused. | — (spans the unit) |
| Carry spans (an object living across beats) | **unit** (`unit.visual.carry`, `nodes`); cross-unit hand-off = `carry_out` → next unit's `carry_in` | Lives across beats, so it belongs to the section that contains all of them; the end is a layer in the `until` beat. | `["@Bxxx", off]` beats of this unit; refs inside the carry span |
| Beat visual layers, camera keys, pulses, choreography | **beat** (`beat.visual`) | Timed by that beat's words; an audio swap re-times them by calculation. | any timed element in THIS unit file (word, take start/end, beat open, voice end, another visual/SFX/camera event); the resolved time must fall inside the beat |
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

## Internal-consistency rule (Hadi 2026-12-14 14:12 EST)
Every time value is exactly one of two things:
- **(a) a number relative to its own container** (beat element → beat open; unit element → unit open;
  video element → film start) that fits inside that container's duration;
- **(b) a pointer to a timed element inside the SAME unit file**: a word of a speech take
  (`{"word", "edge", "off"}`), a take's start or end (`{"take": beat, "edge"}`), a beat's opening
  (`{"open": beat}` / `["@beat", off]`), the own beat's voice end (`{"voice_end": true}`), or another
  visual / SFX / camera event (`{"ref": "<id>.<start|end|at|peak|key:n>"}`). Offsets: number or `std:<name>`.

Nothing else. Film time is derived (beat dur = `dur_s` if declared else lead + take + tail; opens chain with
`pause_after_s`; units end to end), so every timing is mechanically checkable.

## Generic core + per-video config (transferable to the next video)
- **Core** (no Section Zero names, beat ids or paths): `plans/core/compartments/` — `compartments_core.py`
  (schema + check catalogue + resolver), `selftest_synthetic.py` (tiny synthetic 2-unit video), `check_all.py`
  (iterate-to-zero runner), `README.md`. Any episode reuses it with its own config.
- **Section Zero config**: `plans/context/compartments.config.json` (base, root, standards, take_root, unit
  list in story order, real samples with expected findings).
- **Section Zero profile** (episode rules on top of the core: layer roles/order, materials, PDF src
  resolution): `plans/context/validate_visual_compartments.py` (compartments/3 aware).

## Check catalogue (25 checks, 43 planted tests; each check has ≥1 planted test)
Every finding is one JSON line: `{"unit", "beat", "element", "check", "value", "expected"}`.

| Id | Check (one deterministic check) | Planted test(s) in selftest_synthetic.py |
|---|---|---|
| C01 | take-exceeds-beat: lead + take (+ tail) longer than the beat container, or negative lead/tail | take longer than its beat container (dur_s declared); negative lead |
| C02 | word-onset-past-take-end: word t0 outside [0, take_dur] | word onset past take end |
| C03 | word-end-past-take-end: word t1 > take_dur | word end past take end |
| C04 | word-order: word t0 > t1, or a word starts before the previous word | word t0 > t1; words out of order |
| C05 | speech-overlap-in-beat: a word starts before the previous word ends | speech overlap within a beat |
| C06 | speech-overlap-adjacent-beats: next beat take starts before the previous take ends | speech overlap between adjacent beats (negative pause) |
| C07 | number-outside-container: a numeric time outside [0, container duration] | visual numeric time outside its beat; sfx numeric time outside its beat |
| C08 | pointer-missing: pointer target does not exist in this unit | pointer target missing (word); pointer target missing (ref) |
| C09 | pointer-wrong-type: pointer kind does not match its target (word/take/open/ref point) | pointer wrong type (word -> a layer id); pointer wrong type (ref -> a word); pointer wrong point (sfx has no key:3) |
| C10 | pointer-outside-unit: pointer target lives in another unit file | pointer outside the unit (word of u-b); pointer outside the unit (unit: key) |
| C11 | pointer-cycle: a chain of pointers loops | pointer cycle |
| C12 | chain-no-source: a chain never reaches a timed source (word/take/open/number) | chain never reaches a timed source |
| C13 | resolved-outside-container: a resolved time falls outside its element's container | resolved time outside its container |
| C14 | unknown-standard: off "std:<name>" not in the standards file | unknown standard |
| C15 | duplicate-id: an element/beat/word id defined twice in the unit | duplicate element id in the unit |
| C16 | music-not-video-level: music in a unit file, or root music not ONE track | per-beat music; music as an sfx kind; root music split into tracks |
| C17 | background-not-unit-level: no unit background, beat repeats it, or two backgrounds in a beat | beat repeats the unit background; no background anywhere; two backgrounds in a beat |
| C18 | audio-placement: word table outside its beat audio block, or a duplicated audio block | word table outside its audio block; words_ref to an onset file; duplicated audio block (copy in visual); one take in two beats |
| C19 | take-identity: word table sha != take sha, or take sha / duration != the file | word table made from another take |
| C20 | not-a-time-value: stored absolute time key, or a time that is neither number nor pointer | stored film time key; time neither number nor pointer |
| C21 | root-structure: unit included twice, inline unit, or beats at video level | unit included twice; beats stored at video level |
| C22 | music-anchor: music anchored to anything but a unit/beat opening, or stored ducking keys | music anchored to a word; stored ducking keys |
| C23 | carry-contract: unit carry_in != previous unit carry_out | carry_in != previous carry_out |
| C24 | beat-without-audio: a beat has no audio block (speech take or {"silent_s": n}) | beat without audio block |
| C25 | unit-file-structure: wrong schema, or more than one unit in a unit file | wrong schema; more than one unit in a unit file |

Selftest: `python3 plans/core/compartments/check_all.py --config plans/context/compartments.config.json
--selftest` → synthetic video 0 findings, resolution / audio-swap / standard-edit numeric checks pass,
43/43 plants refused with the RIGHT check id, all 25 checks covered; real Unit 5
conversion = exactly C02×6 (B053.1 w51–w52, B054 w24, B055 w71, B056 w24–w25) + C03×8 (word ends past the
take: B049 w23, B050 w21, B052.1 w24, B053 w09, B053.1 w50, B054 w23, B055 w70, B056 w23), nothing else.

## Iterate to zero
`python3 plans/core/compartments/check_all.py --config plans/context/compartments.config.json --summary`
Exit: 0 = all unit files present + 0 findings · 1 = findings · 2 = usage/config/bad JSON · 3 = 0 findings but
unit files still missing / not compartments/3 (migration pending). Row CHECK-LOOP (lane reviews) runs it,
mints one fix row per finding class, reruns until 0.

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
