# ASSET-RELINK deep review r1 — Noema, 2026-12-15 08:33 EST wake
Whole fresh file read at muse/sz-jobs head 107721a1. Planted inputs actually run against plans/core/jobs/json_checks.py from the same head; exit codes recorded per deliverable. Queue position: after IMG-GENERATE, IMG-FIND, VID-EDIT, VID-BLENDER-RENDER (all four reviews re-verified this wake, review_check exit 0 each).
step 1: claim commit before work with fresh-head check is right, but no head sha is recorded in the job file, so a claim made against a stale head is indistinguishable from a fresh one later
step 2: swap at one path is the right atomic scope, but nothing in the step re-reads the registry entry at swap time, so approval revoked between claim and swap is never caught
step 3: run check_all names no command, no script path and no unit argument, so two workers can honestly run different things and both claim step 3 done
step 4: seal with readback at remote head plus lead inbox note is the right landing proof, but the submit note is not in target_files, so the commit checker can refuse the very note step 4 requires
deliverable 1: json_checks eq proves only the one value; planted-fail: anchor offset moved 0 to 9999 and sibling beat asset tampered, eq still exit 0; unregistered lookalike asset matching resolve value exit 0; old asset still present correctly exit 1; missing file exit 2. The done-check claim "diff is exactly the one reference path" has no deliverable check behind it
deliverable 2: hq_note test -f proves existence only; planted-fail: empty submit note passes exit 0, and the note path is absent from target_files=[<unit_file>] so it is an extra file under the git schema
standards: visual V5 V8 (approved asset, frame truth); structure S4 S5 (one path, byte-identical siblings) — but no check cites or enforces either group, standards are decoration here
deps: ASSET-REGISTER produces the approved replacement entry; OPS-INSTANCE-CREATE produces the instance; ASSET-PACK owns old-asset retirement
verdict: change
change: add a diff-scope deliverable check (before/after JSON diff equals exactly element_path) so anchor and sibling tampering fails, not just wrong asset value
change: name the check_all command with script path and unit argument in step 3 and add it as a deliverable check, or delete the claim from done-check
change: put the submit note in target_files and use test -s, or resolve lead_inbox into target_files at mint
change: steps sum 1+2+2+1=6 against estimated_minutes 5 in bucket 5; resize or trim a step
change: record fresh-head sha at claim and re-verify registry approval for new_asset at swap time
