# CTX-S-B037 — S (story/visual) pass for B037

- Job: CTX-S-B037, row 0409. Start 13:51, end 13:54 EST. Cap 3 min.
- What added (in B037.md, same job, after this report + row flip):
  - `## STORY` (4 bullets): the lifted grid IS the reference speed (zero); signed height above = faster, below = slower; payoff of B036 "third number straight up"; setup for B038 independence and B039 map-with-speed; Hadi's wave/ripple requirement as a story beat (grid must arrive, not pop in).
  - `## VISUAL` (6 bullets): the beat's visual sequence in cut order with cut@ times and live status — camera fixed → grid lifts with light wave → SPEED axis + label → brown speedboat arrow grows → chip 0→2→3 → teal SPEED arrow grows down → houseboat drops below the plane.
  - GAPS closed: open_questions[2] (brown vs teal arrow naming reconciled from scene.py:157,160 + FRM frames); the unsourced PROPOSED story/visual bullets (src: none, pass: ?) now exist as sourced ## STORY / ## VISUAL items.
  - PASSES entry for CTX-S-B037; plan_ready line annotated "S done" (still no — CONCEPTS ids, refspeed conflict, H2, plaque decision still open).
- Sources used (all already in B037.md, no new source reads this pass — S synthesises C+W+H): EVENTS table (CTX-C-B037-FRM, 12 frames 244.04–249.54), CONCEPTS C036-039-1, HADI Doc quotes 2026-12-07, glaze/scene/scene.py:148-160, CLOCK.md B037, style b036-040.style.md.
- Playbook defect: playbooks/CTX.md v14 FAMILIES has no S-pass definition (no format, no effective test for S); S is dispatched only by HQ order hq-20261211-1338 text. The worker inferred the format (## STORY + ## VISUAL, sourced bullets, gaps from the GAPS list) from the task brief.
- No JSON, fragment, branch or asset written. json_writes=0.

STATS new_items=10 sourced_items=10 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
CLAIMS:
1. STORY: the lifted grid is the reference speed (zero); height above the plane = faster, below = slower — src: .sz_jobs_base/jobs/P062-full-video/final_script.json B037 line ("Let this grid mark a reference speed…") + B037.md ## CONCEPTS C036-039-1.
2. VISUAL: beat's visual sequence in cut order — grid lifts 245.04–245.54, SPEED label 245.54–246.04, brown arrow grows 247.04–248.04, chip 0→2→3 at 247.04–248.04, teal arrow grows 248.04–249.54, houseboat drops 249.10–249.54 — src: B037.md ## EVENTS table (CTX-C-B037-FRM frames 244.04–249.54).
3. STORY: the grid must arrive with a wave/ripple effect, not pop in — Hadi's direction for this beat — src: plans/context/doc_comments.json, Hadi Doc comment 2026-12-07T04:03:26Z (quoted in B037.md ## HADI).
4. GAPS: open_questions[2] closed — brown arrow = speedboat origin→boat vector, teal arrow = SPEED arrow growing down from grid level toward the houseboat — src: ~/workspace/section-zero/assets-intake/glaze/scene/scene.py:157,160 + B037.md ## EVENTS rows cut 247.04–249.54.
5. STORY: the grid-lift story beat (B037) completes its boat motion in B038 — the lift starts here, the boats rise/drop across the B037>B038 edge — src: glaze/checkpoint.json end_beat 37 + CLOCK.md B037 (cut 244.04–249.82) / B038 (cut 250.64–259.06) + B037.md ## EVENTS (speedboat lift missing in B037, live B038 265.515–267.515).
