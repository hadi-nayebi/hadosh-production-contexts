# UPDF-MATCH-U05 — Unit 5 storyboard v3 -> v4 visual rebuild, 2026-12-13 14:30 EST

Hadi rejected v3 at 03:47 EST ("not visually good… push it under 80… not approved yet"). v4 rebuilds the visual layer as real 3D.

## STATS
panels=27 rendered_3d=23 film_frames_kept=3 (P1 hinge, P10, P11) photo_panels=2 (P2/P3 = film B033 photograph) beats=11 heads_per_local_space=13 balloons_max=2
fresh_rounds=3 fresh_v6_confirmed=3 fresh_v7_confirmed=19 fresh_v8_confirmed=23 fresh_v8_off=4 (P8 P9 P12 P24; P8/P9/P24 fixed after v8, not re-checked)
score_cap=79 cover_note=visuals under rework after Hadi review 03:47, not approved json_writes=0
renders_via_render_slot=all (tools/render_slot.sh, one at a time)

## CLAIMS
- All rendered panels are Blender 4.2 Cycles renders from seeded data: context/units/unit-05/v4work/scene_u05_v4.py + data_u05_v4.json + shots_u05_v4.json
  (lit Principled tube+cone arrows, camera-relative key/rim/fill; local-space bend = cubic Hermite tangent blend, curvature concentrated near the local origin, documented in context/units/unit-05/PROMPTS.md).
- No 2D fans, no flat planes/boards/shaded areas; P17 shows 13 visible arrows bending near the local origin (fresh_check_v8.md CONFIRMED).
- Independent checks by three different workers: context/units/unit-05/fresh_check_v6.md 3/27, fresh_check_v7.md 19/27, fresh_check_v8.md 23/27.
- Open: P11->P12 layout jump (film's held frame vs photograph layout) — decision owed; listed in consolidation_v4.json left.
- Lessons: plans/hq/LESSONS.md L-465 (fresh check names fans/planes/3D/style/source image) and L-522 (emission-only tubes read flat; measured shaft gradient), HQ messages lesson-L-465-u05v4-0419 and lesson-L-522-u05v4-lit.
- Transcript untouched: context/units/unit-05/TRANSCRIPT_LOCKED.md.

## v5 (2026-12-13 ~19:20 EST) — film arrangement, fresh check 27/27
- Decision applied (ground truth = current film): P12–P27 re-rendered on the film's held-frame arrangement (staging b051-055.json spaces.b052 tip-*, head-on f=1000). Each word keeps its v4 colour at the film tip of the same-coloured arrow; runabout (v4's second orange) takes the film coracle slot + lime #daf18f from P12 on (P4–P9 keep orange = known weakness).
- Engine: units/unit-05/v5work/scene_u05_v5.py (tipvec: tip = T0 + along·a + k·(Dc−along)/Dc·(film_x·Y + film_z·Z), k 0.0085, Dc 10.46), data_u05_v5.json, shots_u05_v5.json, overlay_u05_v5.py + spec, preview.py / camfit_speed.py (cheap projector camera fits before Cycles). All renders sequential via tools/render_slot.sh (run_slot.sh, one panel per hold); 2 VM restarts mid-chain, relaunched from last rendered panel.
- v4 rules kept: lit tube+cone arrows, v4 thickness (not thickened), 13 arrows, P17 equation bend (Hermite) at local origin with labelled leader, slow reveal P13–P16. P22–P24 coloured arrows dimmed (alpha 0.45).
- Fresh checks (independent workers, built nothing): v9 21/27 → v10 25/27 → v11 26/27 → v12 27/27 CONFIRMED (incl. P8/P9 re-fits, P11 now end-of-recede film frame 340.8 s + recede rings, P22/P23/P25 fixes). P10/P11→P12 confirmed clean push-in, no colour jump.
- visual_gate PASS (FRESH=fresh_check_v12.md); raw 90.2, score 79 (L-465 hard cap until Hadi re-reviews visuals; Hadi 03:47).
- Open weaknesses (checker notes): end-on heads read as beads on pins (P12 P16 P19 P26 P27), thin shafts P26 (thickness = Hadi's call), runabout orange→lime after P9, P17 lower arms splay slightly, P26 line says "local origin" over the far origin, average arrow absent in P27.
