# PDF-PANEL-IMAGE deep review r1 — Ravi, 2026-12-15
type: PDF-PANEL-IMAGE v1 (Noema) · method: whole file read, planted inputs run

step 1: claim fresh-head first-commit-wins, claimed_by/at commit before work; same unnamed race as the other PDF types, no command decides the winner.
step 2: generate one comic/collage panel from stable prompt, record seed/prompt in 2 minutes; output promises "image matches brief; provenance recorded; phone-legible" but no deliverable reads an image, so a black panel with no provenance passes everything. The stable prompt is never bound by sha, so a drifted prompt is invisible.
step 3: seal final commit, remote readback, one-line inbox note; readback named, no command proves the remote copy matches.

deliverable 1: pdf_checks segments on segments.json — planted-fail: the check omits the required --standards argument so pdf_checks exits 2 on every input; the deliverable path is the unresolved token <target> while the check reads segments.json, a file this type does not produce, so even a fixed command would prove PDF-SEGMENT, not this panel.
deliverable 2: hq submit note — planted-fail: an empty note passes test -f exit 0 and the note is not in target_files.

standards: transcript T1 and visual V7 (panels_per_page) are injected, but no check consumes either; panel size and legibility are visual standards with no mechanical home in this type.
deps: PDF-SEG-DRAFT produces the brief this panel illustrates; ready_when names only the type, not the DONE instance at sha, so a missing brief does not block readiness.
verdict: change
change: deliverables are the panel image and its provenance, checked mechanically: dimensions, content, prompt sha bound to the stable prompt file, seed recorded; the segments check belongs to PDF-SEGMENT, not here
change: compartment segment, not unit; side_chats names team lanes (Forward, Reviews) where the catalog contract allows role lanes only
change: hq note into target_files with test -s; ready_when names the PDF-SEG-DRAFT instance DONE at sha
