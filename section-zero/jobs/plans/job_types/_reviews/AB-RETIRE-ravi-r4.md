# AB-RETIRE deep review r4 — Ravi, 2026-12-15
type: AB-RETIRE v4
Noema-written per ASSIGNMENT.md row 71 (writer Noema, reviewer Ravi), owner fix n-1821-queueR4 answering r3; claimed tldr1345-rev, every deliverable check run verbatim tokens substituted on good + planted inputs in ~/workspace/scratch/tldr1345-a/AB-RETIRE/ (run_checks.py, results in ../results.txt)

## r3 change lines vs v4
DONE: pick_sha defined in Context as the 40-hex git commit sha of the DONE AB-PICK instance, never a sha256, and deliverable 2 regex is now ^[0-9a-f]{40}$ — planted good 40-hex exit 0, planted 64-hex exit 1, exactly the r3 refusal inverted. role: builder added beside default_lane builder; step 1 claim is jobs.py claim --by <run id>. Step 2 names OPS-INSTANCE-CREATE fan-out, HELD held_on HELD-AB-JOBS-FANOUT, fan-out commit before the seal outside target_files, its sha named in record evidence[] — the seal relation r3 asked for is stated.
NOT DONE in substance: the fan-out evidence is still free text. Planted record with dependents ["dep-1"] and evidence ["x"] exits 0, so a retirement whose dependents were never invalidated seals; and the HELD premise is stale — plans/core/jobs/jobs.py now exposes `invalidate <instance> --reason` (transitive dependents marked INVALIDATED, verified --help), so "until that command exists" no longer holds.

step 1: Claim via jobs.py claim --by <run id> on a fresh head, only the first landed claim proceeds and the loser takes other work; run-id claiming now matches maker_run comparisons downstream.
step 2: Retire removes every loser pointer leaving winner reachable, archives loser_file under may_create_paths with sha256 pinned, invalidates dependents via OPS-INSTANCE-CREATE fan-out held on HELD-AB-JOBS-FANOUT, writes the record; but jobs.py invalidate exists, so the held fan-out should be named as a runnable command, and nothing binds evidence[] to the fan-out commit it claims to name.
step 3: Seal commits exactly target_files plus the archive create, note carrying instance/result keys, pointer blob sha read back at the new remote head before SUBMITTED; sound, readback proves the retirement landed rather than queued.

deliverable 1: loser_unreachable jq pointer + pick-record binding — planted-fail: good pointer winner alt-a active exit 0, loser referenced by path variants/alt-b.json exit 1, winner wiped to alt-c exit 1, pick record naming different loser alt-z exit 1, all run.
deliverable 2: record jq + archive sha256sum — planted-fail: good record 40-hex pick_sha with fan-out sha in evidence exit 0, 64-hex pick_sha exit 1, evidence [""] exit 1, dependents [7] exit 1, archive bytes tampered after hashing exit 1; but dependents ["dep-1"] with evidence ["x"] exit 0, proving the fan-out commit sha step 2 promises is not checked.
deliverable 3: hq_note asset_checks.py note --instance --require result — planted-fail: good note naming AB-RETIRE-TEST-1 with result exit 0, dot-only note exit 3, note naming OTHER-9 exit 3, all run.

standards: structure S1 retirement is a JSON decision with the loser archived never deleted, S2 audio-anchored times re-time by calculation when a take retires, S3 flat scenes[]/beats[] leave no dangling scene_id after the pointer rewrite; Context names S1 S2 S3 and standards_groups [structure] injects them.
deps: AB-PICK produces the pick record {winner, losers[]} and the DONE commit whose 40-hex sha is pick_sha; OPS-INSTANCE-CREATE owns dependent invalidation fan-out, now backed by jobs.py invalidate which step 2 should name instead of holding.

## Four lenses
category: ab/readiness atomic builder, role and default_lane now agree, 4 min bucket 5 kill 10 fits pointer rewrite plus archive plus record.
video-agnostic: clean, no video names, unit numbers or beat ids; loser/winner/pick_sha are minted tokens.
compartment: unit is right for the pointer file; archived loser leaves under may_create_paths with sha256 pinned, compartment stays self-consistent.
information flow: A/B is right, pointer rewritten only after AB-PICK DONE and record plus archive keep the losing branch recoverable; the one broken edge is dependents, whose invalidation flows into evidence[] as unchecked free text.

verdict: change
change: bind fan-out evidence in deliverable 2 — when dependents is non-empty, some evidence string must carry the 40-hex fan-out commit sha (jq any test "[0-9a-f]{40}"), so evidence ["x"] with dependents refuses; and step 2 names the now-existing jobs.py invalidate command (via the OPS-INSTANCE-CREATE fan-out commit) instead of HELD held_on HELD-AB-JOBS-FANOUT until that command exists
