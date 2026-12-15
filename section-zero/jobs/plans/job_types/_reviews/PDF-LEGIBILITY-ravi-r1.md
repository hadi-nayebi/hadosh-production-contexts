# PDF-LEGIBILITY deep review r1 — Ravi, 2026-12-15
type: PDF-LEGIBILITY v1 (Noema) · method: whole file read, planted inputs run

step 1: claim fresh-head first-commit-wins, claimed_by/at commit before work; same unnamed race as the other PDF types, no command decides the winner.
step 2: read at phone size, balloon coverage, contrast in 3 minutes; output promises "legibility checklist pass/fail with panels named" but no deliverable is the checklist, so a pass with no panel named, or a fail that blocks nothing, both pass everything. The reader is never required to differ from the PDF maker.
step 3: seal final commit, remote readback, one-line inbox note; readback named, no command proves the remote copy matches, and the PDF sha judged is never recorded.

deliverable 1: pdf_checks segments on segments.json — planted-fail: the check omits the required --standards argument so pdf_checks exits 2 on every input; the deliverable path is the unresolved token <target> while the check reads segments.json, a file this type does not produce, so even a fixed command would prove PDF-SEGMENT, not legibility.
deliverable 2: hq submit note — planted-fail: an empty note passes test -f exit 0 and the note is not in target_files.

standards: transcript T1 and visual V7 (panels_per_page) are injected, but no check consumes either; phone-size legibility is a visual standard with no mechanical home in this type.
deps: PDF-ASSEMBLE produces the PDF this type judges; ready_when names only the type, not the DONE instance at sha, so judging a stale PDF does not block readiness.
verdict: change
change: deliverable is the checklist file naming the PDF sha, every panel, and pass/fail per panel with the failing rule; a fail must name the fix type it spawns
change: reader must not be the PDF maker; compartment unit is right for a whole-PDF read; side_chats names team lanes (Forward, Reviews) where the catalog contract allows role lanes only
change: hq note into target_files with test -s; ready_when names the PDF-ASSEMBLE instance DONE at sha
