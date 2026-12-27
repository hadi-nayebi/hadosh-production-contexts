# W5b · Unit 3 · Ravi v2 · audio (F5 + F7a/F7c) — PASS

## What changed
**Kit (`kit/audio.py`, one copy, old callers unchanged)**
- `envelope(gain_env, total, env_unit)` — volume-only curve, linear between points, flat outside; `'sample'` (0-based output samples) or `'frame'` (1-based, frame 1 = sample 0, same as takes).
- `build_unit_audio(..., gain_env=None, env_unit='sample', effects=())` — bed = score × gain × envelope; effects `[(wav, output_sample_offset)]` go into the mix only (stereo kept), never into the bed; logged.
- `verify_music_run(..., gain_env=None, env_unit='sample', tol=1e-4)` — proves bed == score × gain × envelope for every sample; reports max error in 24-bit LSB.
- `selftest()` / `python3 kit/audio.py` (audioenv python; Blender's selftest can't import soundfile): 6/6 PASS — plain build exact, envelope proof ≤1 LSB, frame = sample units, proof without the envelope fails, a 2-LSB tamper is caught (inside duck and at unity), effect lands at its offset. README row updated.

**Build (`unit3-ravi-v2/scripts/build_audio_u3v2.py`)** = v1 (17 takes, same 7 pauses, score_offset 62 f, gain 1.0, 4,084 frames) plus:
- **Duck** of the baked shutter. Burst measured on the score (>4 kHz, 10 ms windows): onset score sample 4,758,513, end 4,773,393 (HF back to the −93 dB floor; ~0.31 s). In the v2 timeline: 4,659,313–4,674,193 (frames 2913.07–2922.4). Gain 1 at onset−4 f → 0 at onset−2 f, 0 until end+2 f, → 1 at end+4 f (2-frame linear ramps outside the covered span). Output samples 4,652,913 → 4,656,113 → 4,677,393 → 4,680,593 (frames ~2909–2926). Under "Yet both are boats", bed there ~−41 dB.
- **Shutter effect** `items/W5/shutter.wav` (onset at its sample 480) placed at sample 4,748,433 → **onset 4,748,913 = v2 frame 2969.07**. Relation kept from Cut 13: onset = blade-close/flash peak − 0.93 f (Cut 13 2975.07 vs peak 2976). New peak original 2990 ("keep") → onset original 2989.07 → pause map net −20 f → v2 2969.07; flash peak in v2 = 2970. (F5's "flash start +5.7 f" wording is the same relation; the measured onset is 2975.07, i.e. start +5.07 f.)

## Verify (`items/W5b/verify.py` → `verify.json`, all_ok = true)
| Check | Result |
|---|---|
| Music = score × envelope (F7c) | PASS, 6,532,800 samples, max err 0.9975 LSB (24-bit rounding in the ramps), 27,679 samples below unity |
| Bed differs from v1 only inside the duck | PASS, samples 4,652,914–4,680,592 |
| Old shutter gone (F7a) | PASS: non-voice signal in frames 2911–2924 is digital zero (peak 0 LSB, HF −150 dB; v1 bed there −40.6 dB HF) |
| New onset (F7a) | PASS: detected 4,748,625 vs target 4,748,913 = −0.18 f (−0.06 f after the detector's own bias on the score) |
| Voice | PASS: 17 take placements identical to v1; voice signal (mix − bed − effect) identical to v1, 0 LSB |
| Loudness (kit) | PASS: v1 −14.5 LUFS / −1.7 dBTP, v2 −14.5 / −1.7 |
| Clicks | only the shutter's own transient, moved by exactly +1.8667 s (56 f = +14 move + 62 offset − 20 pauses): v1 97.116 s → v2 98.983 s |
| Length | identical, 6,534,400 samples |

Times: edit 122 s, verify 59 s, total 181 s (targets 300 / 180).

## Notes / flags
- First verify run flagged the onset at −6 f: a false alarm. The fixed −60 dB detector picked up the high-pass filter's start-up transient. Fixed with a 200 ms pre-roll and a baseline-relative threshold, then re-run.
- shutter.wav carries ~0.33 s of score bed under the click (W5's cut, bed ~30 dB under the shutter), so for ~0.33 s a second, different slice of the score sits ~30 dB under the live bed at the new spot. The ducked original spot is silent. Accepted per F5. A cleaner option is to high-pass or gate shutter.wav, but that would edit the effect clip, so it's left as Hadi's call.
- Unit 4 has the same defect (shutter 62 f early): the same `gain_env` + `effects` fix applies when Unit 4 is upgraded. Not done here.
- The assembly must mux `work/audio/u3-v2.wav`. The v2 picture must keep v1's pause map, otherwise the onset (v2 2969.07) won't sit on the flash peak (v2 2970).
