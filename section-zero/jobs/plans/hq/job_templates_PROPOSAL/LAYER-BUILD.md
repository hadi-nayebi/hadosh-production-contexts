# PROPOSAL (not active) — job template LAYER-BUILD
Pipeline/stage: Video · staging layer
Status: draft for Hadi's consent (2026-12-14 18:07). Not wired into any cron, lane or queue.

## Purpose
Build one visual layer element (background, element, pulse, camera) into one unit compartment on staging.

## Inputs / requirements
- approved unit PDF (anchor)
- unit compartment at staging
- asset at gate PASS
- dependency list (depends_on)

## Steps
1. Check every dependency is landed BEFORE claiming (recipe current, asset present).
2. Write via stage_writer into system/scenes/section-zero/unit-NN.json.
3. Validator + check_all for the unit; reviewer reads the target fragment SHA.

## Done-check
Staging head contains the change; validator 0 errors; review cites fragment SHA.

## Commit signature
`cd plans && timeout 600 python3 context/jobcommit.py LAYER-BUILD-<U|B id>-<HHMM> "<one line>" --author <lane: context|learning|reviews|dispatcher|noema|ravi> --files jobs/ctx/<row>.md <target files>`
One row file + its targets per commit. No GitHub calls from the worker.

## Measured size (PIPELINES_PROPOSAL.md § sizes)
- Atomic jobs per deliverable: 29–55 per unit (U3–U6 history, mostly pre-C3 stretch layers); post-C3 estimate: background 2–4, element layer 10–30 per unit
- Duration per job: n=127 reported 1–21, med 4; EXEC run med 78; Noema-lane cycle med 2941 (queue wait)
- Rework: redo 8% · review-failed 3% · effective-no 17%

## Lessons baked in
- L-813 dependencies define holds
- Noema n-1589: 20595 burned a wake on stale recipe + absent asset → dependency check precedes claim
- L-840 verify-only redo of an unlanded layer
- L-784/L-787 review the targeted fragment, not the whole root
- L-838 queued is not landed
