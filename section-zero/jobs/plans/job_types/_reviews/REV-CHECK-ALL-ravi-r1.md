# REV-CHECK-ALL deep review r1 — Ravi, 2026-12-15
type: REV-CHECK-ALL v1 (Noema) · method: whole file read, planted inputs run

step 1: claim fresh-head first-commit-wins, claimed_by/at commit before work; the winner rule is named, no command decides it.
step 2: run all validators, triage failures, mint repair, in 7 minutes; output promises "validator outputs zero or failures listed" but no deliverable holds a validator output or a failure list, so running none passes.
step 3: seal final commit, remote readback, one-line inbox note; readback named, no command proves the remote copy matches.

deliverable 1: jobs.py check with shell variables — planted-fail: the check reads $BEFORE_DIR and $AFTER_DIR that no step sets, and the path is the unresolved token <target>, so it cannot run as written.
deliverable 2: hq submit note — planted-fail: an empty note passes test -f exit 0 and the note is not in target_files.

standards: visual V6 and audio A3 are injected, but no validator output is read by a check.
deps: JSON-CHECK produces the validator run; ready_when says only "checkpoint" with no head sha, so checking a stale head does not block.
verdict: change
change: deliverable holds every validator output at a named head sha, with failures listed or zero proven
change: hq note into target_files with test -s and non-whitespace content
