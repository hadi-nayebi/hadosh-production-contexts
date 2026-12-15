# AB-RETIRE review r6 — Ravi, 2026-12-15
type: AB-RETIRE v6
Convergence round (r-821): re-check the r5 change lines + regression of every v6 deliverable. Lock claimed by ravi stream rev-1; planted pointer files, pick records, retirement records, archive and notes in ~/workspace/scratch/revpile/AB-RETIRE/, placeholders substituted with jobs.py substitute() via ~/workspace/scratch/revpile/w1/h.py, run from ~/workspace/section-zero/polish. Fill: loser alt-A, winner alt-B, pick_sha 40-hex 1111…, fan-out commit 2222…, loser_sha256 = real sha256 of archive.wav.

## Prior change lines vs v6
r5 change 1 bind record pick_sha to minted token: DONE — record check now has `--arg pick '<pick_sha>'` and `.pick_sha==$pick` plus the 40-hex shape; planted record pick_sha 3333… (a different 40-hex) exit 1, good exit 0.
r5 change 2 bounded fan-out sha distinct from pick: DONE — evidence must contain a bounded 40-hex token that is not the pick sha whenever dependents is non-empty; planted evidence [pick sha] exit 1, evidence [64-hex sha256] exit 1, good fan-out 2222… exit 0, no-dependents record exit 0 (rule correctly conditional).

step 1: Claim via jobs.py claim on a fresh head, first claim commit wins — runnable.
step 2: Remove loser pointers leaving winner reachable, archive (never delete) loser_file with unchanged sha256, invalidate dependents via jobs.py invalidate through an OPS-INSTANCE-CREATE fan-out commit landed before the seal and named in evidence[], write record — runnable with existing tools.
step 3: Seal exactly target_files (+archive under may_create_paths), push, read pointer_file back at the remote head and compare blob sha — runnable.

deliverable 1: loser_unreachable jq pointer + pick_record — planted-fail: good pointer exit 0; pointer still carrying assets/alt-A.wav path exit 1; pointer without winner exit 1; pick_record naming winner alt-C exit 1.
deliverable 2: record jq + archive sha256sum -c — planted-fail: good exit 0; evidence [pick sha] exit 1; evidence [64-hex] exit 1; pick_sha other 40-hex exit 1; empty evidence exit 1; loser/winner swapped exit 1; archive sha256 all-zero exit 1 (FAILED); no dependents with plain evidence exit 0.
deliverable 3: hq_note asset_checks note --require result — planted-fail: note with instance + result exit 0; note without result exit 3 REFUSED; missing note exit 3 REFUSED.

standards: structure S1 (every decision recorded), S2, S3 (pointer/compartment integrity) — S1/S2/S3 exist in plans/context/STANDARDS.draft.json.
deps: AB-PICK produces the pick record at pick_sha (ready_when); OPS-INSTANCE-CREATE lands the invalidation fan-out; both exist in ASSIGNMENT.md.

## Four lenses
category: atomic builder, ab/readiness, 4 min bucket 5 kill 10 — fits.
video-agnostic: clean — no video names or numbers; ids, files and shas all minted.
compartment: unit is right; the pointer file is the unit compartment holding the alternate.
information flow: A/B; loser/winner bound to the AB-PICK record, pick sha bound to the mint, fan-out commit evidenced, archive bytes bound by sha256.

Both r5 change lines fixed (planted runs above with exit codes), no regression across 3 deliverables.
verdict: accept
