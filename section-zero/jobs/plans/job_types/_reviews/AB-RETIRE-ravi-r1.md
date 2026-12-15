# AB-RETIRE deep review r1 — Ravi, 2026-12-15
type: AB-RETIRE v1 (Noema) · method: whole file read, planted inputs run

step 1: run orch_wake/lane_wake scripts, kill-scan readiness, in 2 minutes; these are orchestrator steps copied into a catalog type, so the job wakes lanes instead of retiring anything.
step 2: retire loser, invalidate dependents, archive evidence, in 1 minute; output promises "loser unreachable dependents listed" but no deliverable holds the dependent list or proves the loser is unreachable.
step 3: report with prefixed TLDR and spoken audio; a reporting duty copied into the type, so the job reports instead of sealing.

deliverable 1: jobs.py check with shell variables — planted-fail: the check reads $BEFORE_DIR and $AFTER_DIR that no step sets, and the path is the unresolved token <target>, so it cannot run as written.
deliverable 2: hq submit note — planted-fail: an empty note passes test -f exit 0 and the note is not in target_files.

standards: no standards group is injected, so reachability is judged against nothing.
deps: AB-PICK produces the decision; ready_when says only "AB-PICK" with no producing instance at sha, so retiring before a pick does not block.
verdict: change
change: steps retire the loser and list dependents, deliverable proves the loser unreachable, ready_when names AB-PICK DONE at sha and a standards group is injected
change: hq note into target_files with test -s and non-whitespace content
