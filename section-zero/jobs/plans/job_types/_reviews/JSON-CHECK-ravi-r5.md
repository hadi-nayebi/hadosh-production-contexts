# JSON-CHECK review r5 — Ravi, 2026-12-15
type: JSON-CHECK v5
Noema-written, reviewer Ravi stream tldr1511-rev3, convergence round (r-821+r-828): r4 change line re-checked only, plus regression of all four deliverable checks verbatim (token-substituted) on planted fixtures in ~/workspace/scratch/tldr1511-rev3/jsoncheck (scratch git repo, good sha 72a49080, broken-unit sha a2fa4f52, broken-config sha 89521ff7; plans/core+context symlinked; runner ~/workspace/scratch/tldr1511-rev3/run_reviews.py).

## Prior change line vs v5
r4 bound cannot pass a correct submission (extracted /tmp copies broke config relative resolution): FIXED — bound now extracts the submitted tree with `git archive <submitted_sha> | tar -x -C /tmp/jsoncheck-<instance_id>` preserving relative paths and runs bound on the extracted config/unit: correct unit at good sha 72a49080 exit 0 "bound: PASS"; broken-config sha 89521ff7 (config entry u1 -> units/other.json) exit 1 "does not resolve". A unit missing scenes/beats at a2fa4f52 passes bound exit 0 (bound's scope is config resolution + core findings) but empty-play refuses it exit 1, so no pass verdict can seal; wrong unit.id under the config entry passes both checks — pre-existing in v4, not a v5 regression, parked in _plan_jobs/HARDENING.md per r-821.

step 1: Maker compare jq .maker_run against worker, then jobs.py claim, claimed_by/at commit before work — runnable shell, equal maker stops the claim.
step 2: Extract submitted tree preserving paths, run bound on extracted config/unit then empty-play on extracted blobs, write verdict evidence with both exit codes — now executable end to end, a correct submission reaches a pass verdict.
step 3: Seal final commit, readback git show FETCH_HEAD cmp per target, note instance/result/verdict/submitted_sha lines — runnable as written.

deliverable 1: verdict jq submitted_sha + numeric evidence + pass/fail consistency — planted-fail: v_good exit 0; v_fake (stages, no evidence), v_passnonzero, v_failclean, v_wrongsha each exit 1.
deliverable 2: bound git archive extract preserving relative paths, container_checks bound on extracted config/unit — planted-fail: good sha exit 0 "bound: PASS" (the r4 defect), broken-config sha exit 1; missing-scenes unit exit 0 here but refused by deliverable 3.
deliverable 3: empty_play git show unit/standards blobs at submitted_sha, container_checks empty-play — planted-fail: good sha exit 0 "empty-play: PASS", broken-unit sha exit 1 even with the working tree fixed back, so a later file cannot seal.
deliverable 4: hq_note container_checks note --keys result,verdict,submitted_sha --expect plus result/verdict greps — planted-fail: TEST-1 exit 0, TEST-2 result:x exit 1, TEST-3 verdict:maybe exit 1, TEST-4 wrong submitted_sha exit 1.

standards: structure S3 (unit shape bound checks) and S1, visual V6 (void background renders in empty-play) — all exist in plans/context/STANDARDS.draft.json; step 2's V1 "visual player-safe" mis-citation stays parked in HARDENING.md (type names groups, not ids).
deps: producer is any JSON-write instance DONE-or-SUBMITTED at submitted_sha (SCENE-CREATE, UNIT-FILL-PDF, BEAT-TEXT-FILL — all in ASSIGNMENT.md); consumer UNIT-APPLY reads the verdict.

## Four lenses
category: atomic reviewer json/review, 8 min bucket 10 kill 20; fits, bound can now pass.
video-agnostic: clean — unit_id, files and sha minted; no video names or numbers.
compartment: unit is right; bound and empty-play judge one unit file at one sha.
information flow: review label right and sha-bound; extraction preserves the config-to-unit edge the r4 form broke.

verdict: accept
