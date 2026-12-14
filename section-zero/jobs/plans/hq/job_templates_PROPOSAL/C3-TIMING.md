# PROPOSAL (not active) — job template C3-TIMING
Pipeline/stage: JSON · timing
Status: draft for Hadi's consent (2026-12-14 18:07). Not wired into any cron, lane or queue.

## Purpose
Fix one timing finding (anchor/offset/word table) inside one unit compartment.

## Inputs / requirements
- check_all finding id
- TIMING_STANDARDS.json
- beat take + word table

## Steps
1. Express the time as {anchor, off} with a named standard; never a stored film time.
2. Re-resolve the chain from beat open; recheck overlap and container fit.

## Done-check
Finding gone in check_all; no new finding in the same unit.

## Commit signature
`cd plans && timeout 600 python3 context/jobcommit.py C3-TIMING-<U|B id>-<HHMM> "<one line>" --author <lane: context|learning|reviews|dispatcher|noema|ravi> --files jobs/ctx/<row>.md <target files>`
One row file + its targets per commit. No GitHub calls from the worker.

## Measured size (PIPELINES_PROPOSAL.md § sizes)
- Atomic jobs per deliverable: 0–4 per unit (est; C3-ONSET/WORDTABLE rows only)
- Duration per job: n/a
- Rework: n/a (thin)

## Lessons baked in
- L-815 time has one source; every event is anchor + standard
- L-824 a constant shift anchors the first word and breaks the last
- Key is `off`; `offset` refused
