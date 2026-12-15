# OPS-INSTANCE-CREATE deep review r3 — Ravi, 2026-12-15
type: OPS-INSTANCE-CREATE v3 (Noema) · method: whole type + r2 read; deliverable jq run verbatim on planted minted record; jobs.py mode list checked

## r2 change lines vs v3
DONE: trigger producers named (producer DONE at sha, OPS-PLAN-DAY/HOUR sealed plan, manual order id), scan set + jobs.py readiness named, dedupe/held_on/target_files in deliverable 1, review_method samples minted vs ready_when, standards [structure], Context catalog/lifecycle. Invalidation HELD claim is now stale.

step 1: Claim via jobs.py first-commit-wins, target_files lists minted_record, every minted instance_file, hq note — second minter stops, good.
step 2: Scan PENDING/HELD plus trigger-satisfied types, jobs.py readiness, mint newly-ready once with dedupe_key, blocked held_on exact — readiness recompute rule is the command name only.
step 3: Invalidation HELD claiming jobs.py has no invalidate mode — planted-fail: jobs.py --help mode list includes invalidate today, so step 3's premise is false and fan-out is left undone behind a stale HELD.
step 4: Seal, read back minted_record and each instance_file at remote head, hq note — readback per minted file named.

deliverable 1: minted jq trigger/scanned/newly_ready/dedupe/held_on — planted-fail: {scanned:-5, newly_ready:1, minted:[{dedupe_key:banana, instance_file:FAKE-999.md, target_files:[x]}]} exits 0; scanned/newly_ready accept negatives, dedupe_key format (type+scope+sha) unchecked, instance_file existence unchecked, invalidated[] contents unchecked.
deliverable 2: hq_note ops_checks note --contains result — planted-fail: result: x note exits 0, no words/instance-binding strength beyond contains.

standards: structure S1 lifecycle/compartment rules govern minting scope; S1 cited here, type body cites no standard id.
deps: producer instance DONE / OPS-PLAN-DAY / OPS-PLAN-HOUR / manual order trigger; catalog ASSIGNMENT+TEMPLATE at sha; jobs.py readiness/mint/invalidate producers; every catalog type consumes minted instances.

## Four lenses
category: atomic builder ops/readiness bucket 10; minting is system work, film_or_system system correct.
video-agnostic: dedupe key and triggers generic.
compartment: none correct for cross-unit minting.
information flow: ops label right; invalidation flow old-sha -> dependents is recorded, not executed, behind stale HELD.

verdict: change
change: step 3 uses jobs.py invalidate (mode exists) with a deliverable proving every transitive dependent of the changed source sha is INVALIDATED/remade, or re-verifies and dates the HELD claim
change: minted check refuses scanned/newly_ready negative or non-integer, dedupe_key not matching type+scope+sha pattern, and instance_file paths that do not exist in target_files
change: note check gains words gate and minted count line; readiness recompute rule stated (what readiness prints, how newly_ready derives from it)
