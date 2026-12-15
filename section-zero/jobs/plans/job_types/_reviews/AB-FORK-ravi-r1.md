# AB-FORK deep review r1 — Ravi, 2026-12-15
type: AB-FORK v1 (Noema) · method: whole file read, planted inputs run

step 1: claim fresh-head first-commit-wins, claimed_by/at commit before work; the winner rule is named, no command decides it.
step 2: fork alternate compartment, in 3 minutes; output promises "fork isolated; base untouched" but no deliverable proves the base sha is unchanged, so editing the base passes.
step 3: seal final commit, remote readback, one-line inbox note; readback named, no command proves the remote copy matches.

deliverable 1: jobs.py check with shell variables — planted-fail: the check reads $BEFORE_DIR and $AFTER_DIR that no step sets, and the path is the unresolved token <target>, so it cannot run as written.
deliverable 2: hq submit note — planted-fail: an empty note passes test -f exit 0 and the note is not in target_files.

standards: no standards group is injected, so isolation is judged against nothing.
deps: AB-SPEC produces the spec; ready_when says only "AB-SPEC" with no producing instance at sha, so forking without a spec does not block.
verdict: change
change: deliverable proves the base sha unchanged and the fork differs only inside the named compartment; ready_when names AB-SPEC DONE at sha and a standards group is injected
change: hq note into target_files with test -s and non-whitespace content
