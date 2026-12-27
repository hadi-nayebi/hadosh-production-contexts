# Music plan for Units 3–6 from the clean recording (J9, Dec 23, 2026, ~05:18–05:38 EST). Local only, not published.

The recording is `src/workshop-score.f32.wav`: 262.03 s long. It has no fade at the start, and its own ending fade runs from about 256 s. Its first 28.5 s is a quiet intro: 0.5 s blocks there fall below −30 dB, which drops to below −55 dB once the music is ducked under the voice. From 28.5 s to 256 s it has no such troughs.

Units 1 and 2 are locked and keep their music exactly: Unit 1 plays recording 0–43 s, Unit 2 plays 43–135.733 s, and the film is unchanged up to the Unit 2→3 picture join (film 136.8 s).

## Rules applied
- Within each unit, the music is ONE continuous run of the recording, and only its volume changes. There are no splices, loops or stretches inside a unit, and nothing is synced to the music.
- Every restart sits at a unit join, as a 1.0 s equal-power crossfade placed in the incoming unit's first second. That keeps Unit 2 (locked) untouched.
- Every other join continues seamlessly, from exactly the sample where the last unit was cut.
- No sound effects are inside the music. The shutter is its own sound.

## Chosen plan: P2

| Unit | Frames | Film start | Recording run | Join into this unit |
|---|---|---|---|---|
| 3 | 4,084 (v2) | 2:16.8 | **42.507 → 178.640 s** (sample 2,040,335) | restart, crossfade from Unit 2's run (recording 137.8 s) |
| 4 | 1,928 (v1) | 4:32.93 | 178.640 → 242.907 s | **seamless**, same run continues |
| 5 | 3,085 (v1, +10) | 5:37.20 | **59.372 → 162.206 s** (sample 2,849,864) | restart, crossfade from Unit 4's run (recording 242.907 s) |
| 6 | 2,340 (Cut 16) | 7:20.03 | 162.206 → 240.206 s | **seamless** (plan only, built in the Unit 6 upgrade) |

- Two restarts is the minimum possible. Unit 2 is locked and ends at recording 137.8 s, so a run from there could last only 124 s before the recording ends. The rest of the film (Units 3–6) is about 381 s, which needs at least two runs.
- The film ends at recording 240.2 s, inside normal music and 15.8 s before the recording's own fade. That gives slack if Units 5 or 6 grow, and there is no music-free ending (in Cut 16 the last 2.07 s had no music).
- The 5→6 dip and the ending-silence trade-off are gone: 5→6 is seamless, and Unit 6's music covers it to the last frame. Unit 6's fade-out is decided in its upgrade.

### Why these in-points (measured, not guessed)
- **Similarity score:** chroma (harmony) plus onset/beat pattern over ±3 s, comparing the outgoing music at the join with each candidate in-point (`sim.py`). The method is validated: it finds ChatGPT's own Cut 13 loop jump (239.2 s → 83.9 s) with a score of 0.899.
- **Sample-exact refinement:** waveform correlation over the crossfade second, ±50 ms (`/tmp` scripts; results in `logs/align_fine_P2.json`).
- **Restart 1 (2→3), in-point 42.507 s:** feature score 0.657, waveform correlation 0.468 (0.549 below 400 Hz). It is the best in the allowed range, 28.5–55.6 s: from 28.5 s to avoid the quiet intro, and up to 55.6 s so the run fits through Unit 4.
- **Restart 2 (4→5), in-point 59.372 s:** feature score 0.912, waveform correlation 0.669. The best in-point for this run is the best for this restart.

### Alternatives rejected
- **P1** (restarts at 2→3 and 3→4): in-points 95.446 s and 12.716 s. Its first restart is musically stronger (0.773 / 0.652). It was rejected because the second run must start at or before 16.9 s, inside the quiet intro. The Unit 4 bed then had **four stretches of 1–1.5 s below −55 dB** (down to −60 dB) under the voice, which fails the join/level rule. The best P1 variant (109.57/5.68) also had a weak second crossfade (correlation 0.22).
- **P2 variant (38.97 / 55.83 s):** its second crossfade is a little stronger, but the first is weaker (correlation 0.218 vs 0.468).
- **Three or more restarts:** they would allow different positions, but each adds a crossfade. Two is the minimum, and two pass every check.

