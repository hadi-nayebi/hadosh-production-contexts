# PROPOSAL (not active) — job template UPDF-NARR
Pipeline/stage: Unit PDF · 4 visual narration
Status: draft for Hadi's consent (2026-12-14 18:07). Not wired into any cron, lane or queue.

## Purpose
Write the visual story narration + why-it-works for one unit, per beat with time.

## Inputs / requirements
- VISUAL_NARRATION_STANDARD.md
- current panels + beat clock

## Steps
1. Per beat: time, camera move and why, every asset named, frame position, appear/move/transform/leave.
2. Add a why-it-works segment (how the picture complements the line).
3. Regenerate the PDF appendix; check the generated view did not refuse silently.

## Done-check
Every beat of the unit has narration + why-it-works; no 'On screen/moving' one-liners left.

## Commit signature
`cd plans && timeout 600 python3 context/jobcommit.py UPDF-NARR-<U|B id>-<HHMM> "<one line>" --author <lane: context|learning|reviews|dispatcher|noema|ravi> --files jobs/ctx/<row>.md <target files>`
One row file + its targets per commit. No GitHub calls from the worker.

## Measured size (PIPELINES_PROPOSAL.md § sizes)
- Atomic jobs per deliverable: 0–2 per unit (U1–U5) — thin history (est 1–3)
- Duration per job: n=6 reported 2–10, med 5
- Rework: redo 0% (n=10)

## Lessons baked in
- Hadi 2026-12-13 21:41 visual narration in every PDF ≥80
- L-847 a generated-view refusal is a lost review: check the output exists
