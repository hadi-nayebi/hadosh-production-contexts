# PROPOSAL (not active) — job template ALT-VARIANT
Pipeline/stage: A/B
Status: draft for Hadi's consent (2026-12-14 18:07). Not wired into any cron, lane or queue.

## Purpose
Add or select one A/B variant at the level of the varying thing, same end_state.

## Inputs / requirements
- default branch
- variant source (Hadi words or approved idea)

## Steps
1. Add variant with identical end_state; default plays and never blocks.
2. Fork UI: small corner circles, countdown to default.

## Done-check
Validator passes for both branches; default unchanged.

## Commit signature
`cd plans && timeout 600 python3 context/jobcommit.py ALT-VARIANT-<U|B id>-<HHMM> "<one line>" --author <lane: context|learning|reviews|dispatcher|noema|ravi> --files jobs/ctx/<row>.md <target files>`
One row file + its targets per commit. No GitHub calls from the worker.

## Measured size (PIPELINES_PROPOSAL.md § sizes)
- Atomic jobs per deliverable: 3–7 per unit (U1–U5)
- Duration per job: n=19 reported 1–8, med 2
- Rework: redo 3.5%

## Lessons baked in
- A/B variants first-class, defaults never block (North Star)
- Approved transcript changes only as alternates
