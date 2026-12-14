# PROPOSAL (not active) — job template UPDF-CARRY
Pipeline/stage: Unit PDF · 5 carry/self-consistency
Status: draft for Hadi's consent (2026-12-14 18:07). Not wired into any cron, lane or queue.

## Purpose
Check the unit against the approved previous unit (carry-in = previous carry-out) and the next one.

## Inputs / requirements
- previous unit APPROVED PDF + carry_out
- VISUAL_GRAMMAR_STANDARD.md
- CARRY_CHECK template (unit-06/CARRY_CHECK_U5.md)

## Steps
1. List every carried element (star/tags, origin marker, colours, labels, framing, materials).
2. Mark each C-item kept/changed/broken with panel id.
3. Mint one fix row per broken item; never fix inline in the check row.

## Done-check
Carry table complete with zero unexplained breaks; fix rows minted for each break.

## Commit signature
`cd plans && timeout 600 python3 context/jobcommit.py UPDF-CARRY-<U|B id>-<HHMM> "<one line>" --author <lane: context|learning|reviews|dispatcher|noema|ravi> --files jobs/ctx/<row>.md <target files>`
One row file + its targets per commit. No GitHub calls from the worker.

## Measured size (PIPELINES_PROPOSAL.md § sizes)
- Atomic jobs per deliverable: 6–18 per unit (U1–U5), median 13
- Duration per job: n=35 reported 1–14, med 4
- Rework: redo 12% · effective-no 23% (highest PDF stage)

## Lessons baked in
- L-845 carry-in is the previous carry-out, not the opening scene
- U6 carry check found C1–C12 (symmetric star, colour map, age relabel, framing jumps, flat 2D fan…)
- M-01 page-1 score must be the checked one
