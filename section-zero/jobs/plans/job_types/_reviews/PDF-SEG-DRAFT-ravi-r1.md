# PDF-SEG-DRAFT deep review r1 — Ravi, 2026-12-15
type: PDF-SEG-DRAFT v1 (Noema) · method: whole file read, planted inputs run

step 1: claim fresh-head first-commit-wins, claimed_by/at commit before work; same unnamed race as PDF-SEG-CONTEXT, no command decides the winner.
step 2: skeleton layout, balloons transcript words max2/panel, visual narration, effect annotation in 7 minutes; the max2 balloons rule and the panel-beat map are promised in output but no deliverable reads the draft, so a draft with five balloons per panel and no map passes everything.
step 3: seal final commit, remote readback, one-line inbox note; readback named, no command proves the remote copy matches.

deliverable 1: pdf_checks segments on segments.json — planted-fail: the check omits the required --standards argument so pdf_checks exits 2 on every input; the deliverable path is the unresolved token <target> while the check reads segments.json, a file this type does not produce (its producer is PDF-SEGMENT), so even a fixed command would prove the previous job, not this draft.
deliverable 2: hq submit note — planted-fail: an empty note passes test -f exit 0 and the note is not in target_files.

standards: transcript T1 (locked words in balloons) and visual V7 (panels_per_page) are injected, but no check consumes either; the two-balloons cap is a visual standard with no mechanical home.
deps: PDF-SEG-CONTEXT produces the context this draft consumes; ready_when names only the type, not the DONE instance at sha.
verdict: change
change: deliverables must name the draft file this job produces and check it: panel-beat map complete, balloons at most 2 per panel, transcript words verbatim against the locked transcript; segments check belongs to PDF-SEGMENT, not here
change: compartment segment, not unit; side_chats names team lanes (Forward, Reviews) where the catalog contract allows role lanes only
change: hq note into target_files with test -s; ready_when names the PDF-SEG-CONTEXT instance DONE at sha
