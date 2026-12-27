# Review: kit/origin_grid.py (review worker, Dec 23, 2026 ~19:45–19:55 EST)

Changed nothing. One Blender re-run of the selftest under `flock -w 60` on the absolute lock (46 s). Timing checks below used `og.Spec` in plain python (no bpy).

**Overall: PASS for the kit. 2 FAILs in the planned placements (U5 B, U6 D2): as written in RESEARCH.md, the kit's own guard refuses them. Re-time before building. 4 FLAGs.**

## (1) Same vocabulary as Unit 4 v3: PASS, with one flag
Evidence: `proofs/sbs-u4v3-f176-vs-kit-f059.png`, `proofs/sbs-crop-2x.png` (2× zoom; pixel readings halved).
- Line rhythm: matches. Even lattice, two principal axes slightly brighter, lines about 1–2 px (2–3 px in the 2× crop).
- Oval fade: matches. Lines dim and thin toward an oval edge in both frames.
- Cream ring: matches. A thin ellipse lies in the grid plane, centred on the origin, at the same moment (+23 f).
- Centre-out build: code matches Unit 4 (lag = round(|offset|·10/L), 30-frame grow, ~55 f total). The phone strip at f35 shows the centre lines first.
- **FLAG A:** the kit ring and lines are visibly dimmer than Unit 4's. At +23 f the ring is grey-cream, where Unit 4's is bright cream. This is by design: computer-space alpha is 0.34, and luminance is capped below the dimmest shaft (worst case 0.95 of the shaft). It is still the same vocabulary, just calmer. Hadi judges the brightness in the first real unit render.

## (2) Event shape and guards: PASS, with one flag
- The peak is `pulse_word + 4`, and the cream colour key sits at ring start + 8 = the peak. The ring lasts 54 frames, radius 0 → 0.069 L (+5) → 1.357 L → 1.589 L, thinning 0.98 → 0.41 → 0. Opens → one ring → thin to 0.48 and dim (18 f) → outer lines retract (24 f). Matches RESEARCH.md.
- Guards (checked in code and the selftest): the guard refuses a pulse before the grid appears, a pulse after the grid has left, an exit before the centre lines finish, a bright pulse inside a quiet range, and an event outside 70–100 f unless `allow_long`. Selftest g_quiet_refused and g_long_refused are both true.
- **FLAG B:** the quiet guard only covers the bright part (ring0 to ring1−14). In the last 14 frames the ring is still at alpha 0.95 and still expanding (it fades over only the last 2 frames). So a question pause that starts up to 14 frames before the ring ends is not refused, even though a ring is still moving on screen. Recommend the guard cover ring0 to ring1, or pass quiet ranges with 14 frames of margin.

## (3) Selftest is real: PASS
- Re-run (`review-kit/rerun/`, log `review-kit/rerun.log`): `ORIGIN GRID SELFTEST PASS`, exit 0, 46 s. Every key in the re-run results.json equals the delivered `selftest/results.json`.
- Results: (a) edge-on 35.1° (≥15); (b) ring visible at 400 px on 72/72, 67/72 and 67/72 samples (f44/59/74); (c) label region max diff 0–1 with the grid on; (d) arrowhead boxes identical, pixel-count change max 0.0016; (e) worst grid luminance 0.95 of the dimmest shaft; (f) 608 adapter values compared, max relative difference 0.0; (g) guards refuse.
- Caveat: the test scene is synthetic (13 arrows and one card), so it doesn't stand in for the Unit 5/6 scenes. See FLAG C.

## (4) Phone strip: PASS
`proofs/kit-event-phone400-strip.png`: at 400 px the grid reads as a faint lattice and the ring is clearly visible at f59, f74 and f83. Arrows and heads stay dominant, and the label card is clean. Nothing competes.

## (5) Placement risks

| Placement | Result | Evidence / fix |
|---|---|---|
| **U5 B** (bend, appear ~1660, peak ~1688, gone by ~1722 per RESEARCH) | **FAIL as planned** | `Spec` refuses it: the pulse ends f1734, after the grid has left (f1722). A 54-frame ring peaking at 1688 can't be gone before the "identical" light sweep at 1725. Options: (i) pulse on "local" (word 1676): appear 1648, leave 1726, ring 1672–1726, which overlaps the sweep by about 1 frame (recommended); (ii) keep the peak on "origin": leave ≥1734 (≈1740 normal), so the grid exit runs over the first ~15 frames of the sweep. Both pass the guard. |
| **U5 C** (appear 2895, word 2923, leave 2990) | PASS | 95 f, ring 2919–2973. Gone before the end hold. The exit starts at 2948, while the ring is still expanding (FLAG D). |
| **U5 A1** (303–543, word 482, `allow_long`, `z_axis=False`) | PASS / FLAG | Ring 478–532, exit 501–543. Check that the kit's exit and the existing photo-02 crossfade (530–543) don't double-fade. With `z_axis=False`, the scene's dashed speed axis is the grid's Z: confirm it passes through the grid origin at every frame (Hadi's standard requires a Z axis). |
| **U5 A2** (694–880, word 714) | PASS / FLAG | Ring 710–764 ends before "boats?" (772), so the pause stays quiet. The same `z_axis=False` check applies. |
| **U6 D2** (321–565, pulse on "dimensions" 534) | **FAIL as planned** | Refused: the ring ends at f584, after the grid has left at f565 (with the axes). Spanning 321–590 needs `allow_long`, which the doc reserves for an existing grid, and D2 isn't one. Options: (i) a standard event appear ~505, word 534, leave ~590 (85 f): the grid opens late, around "picture three dimensions", not with the axes at 321, and outlives the axes by about 25 frames unless their fade is extended; (ii) open with the axes at 321 under `allow_long`, extending the axis fade to about 590. Recommend (i) plus a matching axis-fade extension. Re-read word frames from the v2/v3 mix (Unit 6 v2 is 6 frames longer than the Cut 16 numbers). |

- **FLAG C (scene integration):** `scene_shaft_floor` takes the minimum over every shaft-named object whose alpha is ≥0.05, including off-screen or faded context arrows, and the name patterns are broad ('arrow', 'Ray', 'bend'). One faint context arrow can cap the grid close to invisible. In object/Cycles scenes, `o.color` can be the default white, which makes the cap meaningless. Also, 'drum'/'Drum' is a label pattern, so in U6 D2 the large drum objects will mask the grid wherever they overlap it. In each unit build, print the per-frame `floor_min` and the masked count from the bake report, and check one frame per event at 400 px before rendering.
- **FLAG D (minor):** in B, C and A1 the exit (thin and dim) starts while the ring is still expanding. In Unit 4 the exit came long after the pulse. It's within spec; judge it on the first render.
- Head masking means arrowhead pixels stay unchanged, which is compatible with the Unit 5/6 flicker fixes (selftest d).
