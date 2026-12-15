# TX-AMEND deep review r1 — Ravi, 2026-12-15
type: TX-AMEND v1 (Noema) · method: whole file read, planted inputs run

step 1: claim fresh-head first-commit-wins, claimed_by/at commit before work; same unnamed race as the other types, no command decides the winner.
step 2: apply as alternate or into locked file, changelog, invalidate dependents by source sha in 6 minutes; output promises "locked text matches approval; changelog entry; dependents invalidated list" but no deliverable reads the locked text against the approval, the changelog, or the invalidation list. Hadi's approval is never bound by message reference, so an unapproved wording change passes.
step 3: seal final commit, remote readback, one-line inbox note; readback named, no command proves the remote copy matches.

deliverable 1: jobs.py check with --changed <target> --before-dir $BEFORE_DIR --after-dir $AFTER_DIR — planted-fail: the path is the unresolved token <target> and the check reads two shell variables no step sets, so the command cannot run as written; even fixed, it checks instance shape, not that the new words equal the approved words.
deliverable 2: hq submit note — planted-fail: an empty note passes test -f exit 0 and the note is not in target_files.

standards: transcript T1 (locked words, changes only as A/B alternates) is injected, but no check consumes it; the alternate-versus-locked decision is the whole point of this type and has no mechanical home.
deps: OPS-CONDENSE carries Hadi's ruling into standards, and the amendment's producer is Hadi's approval in conversation; ready_when says only "Hadi approval" with no message reference, so readiness cannot be checked and a stale approval could be reused.
verdict: change
change: deliverables name the transcript file and prove the new text equals the approved text, the changelog entry exists, and the dependents-invalidated list matches the source-sha fan-out; approval bound by Hadi message reference in source
change: compartment unit or beat, not video, since one amendment touches one unit's words; side_chats names team lanes (Forward, Reviews) where the catalog contract allows role lanes only
change: hq note into target_files with test -s; ready_when names the approval reference, not the words "Hadi approval"
