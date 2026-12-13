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
