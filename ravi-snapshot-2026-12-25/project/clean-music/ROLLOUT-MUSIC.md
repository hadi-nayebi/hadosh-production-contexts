# Rollout music rebuild — Units 4, 5, 6 v2 (Dec 23, 2026)

Hadi accepted the full package at 16:30 EST, including item 34 (Unit 6 clean music B), item 35 (no chimes) and item 36 (raised dips). Built 17:17–17:21 EST. Audio only; no Blender used.

## What changed
- `logs/plan.json` (sole writer). The previous version is saved as `logs/plan.before-rollout.json`.
  - Unit 4: 1962 frames. Pauses gained [769,+6] (item 23) and [1685,+28] (item 22).
  - Unit 5: 3095 frames. Pauses gained [2832,+10] (item 27). The crossfade source moved to 11,713,935, the new end of the Unit 4 run.
  - Unit 6: in-point moved to 7,801,864 (+16,000 samples), so it starts exactly where Unit 5 v2 stops.
- Beds rebuilt:
  - Units 4 and 5 with `build_units.py 4 5`.
  - Unit 6 with `unit6-ravi-v2/music/build_u6_v2.py`. This is the v1 WM builder; the only changes are the in-point and the output folder.
  - Unit 3 is untouched (bed file dated 10:31).
  - The earlier beds and envelopes are saved in `units/pre-rollout/`.
- Unit 5 v2 voice: the v1 voice with 0.333 s of silence inserted at v1 frame 2842. That point is room tone at −64 dB, before "Now look back". Every word is bit-identical, so takes move whole.
- Unit 6 voice: identical to v1 (difference 0.0).
- Unit 4 voice and effects come from the Unit 4 builder. The shutter starts on the same sample as v1 (1,115,243), on "keep".

## Proofs (all in `logs/rollout_mix.json`)

| Check | U4 | U5 | U6 |
|---|---|---|---|
| One continuous run, sample-exact (bed = recording × envelope) | PASS, ≤1 LSB | PASS, ≤1 LSB from 1 s on (first 1 s = join crossfade) | PASS, ≤1 LSB |
| Recording span (s) | 178.640 → 244.040 | 59.372 → 162.539 | 162.539 → 240.739 |
| Envelope floor −24.84 dB | min −24.84 | min −24.84 | min −24.84 in the body; authored fade to exact 0 on the last sample |
| Music at the last frame | −42.8 dB | −40.8 dB | fades to silence (intended ending) |
| Ducking follows the moved voice (voiced frames with music at gap level) | 95/1144, same as v1 | 125/1879, same as v1 | 103/1252 |
| Mix loudness / true peak | −14.8 LUFS / −1.7 dBTP | −14.7 / −1.9 | −14.7 / −1.9 |
| Mix = voice + effects + bed | exact | 3e-8 | 3e-8 |

Each mix matches its delivered v1 loudness exactly. All are inside −14.5 ± 0.5 LUFS and at or below −1 dBTP.

**Joins** (kit `join_music`, ±4 s, every 0.5 s):
- **3→4: PASS.** Seamless: the recording is contiguous, the envelope step is 0.00 dB, and the lowest level is −47.4 dB.
- **4→5: PASS.** This is a restart with a 1 s equal-power crossfade from the exact continuation of the Unit 4 run. One 0.5 s block at +3.5 s into Unit 5 reads −55.6 dB. It is the recording's own quiet beat: it is bit-identical in the approved v1 bed and under the 1 s limit.
- **5→6: PASS.** Seamless: the recording is contiguous, the envelope step is 0.00 dB, the waveform step is 0.0003, and the lowest level is −49.5 dB.

**No baked effects:** every bed is the recording × envelope only, proved above. The Unit 4 shutter exists only in `u4-v2-effects.wav`. Units 5 and 6 have no effects, so there are no chimes.

**Unchanged where it should be:**
- Unit 4 bed, first 760 frames: identical to v1.
- Unit 5 bed, from 1 s to v1 frame 2842: identical to v1. Only the first second differs, because the crossfade now comes from Unit 4's new end.

## Outputs
- `unit4-ravi-v2/work/audio/u4-v2-mix.wav`: 1962 frames, float32 48 kHz stereo.
- `unit5-ravi-v2/work/audio/u5-v2-mix.wav`: 3095 frames. The voice is in `u5-v2-voice.wav`.
- `unit6-ravi-v2/work/audio/u6-v2-mix.wav`: 2346 frames.
- Beds and envelopes: `clean-music/units/u{4,5,6}-clean-bed.wav` and `u{4,5,6}-envelope.npy`.
- Scripts: `clean-music/rollout_mix.py` (QA and mixes) and `unit6-ravi-v2/music/build_u6_v2.py`, with QA in `unit6-ravi-v2/music/QA-music.json`.

## Knock-ons
- Film timing: Unit 5 now starts at 338.333 s and Unit 6 at 441.500 s (`film_start_s` in plan.json). That is +34 and +44 frames against the delivered v1 chain.
- Cut 17 rehearsal inputs still point to the v1 mixes and must switch to these files.
- If a scene length or pause list changes again, edit plan.json and rerun `build_units.py <unit>`, then `build_u6_v2.py`, then `rollout_mix.py`.
