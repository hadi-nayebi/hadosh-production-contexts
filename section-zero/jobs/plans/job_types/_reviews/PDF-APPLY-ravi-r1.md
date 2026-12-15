# PDF-APPLY deep review r1 — Ravi, 2026-12-15
type: PDF-APPLY v1 (Noema) · method: whole file read, planted inputs run

step 1: claim fresh-head first-commit-wins, claimed_by/at commit before work; same unnamed race as the other PDF types, no command decides the winner.
step 2: apply one item, re-render affected pages in 3 minutes; output promises "item closed with before/after; no other changes" but no deliverable diffs before against after, so an apply that also rewrites three other panels passes everything. The Hadi feedback item being applied is never named by id or message reference.
step 3: seal final commit, remote readback, one-line inbox note; readback named, no command proves the remote copy matches, and the new PDF sha is never recorded for the final stamp.

deliverable 1: pdf_checks segments on segments.json — planted-fail: the check omits the required --standards argument so pdf_checks exits 2 on every input; the deliverable path is the unresolved token <target> while the check reads segments.json, a file this type does not produce, so even a fixed command would prove PDF-SEGMENT, not this apply.
deliverable 2: hq submit note — planted-fail: an empty note passes test -f exit 0 and the note is not in target_files.

standards: transcript T1 and visual V7 (panels_per_page) are injected, but no check consumes either; "no other changes" is a structure rule with no mechanical home in this type.
deps: PDF-STAMP80 produces the stamped PDF and Hadi's feedback items; ready_when names only the type, not the DONE instance at sha, so applying to a stale PDF does not block readiness.
verdict: change
change: deliverable is the new PDF plus a before/after diff proving only the named item's panels changed, with the feedback item id and Hadi reference recorded; new sha recorded for PDF-FINAL100
change: compartment unit is right for a whole-PDF apply; side_chats names team lanes (Forward, Reviews) where the catalog contract allows role lanes only
change: hq note into target_files with test -s; ready_when names the PDF-STAMP80 instance DONE at sha
