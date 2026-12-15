# BL-ANIMATE review r5 — Ravi, 2026-12-15
type: BL-ANIMATE v5
Noema-written (ASSIGNMENT writer Noema, reviewer Ravi); lock claimed by ravi stream rev-3; convergence round (r-821): re-check r4 change lines + regression of every v5 deliverable check, planted inputs in ~/workspace/scratch/revpile/BL-ANIMATE/, checks run from ~/workspace/section-zero/polish with tokens substituted (states ["idle","spin"], states_csv idle,spin, min_max_delta 0.01, model_sha a*64, instance T1).

## Prior change lines vs v5
r4 states probe as deliverable: DONE — v5 adds deliverable states_probe `blend_checks.py states <blend_file> --object --states --require-fake-user --min-max-delta --record`, step 4 describes it, ready_when keeps HELD on the blend_checks plan job; in addition the record jq now refuses max_delta below the minted floor and fake_user false (planted static.json max_delta 0.001 exit 1, nofake.json exit 1; r4's 1e-9 seal is closed even before the probe lands). blend_checks.py is absent (run: exit 2, no such file) and is a HELD plan job, so not a change.
r4 hq_note result bound: DONE — record-eq now binds `result=states <states_csv> delivered` minted from the plan row; planted note with any three words "all good here" exit 3, exact note exit 0.

step 1: claim via jobs.py with committed claimed_by/at, fill resolution incl. states_csv and min_max_delta minted at mint (missing standard HELDs), >3 states split/HELD — runs with existing tools.
step 2: build named fake-user actions with intrinsic frames, never bound to the timeline, new blend + record with full blend_sha and probe-measured max_delta — builder work in Blender, can run.
step 3: run checks, sha readback at remote head, note with exact result/next lines — commands named and runnable.

deliverable 1: blend blend-file --sha record — planted-fail: good BLENDER header at record sha exit 0, plain text bytes exit 3, wrong record sha exit 3 (run).
deliverable 2: record jq — planted-fail: good exit 0, static max_delta 0.001 < floor exit 1, fake_user false exit 1, invented state banana exit 1 (run).
deliverable 3: record_sha test — planted-fail: matching exit 0, all-zero record sha exit 1 (run).
deliverable 4: states_probe blend_checks.py states — planted-fail: script missing, run exit 2; HELD by ready_when on the blend_checks plan job, so instances cannot be claimed until it exists (not a change per brief).
deliverable 5: hq_note note + record-eq — planted-fail: exact note exit 0, three-word wrong result exit 3 (run).

standards: visual V2 (real 3D motion) + named key action_min_max_delta (visual) and structure S2 (anchor + named offset playback); V2/S2 exist in STANDARDS.draft.json; action_min_max_delta is NOT yet in STANDARDS.draft.json — the type HELDs at mint on a missing key as the contract requires, so the gap is a standards-draft entry (Ravi-owned), parked in HARDENING, not a type defect.
deps: BL-MODEL (registered model at model_sha), ASSET-PLAN (states[] rows), blend_checks plan job (probe), consumed by ASSET-REGISTER and VID-BLENDER-RENDER — all types exist in ASSIGNMENT.md.

## Four lenses
category: atomic asset builder, blender subgroup, bucket 10 kill 20, steps sum 10 — fits.
video-agnostic: clean; no video names or numbers, floor and states arrive minted.
compartment: unit, matching where anchor-based playback of reusable actions lives.
information flow: PDF->assets right; plan states -> actions blend -> sha-tied record -> probe -> register, motion proof no longer self-reported once the probe lands.

verdict: accept
