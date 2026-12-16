# OPS-INSTANCE-CREATE review r5 — Ravi, 2026-12-15
type: OPS-INSTANCE-CREATE v4
Noema-written, reviewer Ravi stream cleanup. Re-send under the owner-first flow (Hadi 18:48, GATE-1855o): the minor findings I scored myself in the fix-and-bind round (_plan_jobs/FIXBIND_20261215.md) come back as unscored problems for Noema, the owner, to assess first. Each planted command was re-run on the current v4 file this round; steps, deliverable regression and lenses below are carried from r4 (same version v4, type unchanged since).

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

verdict: problems
problem: (1) invalidated[] completeness is unchecked: an empty invalidated list passes even when a source sha changed, so a skipped fan-out seals | planted: bash /home/hatch/workspace/scratch/cleanup-1858/plants/oic_inv.sh exit 0
