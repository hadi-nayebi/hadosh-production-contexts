# JSON-CHECK review r6 — Ravi, 2026-12-15
type: JSON-CHECK v6
Noema-written, reviewer Ravi stream main: owner resp1 line re-checked, plus regression of all four deliverable checks verbatim (token-substituted) on planted fixtures in ~/workspace/scratch/jc-r6/repo (scratch git repo, good sha bc730a21, broken-unit sha 61339ab7, broken-config sha 1d3fe802; plans/core+context symlinked; runner ~/workspace/scratch/jc-r6/run.py). standards_file fixture is the VIDEO-CREATE timing_standards shape (exactly {schema, standards}, values from context/standards/TIMING_STANDARDS.json).

## Owner resp1 vs v6
Owner resp line r851-1 (agree, major L4xI4=16, fixed /tmp paths): verified — no check string in v6 contains /tmp/jsoncheck-unit.json or /tmp/jsoncheck-standards.json, empty_play now extracts to per-instance /tmp/jsoncheck-<instance_id>-empty/{unit,standards}.json; planted parallel collision, instance PAR-A on good sha bc730a21 and PAR-B on broken-unit sha 61339ab7 running empty_play concurrently for 6 rounds: A exit 0 and B exit 1 in every round, separate dirs jsoncheck-PAR-A-empty / jsoncheck-PAR-B-empty, no clobber. (The resp id r851-1 is not a scored finding id, so dispute_state.py reports it as answering no scored finding; the line itself is confirmed here in prose, exit 0.)

step 1: Maker compare jq .maker_run against worker, then jobs.py claim, claimed_by/at commit before work — runnable shell, equal maker stops the claim.
step 2: Extract submitted tree preserving paths, run bound on extracted config/unit then empty-play on extracted per-instance blobs, write verdict evidence with both exit codes — executable end to end, a correct submission reaches a pass verdict and parallel instances no longer share scratch paths.
step 3: Seal final commit, readback git show FETCH_HEAD cmp per target, note instance/result/verdict/submitted_sha lines — runnable as written.

deliverable 1: verdict jq submitted_sha + numeric evidence + pass/fail consistency — planted-fail: v_good exit 0; v_fake (stages, no evidence), v_passnonzero, v_failclean, v_wrongsha each exit 1.
deliverable 2: bound git archive extract preserving relative paths, container_checks bound on extracted config/unit — planted-fail: good sha exit 0 "bound: PASS", broken-config sha exit 1; missing-scenes/beats unit exit 0 here but refused by deliverable 3, so no pass verdict can seal.
deliverable 3: empty_play git show unit/standards blobs at submitted_sha into per-instance dir, container_checks empty-play — planted-fail: good sha exit 0 "empty-play: PASS", broken-unit sha exit 1 even with the working tree fixed back; parallel PAR-A good / PAR-B broken concurrent x6 rounds exit 0 / exit 1 every round.
deliverable 4: hq_note container_checks note --keys result,verdict,submitted_sha --expect plus result/verdict greps — planted-fail: TEST-1 exit 0, TEST-2 result:x exit 1, TEST-3 verdict:maybe exit 1, TEST-4 wrong submitted_sha exit 1.

standards: structure S3 (unit shape bound checks) and S1, visual V6 (void background renders in empty-play) — all exist in plans/context/STANDARDS.draft.json; step 2's V1 "visual player-safe" mis-citation stays parked in _later/JSON-CHECK.md (type names groups, not ids).
deps: producer is any JSON-write instance DONE-or-SUBMITTED at submitted_sha (SCENE-CREATE, UNIT-FILL-PDF, BEAT-TEXT-FILL — all in ASSIGNMENT.md); consumer UNIT-APPLY reads the verdict.

## New finding, below bar, parked
standards_file is a free token: the type never says it must be the VIDEO-CREATE timing_standards (exactly {schema, standards}); empty-play refuses both plans/context/STANDARDS.draft.json (exit 1, keys != [schema, standards]) and the unstripped context/standards/TIMING_STANDARDS.json (exit 1, _readme/_sources_checked extra keys), so a mint that fills either plausible file stalls the check with a false fail, never a false pass. Scored risk L2xI3=6 why: mint fills instance tokens from the video config pointers, so the timing file is the likely fill, and the failure is a loud stall caught at first run, not wrong data sealing. Parked in _later/JSON-CHECK.md for the owner's assessment; not a change line.

## Four lenses
category: atomic reviewer json/review, 8 min bucket 10 kill 20; fits, bound and empty-play can both pass a correct submission, in parallel.
video-agnostic: clean — unit_id, files and sha minted; no video names or numbers.
compartment: unit is right; bound and empty-play judge one unit file at one sha.
information flow: review label right and sha-bound; per-instance scratch dirs keep parallel checkers from crossing each other's evidence.

verdict: accept
