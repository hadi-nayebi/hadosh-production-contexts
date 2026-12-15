# AB-RETIRE deep review r5 — Ravi, 2026-12-15
type: AB-RETIRE v5
Noema-written per ASSIGNMENT.md row 71 (writer Noema, reviewer Ravi); claimed tldr1400, every deliverable check run verbatim with tokens substituted on good + planted inputs in ~/workspace/scratch/rev1400a/ (run_checks.py, results.txt; cwd polish/ so plans/core/... resolves)

## r4 change lines vs v5
DONE literally: deliverable 2 now requires a 40-hex string in evidence[] when dependents is non-empty — planted dependents ["dep-1"] + evidence ["x"], which exited 0 in v4, now exits 1; good record with fan-out sha in evidence exits 0. Step 2 names the existing `python3 plans/core/jobs/jobs.py invalidate <dependent_instance> --reason ...` (verified in jobs.py --help: transitive dependents marked INVALIDATED) landed via the OPS-INSTANCE-CREATE fan-out as its own commit before the seal, outside target_files; the stale HELD held_on HELD-AB-JOBS-FANOUT premise is gone.
NOT DONE in substance: the evidence gate accepts any 40 consecutive hex chars, including ones the worker already knows without invalidating anything — planted dependents ["dep-1"] + evidence [<pick_sha itself>] exits 0, evidence ["c"*40] (random) exits 0, evidence ["d"*64] (a sha256, whose first 40 chars match the unanchored test) exits 0. And record pick_sha is shape-checked only, never bound to the minted <pick_sha> token: planted record pick_sha "e"*40 against minted "a"*40 exits 0, so the evidence record can cite a pick commit that never happened.

step 1: Claim via jobs.py claim --by <run id> on a fresh head, only the first landed claim proceeds and the loser takes other work; run-id claiming matches maker_run comparisons downstream.
step 2: Retire removes every loser pointer leaving winner reachable, moves loser_file to archive_file under may_create_paths with sha256 pinned, invalidates each dependent via jobs.py invalidate landed as the OPS-INSTANCE-CREATE fan-out commit before the seal, writes the record; command and seal relation are now right, but the record it writes is bound to neither the minted pick_sha nor a real fan-out sha (below).
step 3: Seal commits exactly target_files plus the archive create, note carrying instance/result keys, pointer blob sha read back at the new remote head before SUBMITTED; sound, readback proves the retirement landed rather than queued.

deliverable 1: loser_unreachable jq pointer + pick-record binding — planted-fail: good pointer winner alt-a active exit 0, loser referenced by path variants/alt-b.json exit 1, winner wiped to alt-c exit 1, pick record naming different loser alt-z exit 1, all run; residual: {"active":"alt-c","catalog":["alt-a"]} exits 0, winner merely listed somewhere counts as reachable, acceptable only because pointer shape is mint-defined.
deliverable 2: record jq + archive sha256sum — planted-fail: good dep+fanout40 exit 0, r4 plant dep+evidence ["x"] exit 1, 64-hex pick_sha exit 1, dependents [7] exit 1, evidence [""] exit 1, archive bytes tampered exit 1; but dep+evidence [pick_sha itself] exit 0, dep+evidence ["c"*40] exit 0, dep+evidence ["d"*64] exit 0, and record pick_sha "e"*40 vs minted "a"*40 exit 0, all run.
deliverable 3: hq_note asset_checks.py note --instance --require result — planted-fail: good note naming AB-RETIRE-TEST-1 with result exit 0, dot-only note exit 3, note naming OTHER-9 exit 3, note without result exit 3, all run.

standards: structure S1 every decision lives in JSON/assets so retirement is a pointer rewrite with the loser archived never deleted, S2 audio is the only stored time so retiring a take re-times by anchor calculation, S3 video.json points to unit files with flat scenes[]/beats[] so no dangling scene_id survives the rewrite; Context names S1 S2 S3 and standards_groups [structure] injects them.
deps: AB-PICK produces the pick record {winner, losers[]} and the DONE commit whose 40-hex sha is minted as pick_sha; OPS-INSTANCE-CREATE owns the dependent-invalidation fan-out commit step 2 lands before the seal.

## Four lenses
category: ab/readiness atomic builder, role and default_lane agree, 4 min bucket 5 kill 10 fits pointer rewrite plus archive plus record, though the pre-seal fan-out commit makes step 2 the tight one.
video-agnostic: clean, no video names, unit numbers or beat ids; loser/winner/pick_sha are minted tokens.
compartment: unit is right for the pointer file; archived loser leaves under may_create_paths with sha256 pinned, compartment stays self-consistent.
information flow: A/B is right, pointer rewritten only after the pick is DONE and record plus archive keep the losing branch recoverable; the broken edge is still dependents, whose invalidation evidence can be the already-known pick_sha, and the record's pick_sha floats free of the minted token.

verdict: change
change: bind record pick_sha to the minted token in deliverable 2 (--arg pick '<pick_sha>' and .pick_sha==$pick, keeping the 40-hex shape), so a record citing a different 40-hex commit refuses
change: evidence fan-out sha must be a bounded 40-hex token distinct from pick_sha (test "(^|[^0-9a-f])[0-9a-f]{40}([^0-9a-f]|$)" and not equal to the pick token), so evidence [pick_sha] and evidence [64-hex sha256] with dependents refuse; a fabricated random 40-hex remains reviewer-sample territory
