# OPS-LIAISON-SWEEP review r6 — Ravi, 2026-12-15
type: OPS-LIAISON-SWEEP v6
Noema-written, reviewer Ravi stream tldr1554c; convergence round (r-821/r-828): r5 change line rechecked + regression of both deliverable checks verbatim (channels ["inbox_ravi","inbox_noema"], instance LS-1) + broken-edge scope run. Planted inputs and runner in ~/workspace/scratch/tldr1554c/ (run.py, results.txt, ops/ good/invented-email/lag-neg3/dup-question/question-no-mint/lag12-null-oldest, notes LS-1/LS-2, inst/LS-1.md minted exactly as step 1 now declares).

## Prior change line vs v6
r5 target_files scope: FIXED — step 1 now sets target_files = [<sweep_file>, <sweep_stamp>, plans/job_instances/<instance_id>.md, hq note], step 4 records mint requests {type,note_id,trigger_ref:<instance_id>} in minted_rows[] and hands minting to OPS-INSTANCE-CREATE (its instance files land in its own target_files), and the sweep never writes instance files itself. Proven below: declared-files-only commit scope exits 0, and a minted COMMS-1 file in the sweep commit exits 1 as it now should.

step 1: Claim via jobs.py claim with target_files listing sweep_file, sweep_stamp, own instance file and hq note — exactly the files steps 4-5 write, minted files excluded.
step 2: Read channel files since last sweep stamp, unanswered meaning no later reply referencing note_id — runs.
step 3: Per channel lag_minutes from oldest unanswered commit time, open questions listed, no-relay neutral — runs (lag proof HELD on liaison_check.py, reviewer-recomputed).
step 4: Record one mint request per open question (OPS-COMMS) and per fault (OPS-INFRA-REPAIR) deduped by note_id with trigger_ref, hand minting to OPS-INSTANCE-CREATE, update <sweep_stamp> inside target_files — now lands inside declared scope.
step 5: Run checks, seal, git show FETCH_HEAD readback of sweep_file, hq note — runs.

deliverable 1: sweep jq verbatim — planted-fail: good exit 0; invented email channel exit 1; lag -3 exit 1; duplicate r-800 question exit 1; question without minted row exit 1; lag 12 with null oldest_unanswered exit 1.
deliverable 2: ops_checks note plus 5-word result verbatim — planted-fail: LS-1 five-word result exit 0; LS-2 one-word "ok" result exit 1.
broken-edge scope run: `JOBS_INST_DIR=~/workspace/scratch/tldr1554c/ops/inst python3 plans/core/jobs/jobs.py check LS-1 --changed sweep.json,plans/hq/liaison-stamp.json,plans/job_instances/LS-1.md,hq/x/LS-1-submit.md` exit 0 CHECK PASS; adding plans/job_instances/COMMS-1.md exit 1 "unlisted file touched" — correct, that file belongs to OPS-INSTANCE-CREATE's commit, not the sweep's.

standards: structure S1 (sweep state lives in files at sha) — exists in STANDARDS.draft.json.
deps: OPS-COMMS answers minted questions, OPS-INFRA-REPAIR repairs minted transport faults, OPS-INSTANCE-CREATE is the engine minter receiving trigger_ref — all exist in ASSIGNMENT.md.

## Four lenses
category: ops condenser, 9 min bucket 10 kill 20 — fits; measures and lists, never answers, repairs or mints itself.
video-agnostic: clean; channel list and stamp path are instance fill and system paths, no video values.
compartment: none — ops, correct.
information flow: ops; silence recorded as no-relay, questions become mint requests with trigger_ref owned by OPS-INSTANCE-CREATE, stamp and sweep land inside declared target_files.

verdict: accept
