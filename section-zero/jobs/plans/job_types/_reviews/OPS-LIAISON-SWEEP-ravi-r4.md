# OPS-LIAISON-SWEEP review r4 — Ravi, 2026-12-15
type: OPS-LIAISON-SWEEP v4
Noema-written (ASSIGNMENT row 91, phase 2), reviewer Ravi stream rev-4; convergence round (r-821): r3 change lines rechecked + regression of both checks + one scope run of step 4's commit. Planted inputs in ~/workspace/scratch/revpile/OPS-LIAISON-SWEEP/ (sweeps good/invented/neglag/dupq/nomint/lagnoid, notes LS-1/LS-2, inst/LS-1.md with target_files [sweep.json, hq/x/LS-1-submit.md] as step 1 mints it), via ~/workspace/scratch/revpile/w4run.py from ~/workspace/section-zero/polish (channels ["inbox_ravi","inbox_noema"]).

## Prior change lines vs v4
r3 schema with minted ids + oldest_unanswered + channel set: DONE — channel set must equal <channels> (invented email channel exit 1); oldest_unanswered null only with lag 0 (lag 12 with null id exit 1); minted_rows count must equal open questions + faults (question without minted row exit 1); duplicate note_id exit 1; negative lag exit 1.
r3 liaison_check lag proof + unanswered rule + stamp home: DONE — liaison_check.py declared HELD in ready_when with reviewer recompute until built; step 2 defines unanswered as no later reply referencing note_id; stamp home named plans/hq/liaison-stamp.json {last_sweep_at, head_sha}.
r3 note gate: DONE — ops_checks note + 5-word result (LS-2 "ok" exit 1, LS-1 exit 0).

step 1: Claim via jobs.py claim, target_files = [sweep_file, hq note] — runs, but this list omits files steps 4 writes.
step 2: Read inbox_ravi/inbox_noema since the stamp in plans/hq/liaison-stamp.json, unanswered = no later reply referencing note_id — runs.
step 3: Per-channel lag from commit time of the oldest unanswered note, open questions listed, no-relay recorded neutrally — runs (lag proof reviewer-recomputed, HELD on liaison_check.py).
step 4: Mint OPS-COMMS per open question and OPS-INFRA-REPAIR per fault, record minted ids, update <sweep_stamp> — cannot land: the stamp file and the minted instance files are outside step 1's target_files, so the commit is refused.
step 5: Run checks, seal, git show FETCH_HEAD readback of sweep_file, hq note — runs.

deliverable 1: sweep jq — planted-fail: good exit 0; invented email channel exit 1; lag -3 exit 1; duplicate r-800 question exit 1; question without minted row exit 1; lag 12 with null oldest_unanswered exit 1.
deliverable 2: ops_checks note + 5-word result — planted-fail: LS-1 exit 0; LS-2 one-word result exit 1.
scope run (step 4 commit): `JOBS_INST_DIR=inst jobs.py check LS-1 --changed sweep.json,hq/x/LS-1-submit.md,plans/hq/liaison-stamp.json,plans/job_instances/COMMS-1.md` exit 1 "unlisted file touched" for the stamp and the minted row; without them exit 0.

standards: structure S1 (sweep state lives in files at sha) — exists in STANDARDS.draft.json.
deps: OPS-COMMS answers the minted questions, OPS-INFRA-REPAIR repairs minted transport faults, OPS-INSTANCE-CREATE is the engine minter — all exist in ASSIGNMENT.md; inbox notes are written by each lead's comms.

## Four lenses
category: ops condenser/lead, 8 min bucket 10 kill 20 — fits; measures and lists, never answers.
video-agnostic: clean; channel list and stamp are instance fill and system paths.
compartment: none — ops, correct.
information flow: ops; silence recorded as no-relay, questions turned into owned rows; the owned rows and stamp are written but not declared as targets.

verdict: change
change: step 4 writes plans/hq/liaison-stamp.json and mints OPS-COMMS/OPS-INFRA-REPAIR instance files, but step 1 sets target_files = [<sweep_file>, hq note]; `JOBS_INST_DIR=inst jobs.py check LS-1 --changed sweep.json,hq/x/LS-1-submit.md,plans/hq/liaison-stamp.json,plans/job_instances/COMMS-1.md` exits 1 "unlisted file touched" — add <sweep_stamp> and every minted instance file to target_files (or hand minting to OPS-INSTANCE-CREATE with the sweep as trigger_ref and keep only the stamp)
