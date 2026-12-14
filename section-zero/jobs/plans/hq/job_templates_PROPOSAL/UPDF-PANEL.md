# PROPOSAL (not active) — job template UPDF-PANEL
Pipeline/stage: Unit PDF · 3 panels
Status: draft for Hadi's consent (2026-12-14 18:07). Not wired into any cron, lane or queue.

## Purpose
Make or fix one comic panel (or one 2x2 page) faithful to the current video and the visual grammar.

## Inputs / requirements
- PANEL_SPEC.md, VISUAL_GRAMMAR_STANDARD.md, LETTERING_STANDARD.md
- beat timing + locked lines
- real frames where they exist; reference photos for look

## Steps
1. Build the panel from real frames or the styled reference; balloons placed by code with exact text, max 2, never over the picture.
2. Describe the image in words; score it against the ask, sense and taste at phone size (390 px).
3. A reviewer other than the maker scores it; below 8/10 = redo.
4. Run visual_show_gate.py on the image.

## Done-check
visual_show_gate PASS; non-maker score ≥8/10 recorded in the row; balloon text == locked line.

## Commit signature
`cd plans && timeout 600 python3 context/jobcommit.py UPDF-PANEL-<U|B id>-<HHMM> "<one line>" --author <lane: context|learning|reviews|dispatcher|noema|ravi> --files jobs/ctx/<row>.md <target files>`
One row file + its targets per commit. No GitHub calls from the worker.

## Measured size (PIPELINES_PROPOSAL.md § sizes)
- Atomic jobs per deliverable: 10–58 per unit (U1–U5), median 14
- Duration per job: n=60 reported 1–9, med 3; UPDF cycle med 103 (53–225)
- Rework: redo <1% · effective-no 4% (rejections arrive as Hadi feedback, see UPDF-APPLY)

## Lessons baked in
- M-23 no visual reaches Hadi without a written aesthetic critique
- L-823 a component seed pass is not a panel pass
- Local arrows straight from the origin; bent only in ARC-6 (U6 feedback 14:26)
- M-01 scores read from the file, never from worker text
