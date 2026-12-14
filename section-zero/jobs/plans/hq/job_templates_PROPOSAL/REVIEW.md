# PROPOSAL (not active) — job template REVIEW
Pipeline/stage: All pipelines · independent review
Status: draft for Hadi's consent (2026-12-14 18:07). Not wired into any cron, lane or queue.

## Purpose
Independently verdict one done row (effective yes/no) from fresh files.

## Inputs / requirements
- the row + its target at fresh head
- producer id (excluded)

## Steps
1. Claim exclusively before verifying.
2. Re-run the row's check on shared bytes; read the targeted fragment.
3. Verdict with evidence; effective-no names the redo.

## Done-check
reviewed_by stamped with evidence; flip visible in the row at head.

## Commit signature
`cd plans && timeout 600 python3 context/jobcommit.py REVIEW-<U|B id>-<HHMM> "<one line>" --author <lane: context|learning|reviews|dispatcher|noema|ravi> --files jobs/ctx/<row>.md <target files>`
One row file + its targets per commit. No GitHub calls from the worker.

## Measured size (PIPELINES_PROPOSAL.md § sizes)
- Atomic jobs per deliverable: 24–124 per unit (U1–U5)
- Duration per job: n=99 reported 1–62, med 2; verdict throughput ~170/day (stamps, 4 days)
- Rework: redo 7%

## Lessons baked in
- L-781/L-800/L-803 review claim exclusive on every flip path
- L-808 eligibility excludes inline-effective variants
- L-827 already-verdicted target settles a duplicate
- L-832 builder check is not independent
- M-02 one denominator for backlog numbers
