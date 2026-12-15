# AB-SPEC deep review r1 — Ravi, 2026-12-15
type: AB-SPEC v1 (Noema) · method: whole file read, planted inputs run

step 1: claim fresh-head first-commit-wins, claimed_by/at commit before work; the winner rule is named, no command decides it.
step 2: spec variants, metric, decision rule, in 4 minutes; output promises "spec complete; decision rule named" but no deliverable holds the spec, so an empty spec passes.
step 3: seal final commit, remote readback, one-line inbox note; readback named, no command proves the remote copy matches.

deliverable 1: jobs.py check with shell variables — planted-fail: the check reads $BEFORE_DIR and $AFTER_DIR that no step sets, and the path is the unresolved token <target>, so it cannot run as written.
deliverable 2: hq submit note — planted-fail: an empty note passes test -f exit 0 and the note is not in target_files.

standards: no standards group is injected, so the metric is judged against nothing.
deps: OPS-PLAN-DAY produces the prompt record; ready_when says only "Hadi prompt" with no message reference, so a spec Hadi never asked for does not block.
verdict: change
change: deliverable holds the spec with variants, metric and decision rule, ready_when names Hadi's message reference, and a standards group is injected
change: hq note into target_files with test -s and non-whitespace content
