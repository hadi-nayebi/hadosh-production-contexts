# PROPOSAL (not active) — job template UPDF-FRESH
Pipeline/stage: Unit PDF · 6 assemble + fresh check (80 / 99)
Status: draft for Hadi's consent (2026-12-14 18:07). Not wired into any cron, lane or queue.

## Purpose
Assemble the PDF, print page 1, then a producer-excluded fresh check on the exact SHA.

## Inputs / requirements
- all panels gate-PASS
- pdfscore.py
- narration appendix

## Steps
1. Print page 1 (score, ETA, version changes, gaps) BEFORE the check.
2. Fresh worker (not producer) checks the exact SHA; record SHA in the row.
3. Score from pdfscore.py; cap 79 while unstamped; never rebuild after the check under the same SHA.

## Done-check
Fresh-check row cites the PDF SHA it read and pdfscore output; score ≥80 only with a real visual in every panel.

## Commit signature
`cd plans && timeout 600 python3 context/jobcommit.py UPDF-FRESH-<U|B id>-<HHMM> "<one line>" --author <lane: context|learning|reviews|dispatcher|noema|ravi> --files jobs/ctx/<row>.md <target files>`
One row file + its targets per commit. No GitHub calls from the worker.

## Measured size (PIPELINES_PROPOSAL.md § sizes)
- Atomic jobs per deliverable: 0–1 per version, 5–9 versions per unit → 5–9 (est; rows thin, n=4)
- Duration per job: n=3 reported 2–8
- Rework: n/a

## Lessons baked in
- M-01 build→check→rebuild-for-score loop (U04 v7)
- L-832 builder check is not independent
- L-786 own render flip is not shared binary proof
- Dispatcher timeouts on long PDF rows (U6 v5 14/20 panels; Noema n-1589): split assembly from panel work
