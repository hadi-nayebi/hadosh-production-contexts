# Measured mix: `renders/quadrillion-claude-scale.mp4` (`renders/quadrillion-claude-scale.mix.report.json`, made by `engine/audio.js` from `video.json` `audio`)

| Check | Measured | Limit | Result |
|---|---|---|---|
| Integrated loudness (ITU-R BS.1770, measured on the MP4) | -14.2 LUFS | -14 LUFS (±0.5) | pass |
| True peak (MP4) | -1.1 dBTP | ≤ -1 dBTP | pass |
| Loudness range (MP4) | 4.3 LU | for information |  |
| Voice minus music, every line (mean over voiced frames) | lowest 22 dB | ≥ 20 dB (target 22) | pass |
| Voice minus effects, every line (mean) | lowest 43 dB | ≥ 20 dB | pass |
| Voice minus all effects, worst voiced 10 ms frame | 20 dB | ≥ 20 dB | pass |
| Effects within 0.3 s of speech | 23, each placed at its local 20 dB limit or lower | ≥ 20 dB under the voice in every overlapping voiced frame | pass |
| Effects in speech gaps | 4 (rewind, whip_131.50, whoosh_pull, score_tail) | ≥ 10 dB under the voice reference, ≥ 0.3 s from speech | pass |
| Continuous noise bed | none (voice, score stems, discrete effects) | none | pass |
| Human listen (phone speaker, headphones) | pending: no human listener in this session |  | pending |

## Per line

| Line | voice dB | voice − music | music p10 | lowest frame (music) | voice − effects | lowest frame (effects) |
|---|---|---|---|---|---|---|
| L01 | -16.8 | 27.1 | 20.8 | 3.2 | 81.3 | 20 |
| N02 | -16.8 | 27.9 | 22.1 | 13.3 | 93.9 | 22.3 |
| N03 | -16.3 | 26.1 | 22.9 | 13.2 | 103.7 | None |
| L03 | -16.7 | 27 | 20.2 | 10.6 | 103.3 | None |
| L04 | -16.7 | 25.1 | 20.5 | 3.4 | 103.3 | None |
| L05 | -16.3 | 26.4 | 22.4 | 19.6 | 103.7 | None |
| L06 | -16.7 | 30.2 | 23.5 | 20.8 | 103.3 | None |
| N10 | -16.2 | 24.3 | 19.6 | 15.3 | 103.8 | None |
| L08 | -17.3 | 22 | 15.3 | 0.8 | 102.7 | None |
| L09 | -17 | 22.9 | 16 | 6.6 | 66.6 | 22.5 |
| L12 | -16.4 | 24.3 | 20.6 | 15 | 103.6 | None |
| L10 | -17.6 | 23 | 15.5 | 0.7 | 102.4 | None |
| L13 | -16.2 | 25.8 | 20.7 | 9.4 | 65 | 20 |
| L14 | -16.2 | 24 | 18.9 | 9.2 | 103.8 | None |
| L15 | -16.7 | 24 | 19.9 | 13.1 | 50.4 | 20 |
| L16 | -19 | 90 | 67.7 | 58.7 | 101 | None |
| L17 | -16.1 | 25.9 | 20.8 | 18.5 | 78.2 | 20 |
| L18 | -17.7 | 24.1 | 16.3 | 9.6 | 74.6 | 20 |
| L19 | -16.6 | 24.9 | 16 | 0.4 | 50.8 | 20 |
| L20 | -16.5 | 24.1 | 19.7 | 14.2 | 84.3 | 20 |
| L21 | -16.1 | 24.1 | 18.6 | 12.3 | 43 | 20 |
| L22 | -16.5 | 24.8 | 19.3 | 15.9 | 92.2 | 20.4 |
| N29 | -16.4 | 25.2 | 20.4 | 2.3 | 103.6 | None |
| N30 | -16.1 | 23.6 | 20 | 8.5 | 65.7 | 20 |
| L23 | -16.6 | 24.1 | 18.3 | 6.8 | 97.1 | 20.6 |
| N32 | -16.7 | 24.1 | 18.8 | 15.1 | 103.3 | None |
| L24 | -16.3 | 23.9 | 20.5 | 16.2 | 81.3 | 20 |
| L25 | -17.4 | 23.8 | 18.3 | 4 | 102.6 | None |

## Effects

| Effect | at | end | dB under voice | nearest word (s) | lowest local separation (dB) |
|---|---|---|---|---|---|
| rewind | 34.41 | 35.35 | 12 | 0.32 | None |
| counter_l01 | 2.13 | 3.97 | 20 | 0 | 20 |
| tile_n02 | 12.07 | 12.55 | 20 | 0 | 20 |
| type_l09 | 52.17 | 53.46 | 20 | 0 | 20 |
| flap_pt | 63.10 | 64.50 | 20 | 0 | 20 |
| whip_75.45 | 75.45 | 75.95 | 20 | 0 | 20 |
| cascade_m2 | 77.02 | 79.11 | 20 | 0 | 20 |
| surge_phys | 84.89 | 86.39 | 20 | 0 | 20 |
| cascade_cog | 89.17 | 90.36 | 20 | 0 | 20 |
| whip_91.60 | 91.60 | 92.10 | 20 | 0.17 | None |
| counter_year | 94.21 | 95.39 | 20 | 0 | 20 |
| whoosh_push | 95.05 | 96.55 | 20 | 0 | 20 |
| whip_101.15 | 101.15 | 101.65 | 20 | 0 | 20 |
| type_l19 | 102.17 | 103.47 | 20 | 0 | 20 |
| flap_l19 | 103.00 | 106.67 | 20 | 0 | 20 |
| whip_106.20 | 106.20 | 106.70 | 20 | 0 | 20 |
| paper_l20 | 106.63 | 108.20 | 20 | 0 | 20 |
| whip_111.35 | 111.35 | 111.85 | 20 | 0 | 20 |
| block_tw | 111.81 | 115.09 | 20 | 0 | 20 |
| whip_115.65 | 115.65 | 116.15 | 25 | 0 | 25 |
| paper_l22 | 116.10 | 117.00 | 25 | 0 | 25 |
| whip_131.50 | 131.50 | 132.00 | 12 | 0.32 | None |
| flap_n30 | 133.70 | 137.50 | 20 | 0 | 20 |
| whip_138.90 | 138.90 | 139.40 | 20 | 0 | 20 |
| whoosh_pull | 152.05 | 153.35 | 12 | 0.33 | None |
| cascade_u4 | 155.90 | 158.84 | 20 | 0 | 20 |
| score_tail | 173.60 | 176.97 | 22 | 1.63 | None |
