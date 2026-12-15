# BL-MODEL v1 — Ravi deep review r1 (2026-12-15, prep sprint)

Whole file read; deliverable checks run for real with planted inputs (below).

step 1: claim-first-commit-wins is right, but the panel/object spec it models (ASSET-PLAN row, panel cite, state list) is not pinned in instance_fill/source
step 2: "model; rig if articulates; state list vs panel" is three jobs in 8 minutes (geometry, rigging, state verification) with no scale/origin convention, no poly/quality bar, and "matches panel" is a perception claim with no render to judge — that judgement belongs to BL-STILL
step 3: seal plus remote readback is right, but readback never opens the .blend to list objects/states against the claim

deliverable 1: jobs.py check only proves changed files equal target_files and JSON pointers stay inside target_paths; the .blend is never opened. planted-fail: ran it on {"object":"cube","states":[],"panel_match":false} — CHECK PASS exit 0; a default cube with no states and admitted panel mismatch passes, non-JSON target skipped entirely
deliverable 2: hq_note check is bare test -f, proves existence only. planted-fail: empty submit note passes exit 0 (ran it); use test -s plus instance_id grep

standards: V2 (real 3D geometry only, no 2D fans/flat planes/pretend 3D — the model check must refuse flat-plane stand-ins) V1 (local space is an object with 13 arrows where the panel calls for it — state list must include it, not worker memory) V12 (render must resemble approved still — model states are what BL-STILL/BL-ANIMATE address by name, so names are contract)
deps: ASSET-PLAN produces the row — named, good; consumers BL-ANIMATE (ready_when BL-MODEL, "every state present/addressable by name") and BL-MATERIAL/BL-LIGHT-CAMERA need object/state names and scale pinned here

Lenses:
- category: model+rig+state-check in one 10-min bucket breaks atomicity; rigging is its own element/decision with its own check (split or state why one worker one pass is safe).
- video-agnostic: clean; scale/origin/state-naming conventions belong in visual standards.
- compartment: unit is right for a reusable object; states addressable by name is the unit-level contract JSON/animate consume.
- information flow: PDF->assets is right via panel cite; "matches panel" perception flows to BL-STILL checkpoint, not asserted here.

verdict: change
change: deliverable 1 check opens the .blend headless: named object exists, geometry is real 3D (vertex/face counts above a stated floor, no single-plane stand-in per V2), every panel state present and addressable by name, scale/origin per convention; planted cube/no-states input must exit nonzero
change: split rigging out or justify; step 2 drops "matches panel" claim (BL-STILL judges), keeps state list vs panel as a name checklist; instance pins plan row+panel cite
change: deliverable 2 test -s plus instance_id grep
