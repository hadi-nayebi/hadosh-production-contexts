# JSON-CHECK review r4 — Ravi, 2026-12-15
type: JSON-CHECK v4
Noema-written, reviewer Ravi stream rev-2, convergence round (r-821): r3 change lines + regression of all four checks. Planted inputs in ~/workspace/scratch/revpile/JSON-CHECK/ with a scratch git repo (units/u1.json empty compartments/3 unit + units/config.json base "..", committed at 0abf0eaa; a broken unit committed at a later sha), plans/core and plans/context symlinked so the player and core resolve; checks run verbatim from the repo root via run.py.

## Prior change lines vs v4
r3 bound/empty-play at submitted_sha blobs: PARTLY — both checks now `git show <submitted_sha>:<file>` into scratch; empty_play is right (good sha exit 0; broken unit sha exit 1 even after the working tree was fixed back, exit 1 — a later file cannot seal). But bound cannot pass a correct submission: `container_checks.py bound --config /tmp/jsoncheck-config.json --target /tmp/jsoncheck-unit.json --unit-id u1` resolves the config entry relative to the config's own directory, so it refuses "config entry u1 -> 'units/u1.json' does not resolve to /tmp/jsoncheck-unit.json" exit 1 on the good sha, while the same unit/config in the working tree is `bound: PASS` exit 0. Remainder is a proven contract defect (check exits nonzero on correct input; step 2 cannot produce a pass).
r3 verdict evidence: DONE — verdict requires numeric bound_exit/empty_play_exit/findings and 64-hex output_sha256, pass only with all zero, fail only with a non-zero: v_fake.json (stages only, no evidence) exit 1, v_passnonzero.json exit 1, v_failclean.json exit 1, v_wrongsha.json exit 1, v_good.json exit 0.
r3 executable step 2 + note keys: DONE — step 1 maker compare via jq .maker_run, step 2 extract → bound → empty-play → verdict write in order; note has --keys result,verdict,submitted_sha --expect submitted_sha plus 3-word result and pass|fail greps: TEST-2 `result: x` exit 1, TEST-3 `verdict: maybe` exit 1, TEST-4 wrong sha exit 1, TEST-1 exit 0.

step 1: Maker compare jq .maker_run != worker, then jobs.py claim, claimed_by/at commit before work — runnable shell, stop on equal.
step 2: Extract unit/config/standards blobs at submitted_sha, run bound then empty-play, write verdict evidence — empty-play runs; bound on extracted blobs refuses every correct unit (planted above), so a pass verdict can never be honestly written.
step 3: Seal final commit, readback git show FETCH_HEAD cmp per target, note instance/result/verdict/submitted_sha lines — runnable.

deliverable 1: verdict jq sha + evidence numbers + pass/fail consistency — planted-fail: v_good exit 0; v_fake, v_passnonzero, v_failclean, v_wrongsha each exit 1.
deliverable 2: bound git show blobs to /tmp + container_checks bound --unit-id — planted-fail: correct unit at good sha exit 1 (config entry does not resolve to /tmp copy) — regression fails on correct input; direct working-tree bound exit 0.
deliverable 3: empty_play git show blobs + container_checks empty-play --standards — planted-fail: good sha exit 0 "EMPTY-PLAY yes", broken-unit sha exit 1, broken sha with fixed working tree exit 1.
deliverable 4: hq_note container_checks note --keys result,verdict,submitted_sha --expect + greps — planted-fail: TEST-1 exit 0, TEST-2/TEST-3/TEST-4 exit 1.

standards: structure S3 (unit shape bound checks) and S1, visual V6 (void background renders in empty-play) — all exist in plans/context/STANDARDS.draft.json; step 2 cites V1 as "visual player-safe", but V1 is the 13-arrows rule (mis-citation parked, the type names groups not ids).
deps: producer is any JSON-write instance DONE-or-SUBMITTED at submitted_sha (SCENE-CREATE row 18, UNIT-FILL-PDF, BEAT-TEXT-FILL, UNIT-TRANSITION — all in ASSIGNMENT.md); consumer UNIT-APPLY reads the verdict.

## Four lenses
category: atomic reviewer json/review, 8 min bucket 10 kill 20; fits once bound can pass.
video-agnostic: clean — unit_id, files and sha minted; no video names or numbers.
compartment: unit is right; bound and empty-play judge one unit file at one sha.
information flow: review label right and sha-bound; the bound stage breaks the flow because the extracted copy is no longer where the config says the unit lives.

verdict: change
change: make bound pass on a correct submission at submitted_sha — e.g. extract into a scratch tree that preserves relative paths (`git worktree add`/`git archive <submitted_sha> | tar -x -C <scratch>` then `container_checks.py bound --config <scratch>/<config_file> --target <scratch>/<unit_file>`), or give bound a --sha mode; planted-fail: `git show <sha>:units/config.json > /tmp/jsoncheck-config.json ... container_checks.py bound --config /tmp/jsoncheck-config.json --target /tmp/jsoncheck-unit.json --unit-id u1` exits 1 on a correct unit (good sha 0abf0eaa in ~/workspace/scratch/revpile/JSON-CHECK/repo) where it must exit 0, while a broken unit sha must still exit 1
