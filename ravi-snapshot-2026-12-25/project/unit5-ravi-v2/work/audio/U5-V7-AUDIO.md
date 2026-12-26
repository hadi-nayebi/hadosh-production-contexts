# Unit 5 v7 audio (Dec 24, 2026)

Audio only. No Blender, no renders, no network, no voice generation, transcript unchanged. No existing file was overwritten; plan.json, the v2 bed and every Unit 6 file are untouched.

Rebuild: `~/workspace/tools/audioenv/bin/python unit5-ravi-v2/scripts/build_u5_v7_audio.py` (refuses to overwrite v7 files unless `U5V7_REBUILD=1`). Full numbers: `u5-v7-audio.json`.

## Outputs (all 48 kHz stereo)
| File | What |
|---|---|
| `u5-v7-voice.wav` | v2 voice + 5 room-tone fills, float32 |
| `u5-v7-bed.wav` | music bed, PCM 24 (same format as clean-music/units/u5-clean-bed.wav) |
| `u5-v7-envelope.npy` | music volume envelope, per sample |
| `u5-v7-mix.wav` | voice + bed, float32 |

**Duration: 5,328,000 samples = 3330 frames = 111.000 s** (voice, bed and mix all equal).

## Voice method
The convention is the same as `kit/retime_scene.py` and `clean-music/build_units.py`: a pause (P, +d) holds frame P, so the fill starts at sample P × 1600, at the end of v2 frame P. Old frame P+1 lands at new frame P+1+d.
- If the picture inserts before frame P instead of after it, the difference is one frame, and it falls inside the silence. No word moves differently.
- Output = src[:s1] + fill1 + src[s1:s2] + fill2 + … Every source sample is kept and only shifted.
- Each fill is the voice track's own room tone. The tile comes from the same silence: the longest run of frames within 4 dB of that window's quietest frame, so word tails and breaths are left out. The run is capped at 12 frames.
- Tiles alternate forward and reversed and are chained with 20 ms equal-power crossfades.
- The fill's first 20 ms crossfades out of the natural continuation src[s:]. Its last 20 ms crossfades into src[s−960:s]. Both edges are waveform-continuous, so there are no clicks. The step at each edge equals the source's own sample step there.

| v2 frame | + frames | cumulative | tile frames | level before / after cut (dB) | fill level (dB) | max sample step, fill ±1 f / in source silence |
|---|---|---|---|---|---|---|
| 1610 | 105 | 105 | 1602–1613 | −75.3 / −76.2 | −76.0 | 0.00022 / 0.00053 |
| 1704 | 60 | 165 | 1703–1709 | −77.5 / −78.7 | −78.8 | 0.00009 / 0.00023 |
| 1772 | 20 | 185 | 1774–1779 | −80.1 / −77.9 | −80.7 | 0.00009 / 0.00010 |
| 1980 | 20 | 205 | 1981–1990 | −72.3 / −74.8 | −75.6 | 0.00020 / 0.00025 |
| 2944 | 30 | 235 | 2940–2946 | −65.7 / −66.0 | −65.1 | 0.00093 / 0.00093 |

## Shift proof (sample-exact, `np.array_equal`)
| v2 samples | new samples | shift | identical |
|---|---|---|---|
| 0–2,576,000 | 0–2,576,000 | 0 | yes |
| 2,576,000–2,726,400 | 2,744,000–2,894,400 | +105 f (168,000) | yes |
| 2,726,400–2,835,200 | 2,990,400–3,099,200 | +165 f (264,000) | yes |
| 2,835,200–3,168,000 | 3,131,200–3,464,000 | +185 f (296,000) | yes |
| 3,168,000–4,710,400 | 3,496,000–5,038,400 | +205 f (328,000) | yes |
| 4,710,400–4,952,000 | 5,086,400–5,328,000 | +235 f (376,000) | yes |

Word blocks (voiced runs above −40 dB): there are 170, and all 170 are bit-identical at their shifted place. No block crosses a cut. Each block is listed in the JSON.

| Shift | Blocks | First block (v2 frames → new frames) | Last block (v2 frames → new frames) |
|---|---|---|---|
| 0 | 80 | 22–36 → 22–36 | 1575–1593 → 1575–1593 |
| +105 | 3 | 1648–1671 → 1753–1776 | 1681–1697 → 1786–1802 |
| +165 | 5 | 1715–1718 → 1880–1883 | 1760–1764 → 1925–1929 |
| +185 | 9 | 1785–1804 → 1970–1989 | 1952–1964 → 2137–2149 |
| +205 | 64 | 1999–2005 → 2204–2210 | 2920–2937 → 3125–3142 |
| +235 | 9 | 2953–2986 → 3188–3221 | 3060–3076 → 3295–3311 |

## Music
The method is `clean-music/build_units.py` unchanged, with its functions imported. The bed is one continuous run of `clean-music/src/workshop-score.f32.wav` (262.032 s).
- The volume envelope is the Cut 16 curve, re-timed by the pause map, with a floor of −24.84 dB. The first second is the 1 s equal-power restart crossfade from the Unit 4 run end (sample 11,713,935), identical to v2.
- The five inserts were added to Unit 5's pause list in orig numbering: [1600,+105], [1694,+60], [1762,+20], [1970,+20], [2924,+30]. The envelope therefore holds through each new silence (at −24.84 dB in all five), the same way item 27 was handled.
- The envelope equals the v2 envelope shifted, with max error 0.0 outside the fills. The bed is bit-identical to v2 up to the first insert.
- One-run proof: bed = recording[p + n] × env[n] from 1 s on, max error 0.998 LSB (24-bit). PASS.
- Ducking follows the moved voice: 1879 voiced frames, 125 with the envelope above −21 dB. That is the same as v2 (1879 / 125).
- Music at the last frame: −38.6 dB.

| | Sample | Seconds |
|---|---|---|
| Unit 5 music in | 2,849,864 | 59.372 |
| Unit 5 music out (v2) | 7,801,864 | 162.539 |
| **Unit 5 music out (v7)** | **8,177,864** | **170.372** |

## New Unit 6 music in-point (report only, no Unit 6 file changed)
**8,177,864** (170.372 s). That is +376,000 samples (+7.833 s) from the current 7,801,864.
- Unit 6 is 2346 frames, so its run ends at sample 11,931,464 = **248.572 s**.
- That is inside the recording (262.032 s), with 13.46 s to spare, and 1.43 s inside the 250 s budget.
- To apply it, the Unit 6 owner sets `p_sample` = 8177864 for Unit 6 in plan.json and reruns `build_u6_v2.py`. Unit 5's plan entry would also need the five new pauses, or should point at this v7 build.

## Loudness (ffmpeg loudnorm / ebur128)
| Mix | Integrated | True peak |
|---|---|---|
| v2 `u5-v2-mix.wav` (103.167 s) | −14.77 LUFS | −1.88 dBTP |
| v7 `u5-v7-mix.wav` (111.000 s) | −14.78 LUFS | −1.80 dBTP |

Both are inside the −14.5 ± 0.5 LUFS target and at or below −1 dBTP. As in v2, the mix is voice + bed with no gain stage; the max error against the sum is 3e-8.
