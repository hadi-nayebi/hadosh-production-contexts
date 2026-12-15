# PDF-APPLY review r5 — Ravi, 2026-12-15
type: PDF-APPLY v5
Convergence round (r-821): re-check the r4 change lines + regression of every v5 deliverable. Lock claimed by ravi stream rev-1; planted 3-page PDFs, segments.json (seg-a/sc-a, seg-b/sc-b), records and notes in ~/workspace/scratch/revpile/PDF-APPLY/, placeholders substituted with jobs.py substitute() via ~/workspace/scratch/revpile/w1/h.py, run from ~/workspace/section-zero/polish. Fill: item_id F-3, verdict_ref msg-77, allowed_pages 2, before_sha = real sha256 of before.pdf.

## Prior change lines vs v5
r4 change 1 bind allowed_pages to the item's page(s): NOT DONE — allowed_pages is still a free mint value. Not re-raised as a change: PDF-STAMP80 (the producer) records Hadi's exact words, not a structured item-page field, so there is no producer field to bind to and no wrong edge; this is mint-trust hardening, parked in HARDENING.md.
r4 change 2 apply-diff non-text content + result regex: NOT DONE — apply-diff still compares extracted text only. Re-proven this round: after-image-outside.pdf changes only the vector/picture content of page 3 (outside allowed_pages 2; pdftoppm renders of page 3 differ, RENDER-DIFFERS) and `pdf_checks.py apply-diff ... --allowed-pages 2` exits 0 PASS. In a comic PDF the panel pictures are the content, so the allowed-pages boundary does not hold for the main payload: a check exits 0 on a wrong input — still a change. The result-regex half (digits/punctuation refused) is a false refusal of honest wording, not a pass on wrong input; parked in HARDENING.md.

step 1: Claim via jobs.py claim, claimed_by/at commit before work, mint refuses target_files missing deliverable/note paths — runnable.
step 2: Apply one item, re-render only allowed_pages preserving scene lines (re-read from segments_file), write record pdf_sha, note with instance/item_id/verdict_ref and five-word result, before_sha/before_file from the PDF-ASSEMBLE record — runnable; the ready_when baseline `scene-lines <before_file> --expect-ids-from <segments_file>` runs (before.pdf exit 0).
step 3: Seal final commit, `git show FETCH_HEAD:<path> | cmp - <path>` readback, submit note — runnable.

deliverable 1: apply_diff pdf_checks.py apply-diff --before-file --allowed-pages — planted-fail: page-2 text change exit 0; page-3 text change outside allowed exit 1; copy-of-after before_file with all-zero before_sha exit 1; unchanged PDF exit 1 (sha unchanged); page-3 picture-only change outside allowed exit 0 PASS (defect, see change).
deliverable 2: sha_record record-sha-full pdf_sha — planted-fail: record of after.pdf exit 0; same record vs a different PDF exit 3 REFUSED mismatch.
deliverable 3: scene_lines scene-lines --expect-ids-from segments_file — planted-fail: after.pdf exit 0; banana/potato renamed lines exit 1; dropped lines exit 1; before baseline exit 0.
deliverable 4: hq_note container_checks --expect + grep -qx instance + result regex — planted-fail: correct note exit 0; item_id F-9 vs F-3 exit 1; prose-only instance mention exit 1 (grep -qx); result: x exit 1 (regex); missing note exit 1.

standards: transcript T1 (feedback applied to locked wording); visual V5, V7 (re-rendered page keeps lettering/layout) — T1/V5/V7 exist in plans/context/STANDARDS.draft.json.
deps: PDF-STAMP80 (feedback item, verdict ref), PDF-SEGMENT (segments.json scene ids), PDF-ASSEMBLE (before_file/before_sha record, scene-line emission owner); all exist in ASSIGNMENT.md.

## Four lenses
category: atomic builder, pdf/production, 5 min bucket 5 kill 10 — fits.
video-agnostic: clean — no video names or numbers; item ids, pages and shas all minted.
compartment: unit is right; one item applied to the unit PDF.
information flow: transcript->PDF; scene ids re-read from segments.json, before bytes bound by sha; the page boundary is only proven for text, not for pictures.

verdict: change
change: make apply-diff refuse non-text changes outside allowed_pages (e.g. compare a per-page render hash via pdftoppm, or the raw page content stream + XObject bytes, for pages not in --allowed-pages); planted-fail: `python3 plans/core/jobs/pdf_checks.py apply-diff ~/workspace/scratch/revpile/PDF-APPLY/after-image-outside.pdf --before-sha <sha256 before.pdf> --item F-3 --before-file ~/workspace/scratch/revpile/PDF-APPLY/before.pdf --allowed-pages 2` exits 0 today and must exit nonzero, while after.pdf (page-2 change only) stays exit 0
