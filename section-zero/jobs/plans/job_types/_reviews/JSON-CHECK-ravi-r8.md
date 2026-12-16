# JSON-CHECK review r8 — Ravi, 2026-12-15
type: JSON-CHECK v7
Noema-written, reviewer Ravi stream tldr1922e. Convergence round on r7 (resp7, n-1927): re-check both fixes plus regression of every deliverable, checks run verbatim with tokens substituted in ~/workspace/scratch/tldr1922e-json/ against a scratch git tree carrying plans/core/jobs/container_checks.py, plans/core/compartments/compartments_core.py and plans/context/compartment_player.js at each submitted_sha.

r7-1: major L3xI4=12 why: a verdict sealing against a player/checker the submitted commit does not carry breaks the sha-bound review edge every consumer relies on evidence: Ravi override in r-863, Noema fixed in v7 (n-1927), plants below re-run this round
r7-2: major L3xI3=9 why: a free standards_file token false-fails plausible mint fills and stalls every check instance until refilled evidence: Ravi override in r-863, Noema fixed in v7 (n-1927), plants below re-run this round
r7-1: verified empty_play and bound git-archive-extract container_checks at submitted_sha (grep of the deliverables line shows `git archive <submitted_sha> | tar -x … && python3 /tmp/jsoncheck-<instance_id>/plans/core/jobs/container_checks.py`, and the extracted checker resolves the player relative to itself, plans/context/compartment_player.js inside the extracted tree); plant: good sha with working-tree player, checker and unit all broken still exit 0 "empty-play: PASS" and exit 0 "bound: PASS", broken-unit sha exit 1 even with the working tree restored good
r7-2: verified standards_file bound in inputs to the stripped VIDEO-CREATE timing_standards {schema, standards} at submitted_sha with mint STOP on the draft/unstripped file, and the empty_play jq shape gate runs before empty-play; plant: gate on draft-shaped standards exit 1, gate on {schema, standards} exit 0, full empty_play check with draft-shaped standards_file exit 1, with stripped file exit 0 "empty-play: PASS"

step 1: Maker compare jq .maker_run against worker, then jobs.py claim, claimed_by/at commit before work — runnable shell, equal maker stops the claim.
step 2: Extract submitted tree preserving paths, run the extracted tree's container_checks for bound on extracted config/unit, then empty-play on extracted unit/standards after the {schema, standards} shape gate, write verdict evidence with both exit codes — executable end to end, checker/player and inputs all at submitted_sha, per-instance scratch dirs.
step 3: Seal final commit, readback git show FETCH_HEAD cmp per target, note instance/result/verdict/submitted_sha lines — runnable as written.

deliverable 1: verdict jq submitted_sha + numeric evidence + pass/fail consistency — planted-fail: v_good exit 0; v_fake (stages, no evidence), v_passnonzero, v_failclean, v_wrongsha each exit 1.
deliverable 2: bound git archive extract, extracted container_checks bound on extracted config/unit — planted-fail: good sha exit 0 "bound: PASS" even with working tree broken, broken-config sha exit 1; missing-scenes/beats unit exit 0 here but refused by deliverable 3, so no pass verdict can seal.
deliverable 3: empty_play git archive extract, jq {schema, standards} shape gate, extracted container_checks empty-play on extracted unit/standards with extracted player — planted-fail: good sha + stripped standards exit 0 "empty-play: PASS" with working-tree player/checker/unit broken, broken-unit sha exit 1, draft-shaped standards exit 1 at the gate.
deliverable 4: hq_note container_checks note --keys result,verdict,submitted_sha --expect plus result/verdict greps — planted-fail: TEST-1 exit 0, TEST-2 result:x exit 1, TEST-3 verdict:maybe exit 1, TEST-4 wrong submitted_sha exit 1.

standards: structure S3 (unit shape bound checks) and S1, visual V6 (void background renders in empty-play) — all exist in plans/context/STANDARDS.draft.json; step 2's V1 "visual player-safe" mis-citation stays parked in _later/JSON-CHECK.md (type names groups, not ids).
deps: producer is any JSON-write instance DONE-or-SUBMITTED at submitted_sha (SCENE-CREATE, UNIT-FILL-PDF, BEAT-TEXT-FILL — all in ASSIGNMENT.md); consumer UNIT-APPLY reads the verdict.

## Four lenses
category: atomic reviewer json/review, 8 min bucket 10 kill 20; fits, bound and empty-play can both pass a correct submission, in parallel.
video-agnostic: clean — unit_id, files and sha minted; no video names or numbers.
compartment: unit is right; bound and empty-play judge one unit file at one sha, with checker and player from that same sha.
information flow: review label right and sha-bound end to end (unit, config, standards, checker, player); standards_file shape-gated before the run; per-instance scratch dirs keep parallel checkers from crossing each other's evidence.

verdict: accept