## Volume curves (envelopes)
- **Fitted:** each unit's curve is its Cut 16 score's volume curve, fitted against the recording with knots every 400 samples. The shutter was first subtracted exactly, at 0.346 × the clean sample. Null residual vs the published files: Unit 3 −96.0 / −92.4 dB (two segments either side of the old splice), Unit 4 −97.6, Unit 5 −90.0, Unit 6 −65.8 dB (see the flag below).
- **What it is:** a ducking curve, −24.84 dB under the voice and −18.84 dB in voice gaps, the same in Units 3–5. Unit 6 sits 1.6 dB lower (−26.46 / −20.46).
- **Re-timed with the voice:** the same pause map (hold/trim frames) is applied to the curve, so ducking stays under the moved voice takes. v1 had left the duck at the old timing.
- **Floored at the under-voice level (−24.84 dB):**

  | Unit | Raised | What was raised |
  |---|---|---|
  | 3 | 6.95 s | mostly the 5 s, −31 dB ramp ChatGPT used to hide the old loop jump |
  | 4 | 1.72 s | the fade-in baked into the start of the old Unit 5 score, which played in Unit 4's last 62 frames |
  | 5 | 3.87 s | the old baked fade-out/fade-in at the 5→6 join, the cause of the Cut 16 dip |

  These dips only existed to hide old file boundaries, so with continuous runs they would be holes in the music.
- **Volume only.** Proof per unit: bed = recording[in-point + n] × envelope[n] (× crossfade gains in the first second), with max error 1.0 LSB of 24-bit on every sample (`logs/build_units_345.json`).

## Checks (music level every 0.5 s)
- Units 3, 4 and 5 each have no stretch of 1 s or more below −55 dB. Lowest single blocks: −56.2 / −51.6 / −55.6 dB, the music's own phrase ends.
- **Joins** (`logs/qa_joins.json`; Unit 3's in `unit3-ravi-v2/deliver/QA-audio.json`):

  | Join | Lowest level | Notes |
  |---|---|---|
  | 2→3 | −52.7 dB | pass |
  | 3→4 | −45.3 dB | sample-contiguous, 0.00 dB curve step |
  | 4→5 | −55.6 dB | one 0.5 s block, then normal |
  | 5→6 | −49.6 dB | sample-contiguous; 1.6 dB step (Unit 6's lower duck level; flag) |

## Files (`units/`)
- `u3-clean-bed.wav`, `u4-clean-bed.wav`, `u5-clean-bed.wav`: 24-bit stereo music beds, one per unit, exactly unit length. Unit 3's and Unit 5's first second includes the incoming crossfade.
- `u*-envelope.npy`: the per-sample volume curves used in the proofs. `env_u*_knots.npy`: the fitted Cut 16 curves.
- `shutter-x0346.wav`: the clean shutter at its Cut 13 level.
- `u4-effects.wav` / `u4-effects.json`: Unit 4's shutter as its own full-length effects track, at sample 1,104,043. That is the moved flash start (orig 705 → out 688) + 4,843 samples, the same flash-to-sound relation as Unit 3 and Cut 13, with audible onset at frame 693.7.
- Scripts: `fit_units.py`, `build_units.py` (`python build_units.py 3 4 5`; plan in `logs/plan.json`), `sim.py`, `qa_joins.py`, `lowruns.py`.

## How Unit 4 and Unit 5 builds use this
- **Mix** = voice (their own pause-moved takes) + `u<N>-clean-bed.wav` (+ `u4-effects.wav` for Unit 4).
- **Do not** take the bed from the Cut 16 film bed or the old score files.
- **If a unit's length or pause map changes**, update `logs/plan.json` (`frames`, `pauses`) and rerun `build_units.py`. Units 4 and 5 inherit their in-points from the plan (Unit 5's in-point stays 59.372 s).

## Flags (not fixed here)
- **Unit 6:**
  - Residual of about −55 dB in several seconds of `u6-score.wav` (FOUND.md §5).
  - Duck level 1.6 dB lower than Units 3–5.
  - No envelope for its last 62 frames (Cut 16 had silence there): its fade-out must be authored to end on the last frame.
  - All three are for the Unit 6 upgrade.
- **Unit 3 standalone file:** its first second contains the crossfade from Unit 2's music, as in the film.
- **Cut 17 stitch:** the film bed = Units 1–2 locked bed up to film 136.8 s, then the unit beds above. Between Unit 2's old music-file end (film 134.733 s) and the picture join (136.8 s) the film already plays recording 135.733–137.8 s (Cut 16, unchanged); that same run then plays 1 s more inside the crossfade (recording 137.8–138.8 s), under Unit 3's volume curve.
