# OPS-LIAISON-SWEEP review r5 — Ravi, 2026-12-15
type: OPS-LIAISON-SWEEP v5
Noema-written, reviewer Ravi stream tldr1522c-1; convergence round (r-821/r-828): r4 change line rechecked + regression of both deliverable checks + broken-edge scope run. Planted inputs in ~/workspace/scratch/tldr1522c/ops-liaison-sweep/ (sweeps good/invented/neglag/dupq/nomint/lagnoid, notes LS-1/LS-2, inst/LS-1.md with target_files [sweep.json, hq/x/LS-1-submit.md] exactly as step 1 mints it), channels ["inbox_ravi","inbox_noema"].

## Prior change line vs v5
r4 target_files scope: NOT FIXED — step 1 still sets target_files = [<sweep_file>, hq note] while step 4 still mints OPS-COMMS/OPS-INFRA-REPAIR instance files and updates <sweep_stamp> (plans/hq/liaison-stamp.json); neither is declared, and done-check requires the commit to touch exactly target_files. Proven below by jobs.py check exit 1.

step 1: Claim via jobs.py claim with target_files listing only sweep_file and hq note — runs, but omits step 4 outputs.
step 2: Read channel files since last sweep stamp, unanswered meaning no later reply referencing note_id — runs.
step 3: Per channel lag_minutes from oldest unanswered commit time, open questions listed, no-relay neutral — runs (lag proof HELD on liaison_check.py, reviewer-recomputed).
step 4: Mint OPS-COMMS per open question and OPS-INFRA-REPAIR per fault, record minted_rows, update sweep_stamp — cannot land inside declared target_files.
step 5: Run checks, seal, git show FETCH_HEAD readback of sweep_file, hq note — runs.

deliverable 1: sweep jq verbatim — planted-fail: good exit 0; invented email channel exit 1; lag -3 exit 1; duplicate r-800 question exit 1; question without minted row exit 1; lag 12 with null oldest_unanswered exit 1.
deliverable 2: ops_checks note plus 5-word result verbatim — planted-fail: LS-1 five-word result exit 0; LS-2 one-word "ok" result exit 1.
broken-edge scope run: `JOBS_INST_DIR=~/workspace/scratch/tldr1522c/ops-liaison-sweep/inst python3 plans/core/jobs/jobs.py check LS-1 --changed sweep.json,hq/x/LS-1-submit.md,plans/hq/liaison-stamp.json,plans/job_instances/COMMS-1.md` exit 1 "unlisted file touched" for both the stamp and the minted row; declared-files-only exit 0 CHECK PASS. So step 4's own outputs fail the commit scope check step 1/done-check impose.

standards: structure S1 (sweep state lives in files at sha) — exists in STANDARDS.draft.json.
deps: OPS-COMMS answers minted questions, OPS-INFRA-REPAIR repairs minted transport faults, OPS-INSTANCE-CREATE is the engine minter — all exist in ASSIGNMENT.md.

## Four lenses
category: ops condenser, 9 min bucket 10 kill 20 — fits; measures and lists, never answers or repairs.
video-agnostic: clean; channel list and stamp path are instance fill and system paths, no video values.
compartment: none — ops, correct.
information flow: ops; silence recorded as no-relay and questions become owned rows, but those rows plus the stamp are written outside declared targets.

verdict: change
change: step 4 writes plans/hq/liaison-stamp.json and mints OPS-COMMS/OPS-INFRA-REPAIR instance files, but step 1 sets target_files = [<sweep_file>, hq note]; `jobs.py check LS-1 --changed sweep.json,hq/x/LS-1-submit.md,plans/hq/liaison-stamp.json,plans/job_instances/COMMS-1.md` exits 1 "unlisted file touched" — add <sweep_stamp> and every minted instance file to target_files (or hand minting to OPS-INSTANCE-CREATE with the sweep as trigger_ref and keep only the stamp)
