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
