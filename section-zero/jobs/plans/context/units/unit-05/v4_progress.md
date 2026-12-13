# Unit 5 v4 visual rebuild — progress (2026-12-13 04:13 EST)
Not approved; visuals under rework after Hadi review 03:47. Raw Blender Cycles renders (no balloons yet):
- P2 real B033 photograph as a print in the void: v4work/render/p02.png
- P3 closer on the print, glowing 3D size/history axis tubes: v4work/render/p03.png
- P4 13 lit 3D arrows, size×history, no rectangle/photo: v4work/render/p04.png
- P5 camera tilts oblique, no board/plane: v4work/render/p05.png
Next: P6–P9 (speed, ghosts, tags), P13–P18 slow reveal + 3D bend, P21–P25 average/boatness.
- 04:53: also rendered P6–P9 (speed, ghosts, tags, film-style axes), P13–P16 slow reveal, P17 3D bend near the local origin (v4work/render/p17.png); tagged versions in panels_v4/. Rendering P18–P27 next (Cycles CPU, ~2.5 min/panel under shared load).

## 2026-12-13 ~08:50 EST — fresh check v6 (different worker): 3 OK / 24 OFF → fixes in progress
- Systemic: emission-only tubes read as flat 2D neon strokes → arrows now LIT (Principled + clearcoat + small emission, key/rim/fill), lesson L-522 + HQ lesson-L-522-u05v4-lit.
- Tags now placed from data just past their own arrowhead (leader lines), arrowheads are obstacles.
- Head-on views remapped (size right, history up seen from the tips side): P13 continues P12's layout, P27 unmirrored.
- P17 bend: end directions = word − shared mean → curls back / down / up / forward around the origin.
- P7 ghosts only on 3 fastest + 3 slowest, speed label back; P11/P12 desc = held film frames; desc "12 printed tags + unlabelled cutter dot".
- Re-rendered lit (render_slot, one at a time): P4, P5, P6, P7, P8, P9, P15, P17, P18 done; P19–P27 + redo P3/P13/P14/P16 queued.

## v8 (2026-12-13 ~13:55 EST)
- Fresh check v7 (agent 4df88919): 19/27 CONFIRMED; OFF P3 P8 P9 P13 P16 P17 P19 P24.
- Fixes: shafts 1.45x thicker, 32 samples (noise); P3 axes lit grey tubes, history axis shortened under the tag; P8 camera raised 13 deg; P9 axes positive halves only, thin grey lit, "history" label at its head; P12 NEW 3D head-on render (same layout P13 continues; P11 stays the held film frame); P16 low view from behind/below the far origin; P17 trireme given its own direction (dir_override), camera higher for depth, label moved off shafts; P19 head-on from the other side; P24 lettering moved off shafts.
- All 23 render panels re-rendered through render_slot.sh (one hold per batch, queue waits ~20-35 min; two runtime restarts killed the chain, relaunched from the last RENDERED panel).
- Pre-check PDF v4work/test_v8.pdf (21 pages, raw 72.5). Fresh check v8 by a different worker running -> fresh_check_v8.md.

## FINAL (2026-12-13 14:41 EST)
- Fresh check v8 (agent fa40a718): 23/27; OFF P8 P9 P12 P24. After v8: P8 camera re-fit (min head separation 44 px, all heads distinct), P24 reframed (head clear of balloon, runabout head in frame), P9 axis labels at their own axis heads with leaders. Not re-checked by a fresh worker.
- Open: P11->P12 layout jump (film frame vs photograph layout) - decision owed.
- Final PDF unit-05-storyboard-v4.pdf: 21 pages, raw 85.9, gate FAIL -> score 79 (cap), cover note on page 1. sha256 be51dd71ca4b1f5c3797d69cfc8a2c368ae8a41013a2f320973256ff59d2ccf2. Copy in ~/workspace/your_files/section-zero/.
- jobcommit UPDF-MATCH-U05 queued 14:41 (37 text files); landing not yet seen.
