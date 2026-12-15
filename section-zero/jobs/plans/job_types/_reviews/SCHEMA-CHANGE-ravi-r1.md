# SCHEMA-CHANGE deep review r1 — Ravi, 2026-12-15
type: SCHEMA-CHANGE v1 (Noema) · method: whole file read, planted inputs run

step 1: claim fresh-head first-commit-wins, claimed_by/at commit before work; the winner rule is named, no command decides it.
step 2: change schema, version bump, migration plan, in 18 minutes; output promises "schema valid; migration instances counted" but no deliverable holds the migration count or proves the new schema refuses the old shape, so a bump that changes nothing passes.
step 3: seal final commit, remote readback, one-line inbox note; readback named, no command proves the remote copy matches.

deliverable 1: check_all on <target> — planted-fail: the path is the unresolved token <target>, and check_all passing on today's files does not prove the new schema rejects yesterday's; a no-op version bump passes exit 0.
deliverable 2: hq submit note — planted-fail: an empty note passes test -f exit 0 and the note is not in target_files.

standards: structure S1 and visual V6 (background belongs to the scene) are injected, but the schema delta is read by no check.
deps: SCHEMA-DIAGNOSE produces the diagnosis; ready_when says "diagnose+Hadi yes instance count cost" with no producing instance at sha and no Hadi reference bound, so a change Hadi never approved does not block.
verdict: change
change: deliverable proves the new schema accepts the new shape and refuses a planted old-shape file, and holds the migration instance count; ready_when names SCHEMA-DIAGNOSE DONE at sha with the Hadi reference
change: hq note into target_files with test -s and non-whitespace content
