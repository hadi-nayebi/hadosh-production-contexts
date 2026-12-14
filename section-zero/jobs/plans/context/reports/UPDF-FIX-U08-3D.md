# UPDF-FIX-U08-3D (row 21835) — Unit 8 storyboard v2, 2026-12-13 20:47 EST

Result: `plans/context/units/unit-08/unit-08-storyboard-v2.pdf` (10 pages, 5.8 MB,
sha256 94ccdef73c77ae06e48745c0378d913886b6736c032296f4027f0d77313f181a),
score **82.5** (consolidation_v2.json computed, visual_gate PASS, no cap).

- All 17 panels re-rendered as deterministic code 3D (panels_v2.py, seeded):
  perspective, depth-sorted lit shaded tubes + cone heads, no 2D fans/flat
  planes/shaded areas; local arrows bend near origin by seeded equation
  theta=bend*exp(-r/0.45); 13 arrowheads/local space; sphere stems end in
  surface points (tips hidden). Renders only via tools/render_slot.sh, chunked.
- Labels ≤2/panel (cap 6); fly-over one concept lit: P9 man/woman,
  P10 brother/sister with man/king maps dim unlabelled.
- Times: desc_v2 unit clock verified against TX-U08-LOCK 11021 take plan
  (work/11021/plan.json): B079.1 0.0 → B082.8 ends 86.0 s, beat boundaries
  match plan starts exactly; P3/P4 and P9/P10 splits are sentence-proportion
  estimates. Live absolute offset (audio-layer pauses) not claimed.
- Fresh check independent, 3 workers/rounds (fresh_check_v2.md):
  round1 6/17 → fixes → round2 13/17 → fixes → round3 4/4 = **17/17 CONFIRMED**.
- visual_gate.py gate(desc panels, panels_v2, fresh=fresh_check_v2.md) = PASS [].
- TRANSCRIPT_LOCKED.md untouched. No GitHub calls, no staging, no live edits.
- Prior partial v2 work (panels 1–6, desc/consolidation drafts) completed,
  not restarted; P13 rise and P14 balloon reading order fixed en route.

Left: Noema cross-check (5 pts), Hadi visual stamp (80% checkpoint passed at
82.5), film build rows for 17 NEW VISUAL panels, live absolute offset.
