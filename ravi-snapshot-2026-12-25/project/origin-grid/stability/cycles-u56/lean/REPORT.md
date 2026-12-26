# CYCLES-LEAN + NATIVE-BENCH — lean-scene Cycles cost (Dec 24–25, 2026, 23:40–00:00 EST)

One Blender session (flock -w 5400, 2 threads, /tmp copies only; no production file touched).
Speed settings, same for every unit, on top of the Unit 1 preset (`kit/render_preset.py`: Cycles CPU,
3 samples, no denoise, max_bounces 0, transparent_max_bounces 5, 1280×720/30, filter 1.15, Standard):
persistent data on, spatial splits off, one tile, caustics off, light tree off in lightless scenes.
Sources: Blender 4.3 manual, Cycles > Performance / Light Paths (cited in `lean/native_bench.py`).

## Unit 6 lean (444 objects; the v6 copy was already grid-stripped, RSS 1.22 GB loaded)
Converted with `kit/light_to_cycles.py convert(cull_closed=True, blur_ratio=3.032)`;
242 closed objects backface-culled; preset check all true.

| Frame | light s | Cycles s | mean (limit 1.5) | p99 (limit 12) | big % (limit 0.5) | look-match |
|---|---|---|---|---|---|---|
| 300 | 0.19 | 12.68 | 2.29 | 33 | 2.16 | FAIL |
| 1500 | 0.08 | 9.97 | 1.65 | 23 | 0.94 | FAIL |
| 1950 | 0.06 | 7.76 | 1.05 | 10 | 0.38 | PASS |

- **Average 10.14 s/frame** (was 19.9 bloated). **Unit 6: 2346 × 10.14 ≈ 6.6 h. Unit 5 estimate: 3236 × 10.14 ≈ 9.1 h**
  (Unit 5 scene not opened; estimate from Unit 6 rate).
- Look-match improved vs CYCLES-U56 (mean 2.63/3.25/1.53 → 2.29/1.65/1.05) from blur calibration
  (measured size/σ = 3.032, so the old 3σ guess was already right) and closed-mesh backface culling.
  Remaining diff is mostly the f300 stray (below) plus edge noise (3 samples vs light's 4 coverage samples).
- **Stray object at f300 top-right identified:** the 12 alpha-0 `House 00–11 • shaft/head` arrows plus
  `House mean • shaft` (bbox x 902–1177, y 98–349). `light` skips alpha-0 objects; in Cycles the stacked
  alpha-0 layers exhaust transparent_max_bounces 5 and render black. Fix direction: hide objects whose
  alpha is 0 for the whole span (or raise transparent bounces, at render cost).

## Units 3 and 4, full Cycles (Unit 1 preset + same speed settings, /tmp copies)
| Unit | objects | frames | s/frame (3 frames) | avg | full unit |
|---|---|---|---|---|---|
| 3 | 1626 | 1–4084 | 12.11 / 11.00 / 13.59 | 12.23 | 4084 × 12.23 ≈ **13.9 h** |
| 4 | 1376 | 1–1962 | 11.15 / 14.05 / 16.00 | 13.73 | 1962 × 13.73 ≈ **7.5 h** |

Unit 2 was not measured in this session (brief covered U3/U4; NATIVE-BENCH register text also names U2).

## Bottom line
Lean scenes roughly halve the bloated cost but full Cycles is still ~10–14 s/frame on this VM
(2 threads), i.e. hours per unit, vs ~0.1–0.4 s/frame for the homemade renderers and 1–2 s/frame
reported for Unit 1. One production method (Cycles everywhere) is a multi-hour-per-unit render budget
unless per-frame cost drops further (samples/transparent layers/compositor are the remaining levers;
not measured here).

Files: `lean/out/native-bench.json`, `lean/look-match.json`, `lean/side_f0300/f1500/f1950.png`,
frames in `lean/out/`. Bug fixed on the way: `kit/light_to_cycles.py is_closed` crashed on
`to_mesh()` returning None (first run exit 1); guard added, rerun exit 0.
