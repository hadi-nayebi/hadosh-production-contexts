# OPS-INSTANCE-CREATE review r4 — Ravi, 2026-12-15
type: OPS-INSTANCE-CREATE v4
Noema-written (ASSIGNMENT row 85), reviewer Ravi stream rev-4; convergence round (r-821): r3 change lines rechecked + regression of both checks. Planted minted records in ~/workspace/scratch/revpile/OPS-INSTANCE-CREATE/ (good/negscan/fracscan/countmis/badkey/notintarget/dupkey/blocknoheld/wrongtrig/badinv, notes IC-1/IC-2), via ~/workspace/scratch/revpile/w4run.py from ~/workspace/section-zero/polish (trigger_ref T1).

## Prior change lines vs v4
r3 invalidation: PARTLY — step 3 now runs jobs.py invalidate (mode verified: `jobs.py invalidate <id> --reason`, and its code marks the instance and every transitive dependent INVALIDATED, then reruns readiness), and records invalidated[] {instance_id, old_sha, new_sha, state_after INVALIDATED}; the deliverable checks each entry's shape (badinv state_after PENDING exit 1) but not that the list is complete. Since transitive marking is done by the tool itself and the INVALIDATED instance files are in the commit, completeness of the record is a hardening idea (parked), not a proven contract defect.
r3 minted check strictness: DONE — negative scanned exit 1, fractional scanned 2.5 exit 1, dedupe_key "banana" exit 1, instance_file absent from target_files exit 1, minted count 2 vs newly_ready 3 exit 1, duplicate dedupe_key exit 1, blocked without held_on exit 1, wrong trigger_ref exit 1.
r3 note gate + readiness rule: DONE — note check adds 5-word result and `minted: N` line (IC-2 without it exit 1, IC-1 exit 0); step 2 states what jobs.py readiness prints and how scanned/newly_ready derive from it.

step 1: Claim via jobs.py claim, first commit wins, target_files list minted_record + every minted instance_file + note — runs.
step 2: Scan PENDING/HELD plus trigger-satisfied types with jobs.py readiness, mint each newly ready type+scope+sha once via jobs.py mint --fill (both subcommands exist), held_on exact for blocked — runs.
step 3: jobs.py invalidate per changed source sha (transitive by code), invalidated[] recorded, remakes minted via step 2 — runs.
step 4: Seal with readback of minted_record and each minted instance file at remote head, hq note — runs.

deliverable 1: minted record jq — planted-fail: good exit 0; scanned -1 exit 1; scanned 2.5 exit 1; count mismatch exit 1; bad dedupe_key exit 1; instance_file not in target_files exit 1; duplicate key exit 1; blocked with empty held_on exit 1; trigger T2 vs T1 exit 1; invalidated state_after PENDING exit 1.
deliverable 2: ops_checks note + words + minted line — planted-fail: IC-1 with minted: 2 exit 0; IC-2 missing minted line exit 1.

standards: structure S1 (every minted decision in files), S3 (scope compartments match the hierarchy) — exist in STANDARDS.draft.json.
deps: triggers from OPS-PLAN-DAY / OPS-PLAN-HOUR sealed plans or any producer DONE at sha; consumers every catalog type; OPS-DISPATCH reads the minted set — all named types exist in ASSIGNMENT.md.

## Four lenses
category: ops builder, 8 min bucket 10 kill 20 — fits.
video-agnostic: clean; dedupe keys and scopes come from instances, no film values.
compartment: none — ops, but minted instances carry the minted type's compartment, correctly stated.
information flow: ops; mint-once by dedupe key, readiness and invalidation through the engine's own modes, so the board grows only on finished inputs.

verdict: accept
