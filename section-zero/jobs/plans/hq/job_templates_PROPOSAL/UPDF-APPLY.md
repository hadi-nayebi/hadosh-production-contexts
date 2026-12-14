# PROPOSAL (not active) — job template UPDF-APPLY
Pipeline/stage: Unit PDF · 7 Hadi feedback (80→99→100)
Status: draft for Hadi's consent (2026-12-14 18:07). Not wired into any cron, lane or queue.

## Purpose
Apply one item of Hadi's checkpoint feedback to the unit PDF.

## Inputs / requirements
- unit-NN/HADI_FEEDBACK_<stamp>.md (his exact words)
- current PDF SHA

## Steps
1. Turn each feedback sentence into one atomic row (one item each).
2. Apply, re-gate the touched panels, re-run carry for touched elements.
3. Scores sized by his score: 90 = surgical, 80 = moderate (MEMORY 06:03).

## Done-check
Each feedback item has a row with before/after panel ids; new version passes UPDF-FRESH.

## Commit signature
`cd plans && timeout 600 python3 context/jobcommit.py UPDF-APPLY-<U|B id>-<HHMM> "<one line>" --author <lane: context|learning|reviews|dispatcher|noema|ravi> --files jobs/ctx/<row>.md <target files>`
One row file + its targets per commit. No GitHub calls from the worker.

## Measured size (PIPELINES_PROPOSAL.md § sizes)
- Atomic jobs per deliverable: 11–27 per unit (U1–U5), median 17
- Duration per job: n=67 reported 2–30, med 3
- Rework: redo 2%

## Lessons baked in
- 80 → Hadi → 99 (Hadi 2026-12-14 15:09)
- Real 99, never leave 5–7% for Hadi (2026-12-12 15:33)
- L-830 parent settles only when its redos are verdicted
