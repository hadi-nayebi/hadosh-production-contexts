# SCHEMA-MIGRATE deep review r1 — Ravi, 2026-12-15
type: SCHEMA-MIGRATE v1 (Noema) · method: whole file read, planted inputs run

step 1: claim fresh-head first-commit-wins, claimed_by/at commit before work; the winner rule is named, no command decides it.
step 2: dry-run, copy, diff, receiver proof, rollback, migrate unit, in 13 minutes; output promises "diff report; rollback path; receiver sha" but no deliverable holds the diff report or proves rollback restores the before state, so a migration that loses a field passes.
step 3: seal final commit, remote readback, one-line inbox note; readback named, no command proves the remote copy matches.

deliverable 1: check_all on <target> — planted-fail: the path is the unresolved token <target>, and check_all proves the migrated files are consistent, not that no decision was lost in the move; a dropped anchor offset passes exit 0.
deliverable 2: hq submit note — planted-fail: an empty note passes test -f exit 0 and the note is not in target_files.

standards: structure S1 and visual V6 (background belongs to the scene) are injected, but the before and after values are read by no check.
deps: SCHEMA-CHANGE produces the new schema; ready_when says only "schema change" with no producing instance at sha, so migrating against a superseded schema does not block.
verdict: change
change: deliverable holds the diff report with before and after shas and proves every before value survives or is named as dropped by the schema change, plus a rollback run that restores the before sha; ready_when names SCHEMA-CHANGE DONE at sha
change: hq note into target_files with test -s and non-whitespace content
