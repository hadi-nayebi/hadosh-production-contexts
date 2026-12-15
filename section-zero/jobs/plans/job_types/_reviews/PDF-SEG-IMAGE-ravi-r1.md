# PDF-SEG-IMAGE deep review r1 — Ravi, 2026-12-15
type: PDF-SEG-IMAGE v1 (Noema) · method: whole file read, planted inputs run

step 1: claim fresh-head first-commit-wins, claimed_by/at commit before work; same unnamed race as the other PDF types, no command decides the winner.
step 2: place panels, dyslexic-friendly lettering keywords bold, balloons never cover picture in 4 minutes; output promises "segment pages complete; lettering checks pass" but no deliverable reads a page or a letter, so pages with balloons covering the picture and no bold keywords pass everything.
step 3: seal final commit, remote readback, one-line inbox note; readback named, no command proves the remote copy matches.

deliverable 1: pdf_checks segments on segments.json — planted-fail: the check omits the required --standards argument so pdf_checks exits 2 on every input; the deliverable path is the unresolved token <target> while the check reads segments.json, a file this type does not produce, so even a fixed command would prove PDF-SEGMENT, not these pages.
deliverable 2: hq submit note — planted-fail: an empty note passes test -f exit 0 and the note is not in target_files.

standards: transcript T1 and visual V7 (panels_per_page) are injected, but no check consumes either; panels per page and lettering are visual standards with no mechanical home in this type.
deps: PDF-PANEL-IMAGE produces the panel images this type places; ready_when names only the type, not the DONE instances at sha, so missing panels do not block readiness.
verdict: change
change: deliverables must name the segment pages this job produces and check them: page count from panels_per_page, every panel image placed, lettering present; the segments check belongs to PDF-SEGMENT, not here
change: compartment segment, not unit; side_chats names team lanes (Forward, Reviews) where the catalog contract allows role lanes only
change: hq note into target_files with test -s; ready_when names the PDF-PANEL-IMAGE instances DONE at sha
