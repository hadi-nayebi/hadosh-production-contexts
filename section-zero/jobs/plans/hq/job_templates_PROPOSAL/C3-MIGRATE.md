# PROPOSAL (not active) — job template C3-MIGRATE
Pipeline/stage: JSON · migration
Status: draft for Hadi's consent (2026-12-14 18:07). Not wired into any cron, lane or queue.

## Purpose
Migrate one unit's staging compartment to compartments/3 (one file per unit, beats inside).

## Inputs / requirements
- system/scenes/section-zero/unit-NN.json (staging)
- to_compartments3.py, compartments.config.json
- COMPARTMENT_HIERARCHY.md

## Steps
1. Convert; place each element at the depth where it breaks least.
2. Repoint compartments.config.json to include the unit in the same commit.
3. Run core check_all.py on shared bytes (not a private staging copy).

## Done-check
check_all exit 0 for that unit at fresh head; config lists the unit; identity diff vs pre-migration renders = 0.

## Commit signature
`cd plans && timeout 600 python3 context/jobcommit.py C3-MIGRATE-<U|B id>-<HHMM> "<one line>" --author <lane: context|learning|reviews|dispatcher|noema|ravi> --files jobs/ctx/<row>.md <target files>`
One row file + its targets per commit. No GitHub calls from the worker.

## Measured size (PIPELINES_PROPOSAL.md § sizes)
- Atomic jobs per deliverable: 1 migration + 1–2 redo + 1 review per unit = 3–5 (est from 14 rows)
- Duration per job: n=13 reported 2–8, med 3
- Rework: first-pass effective-no 9/14 = 64%

## Lessons baked in
- L-844 landing without config repoint recurs
- L-820 place by story, check by container, core is generic
- L-841 checker blind to landed files
- Noema n-1589: review fails when proof lives only in unshared staging (52887 class)
- History: 9 of 14 first passes came back effective-no (52647…53249)
