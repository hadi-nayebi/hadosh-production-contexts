# REVIEW-CTX-STYLE-B040 (REVIEW-CTX-STYLE-B040-RW, row 2417) — reviewing CTX-STYLE-B040 (row 2345, B040, STYLE, ARC-4)
start 18:49 end 18:57 EST. OBSERVE only, json_writes 0. Sources opened: cut review-cut-2e35928.mp4 @264.6/265.1/266.5 (ffmpeg -ss t -frames:v 1, PIL pixel samples), assets-intake/workshop/ending.py:15-30, MATERIAL_PROGRESSION.md (Stage 3 table), context/b036-040.style.md (R-122) + reports/STYLE-b036-040.md.

## Verdicts (report CLAIMS 1–5)
1. Speedboat ray orange (132,79,28) @(478,120), 264.6 — **ok** (exact at 264.6 and 265.1; (127,77,37) at 266.5).
2. Houseboat ray green ~10 px near head @y=330 — **ok** (264.6: green (44,129,94)…(20,67,33) x=490–500).
3. Tray cream (191,179,157), rim sage (79,103,80) — **ok** (exact @264.6; ±2 at 265.1/266.5).
4. B039–B043 objects absent, labels only — **ok** (MATERIAL_PROGRESSION.md Stage 3 row B039–B043; frame 266.5 shows rays + plates only, no vessel).
5. Card frame (133,139,127)/(224,230,226), 2D card 176×86 @(26,594), 3D card → 200×112 @(210,580) — **ok** (ending.py:17-18, 26-29; frame 266.5 shows two framed cards bottom-left at those positions).

Also confirmed: camera held (identical framing 264.6→266.5); no neon floating grid; background blurred window.

## Extra finding — WRONG (1)
- style.arrows and OPEN-neighbours bullets say houseboat **+ cutter** GREEN. Cut: at 264.6 only the green houseboat shaft exists (cutter plate ghosted); from 265.1 an **amber** shaft (193,131,36)…(130,78,18) appears beside it at x≈492–502, y=330–420, running to the cutter plate. Cutter ray = amber/orange, not green. The R-122 sheet line "houseboat+cutter green (32,95,77) when focused" is contradicted by the cut for B040 and was copied without checking the cutter shaft.

Counts: new_items 8, sourced 8, verified_ok 5, verified_wrong 1, gaps_closed 0, events_added 0 → effective: no (STYLE family rule: close ≥2 gaps). plan_ready no.

playbook fix: STYLE workers must pixel-sample EVERY coloured ray they name (not just one per colour group) and sample a frame after any plate fade-in ends; sheet colour rows are hypotheses until sampled in the beat's own frames.
