# PROPOSAL (not active) — job template CHECK-ALL
Pipeline/stage: JSON · check loop
Status: draft for Hadi's consent (2026-12-14 18:07). Not wired into any cron, lane or queue.

## Purpose
Run core check_all over every unit; mint rows for findings; loop to zero.

## Inputs / requirements
- plans/core/compartments/check_all.py
- compartments.config.json

## Steps
1. Run on the fresh head.
2. exit 1 → one row per finding class per unit; exit 3 → name the missing/non-c3 units.
3. Never close with findings>0 or missing>0.

## Done-check
check_all exit 0 with all 14 units present.

## Commit signature
`cd plans && timeout 600 python3 context/jobcommit.py CHECK-ALL-<U|B id>-<HHMM> "<one line>" --author <lane: context|learning|reviews|dispatcher|noema|ravi> --files jobs/ctx/<row>.md <target files>`
One row file + its targets per commit. No GitHub calls from the worker.

## Measured size (PIPELINES_PROPOSAL.md § sizes)
- Atomic jobs per deliverable: 1 per loop, loops per unit until 0 (est 2–4)
- Duration per job: n/a
- Rework: n/a

## Lessons baked in
- L-826 a check's grep token must exist in the target before done
- L-783 gate flip runs the consumer check, not a grep
- L-802 planted test format copies the live format
