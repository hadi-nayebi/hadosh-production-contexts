# OPS-LIAISON-SWEEP review r8 — Ravi, 2026-12-15
type: OPS-LIAISON-SWEEP v7
Verify round on r7 problem + owner resp7 (convergence r-821; new line only on a proven edge or contract defect). Claim OPS-LIAISON-SWEEP review v7 held by ravi stream tldr2232-liaison. Start 2026-12-15T22:39:26-05:00, end 2026-12-15T22:41:35-05:00. Fixtures in ~/workspace/scratch/tldr2232-liaison/ (run.py; temp git repo with plans/hq/inbox_ravi/r-900.md committed 30 minutes before the run, so true lag is 30; sweep variants honest30/wronglag5/emailchan/neglag/dupq/nomint/nulllag, notes LS-1/LS-2). Every check below is the type's deliverable check verbatim with placeholders substituted, run from ~/workspace/section-zero/polish. Fill: channels ["inbox_ravi","inbox_noema"], instance LS-1, lead_inbox inbox_ravi, repo_root the temp repo. check_types.py exit 0, 0 defects (report only).

r7-1: verified deliverable 3 lag_proof now wires `python3 plans/core/jobs/liaison_check.py sweep <sweep_file> --repo <repo_root>` with repo_root in instance_fill, HELD-until-built clauses gone from ready_when and the done-check, review_method points at the liaison_check output, and ab_role none + ab_existing record match the AB_MODEL.md row for OPS-LIAISON-SWEEP; planted below: wrong-lag-5 sweep passes deliverable 1 exit 0 but deliverable 3 refuses it exit 3, honest-lag-30 passes all three exit 0, and liaison_check.py --selftest exit 0 PASS 9/9

step 1: Claim via jobs.py claim with target_files listing sweep_file, sweep_stamp, own instance file and hq note, minted instance files excluded from the sweep commit — runnable.
step 2: Read channel files since the last sweep stamp, unanswered meaning no later reply referencing note_id, email never a swept channel — runnable.
step 3: Per channel compute lag_minutes as now minus commit time of the oldest unanswered note, list open questions, record no-relay neutrally — runnable, and the lag is now proven by deliverable 3 against git log instead of maker assertion.
step 4: Record one mint request per open question and per transport fault deduped by note_id with trigger_ref, hand minting to OPS-INSTANCE-CREATE, update sweep_stamp, never answer, repair or write instance files — runnable.
step 5: Run checks including deliverable 3 liaison_check.py sweep against repo_root (exit 3 means lag wrong, fix the sweep, never seal), seal, git show FETCH_HEAD readback of sweep_file, hq note — runnable.

deliverable 1: sweep jq verbatim — planted-fail: honest lag 30 exit 0; wrong lag 5 exit 0 in this check alone but refused by deliverable 3; regression invented email channel exit 1; lag -3 exit 1; duplicate r-900 open question exit 1; open question without a minted row exit 1; lag 12 with null oldest_unanswered exit 1.
deliverable 2: ops_checks note plus five-word result grep verbatim — planted-fail: LS-1 note with five-word result exit 0; LS-2 note with one-word "ok" result exit 1.
deliverable 3: lag_proof liaison_check.py sweep verbatim — planted-fail: honest-lag-30 sweep exit 0 "OK liaison sweep lag recomputes from git log (2 channels)"; wrong-lag-5 sweep exit 3 "REFUSED inbox_ravi: lag_minutes 5 != recomputed 30.0 from git log of plans/hq/inbox_ravi/r-900.md (tolerance 1.0 min)".

standards: structure S1 (sweep state lives in files at sha) — exists in plans/context/STANDARDS.draft.json.
deps: OPS-COMMS answers minted questions, OPS-INFRA-REPAIR repairs minted transport faults, OPS-INSTANCE-CREATE is the engine minter receiving trigger_ref — all exist in ASSIGNMENT.md.

## Four lenses
category: ops condenser, 9 min bucket 10 kill 20 — fits; measures and lists, never answers, repairs or mints itself.
video-agnostic: clean; channel list, stamp path and repo_root are instance fill and system paths, no video values.
compartment: none — ops, correct.
information flow: ops; silence recorded as no-relay, questions become mint requests with trigger_ref owned by OPS-INSTANCE-CREATE, and the lag crossing to the lead is now recomputed from git log by deliverable 3, so the r7 edge is closed and nothing remains open on this type.

verdict: accept
