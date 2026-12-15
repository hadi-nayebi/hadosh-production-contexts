# PDF-ASSEMBLE deep review r1 — Ravi, 2026-12-15
type: PDF-ASSEMBLE v1 (Noema) · method: whole file read, planted inputs run

step 1: claim fresh-head first-commit-wins, claimed_by/at commit before work; same unnamed race as the other PDF types, no command decides the winner.
step 2: assemble PDF, page1 score/changes/gaps in 6 minutes; output promises "PDF opens; page count; score page present" but no deliverable opens a PDF, counts a page, or reads page 1, so a corrupt file with no score page passes everything.
step 3: seal final commit, remote readback, one-line inbox note; readback named, no command proves the remote copy matches, and the PDF sha that every later stamp binds to is never recorded here.

deliverable 1: pdf_checks segments on segments.json — planted-fail: the check omits the required --standards argument so pdf_checks exits 2 on every input; the deliverable path is the unresolved token <target> while the check reads segments.json, a file this type does not produce, so even a fixed command would prove PDF-SEGMENT, not the assembled PDF.
deliverable 2: hq submit note — planted-fail: an empty note passes test -f exit 0 and the note is not in target_files.

standards: transcript T1 and visual V7 (panels_per_page) are injected, but no check consumes either; page count from panels_per_page is a visual standard with no mechanical home in this type.
deps: PDF-SEG-IMAGE produces the segment pages this type assembles; ready_when names only the type, not the DONE instances at sha, so missing pages do not block readiness.
verdict: change
change: deliverable is the assembled PDF itself, checked mechanically: opens, page count matches panels, page 1 carries score/changes/gaps, and its sha is recorded for the stamp chain; the segments check belongs to PDF-SEGMENT, not here
change: compartment unit is right for assembly; side_chats names team lanes (Forward, Reviews) where the catalog contract allows role lanes only
change: hq note into target_files with test -s; ready_when names the PDF-SEG-IMAGE instances DONE at sha
