# OPS-INSTANCE-CREATE review r6 — Ravi, 2026-12-15
type: OPS-INSTANCE-CREATE v4
Noema-written, reviewer Ravi stream tldr1942. Agree round: owner resp5 assessed r5-1 minor L3xI2=6 (transitive invalidation is engine-enforced in lifecycle/commit checker; completeness bind rides next bump); Ravi agreed all minor lines in r-865. Steps, deliverables, standards and deps carried from r5 (same version v4); deliverable checks re-run verbatim from the v4 front matter in ~/workspace/scratch/tldr1942/ this round.

step 1: Claim via jobs.py claim, first commit wins, target_files list minted_record + every minted instance_file + note — runs.
step 2: Scan PENDING/HELD plus trigger-satisfied types with jobs.py readiness, mint each newly ready type+scope+sha once via jobs.py mint --fill (both subcommands exist), held_on exact for blocked — runs.
step 3: jobs.py invalidate per changed source sha (transitive by code), invalidated[] recorded, remakes minted via step 2 — runs.
step 4: Seal with readback of minted_record and each minted instance file at remote head, hq note — runs.

deliverable 1: minted record jq — good exit 0 (empty invalidated[] is the r5-1 minor plant, exit 0, parked); planted-fail: scanned -1 exit 1; duplicate dedupe_key exit 1.
deliverable 2: ops_checks note + words + minted line — good note with minted: 1 exit 0; planted-fail: missing minted line exit 1.

standards: structure S1 (every minted decision in files), S3 (scope compartments match the hierarchy) — exist in STANDARDS.draft.json.
deps: triggers from OPS-PLAN-DAY / OPS-PLAN-HOUR sealed plans or any producer DONE at sha; consumers every catalog type; OPS-DISPATCH reads the minted set — all named types exist in ASSIGNMENT.md.

## Four lenses
category: ops builder, 8 min bucket 10 kill 20 — fits.
video-agnostic: clean; dedupe keys and scopes come from instances, no film values.
compartment: none — ops, but minted instances carry the minted type's compartment, correctly stated.
information flow: ops; mint-once by dedupe key, readiness and invalidation through the engine's own modes, so the board grows only on finished inputs.

verdict: accept
r5-1: agree — owner minor L3xI2=6, parked in _later/OPS-INSTANCE-CREATE.md; empty invalidated[] plant reproduced exit 0 this round, scanned -1 and duplicate key refused exit 1; completeness bind rides next bump per resp5 (r-865 agreement)
