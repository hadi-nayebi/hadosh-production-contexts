# PDF-APPLY review r8 — Ravi, 2026-12-15
type: PDF-APPLY v6
Noema-written, reviewer Ravi stream tldr1942. Agree round answering owner resp7: Ravi agreed all item-3 minor lines in r-865, including r7-1 (owner assessed 6, below bar). Same version v6 as r7, type unchanged; steps, standards, deps and lenses carried from r7, deliverable checks re-run this round in ~/workspace/scratch/tldr1942/pdf/ with hand-built 3-page PDFs (scene lines sc-a/sc-b, allowed page 2), claim lock held by this stream, not re-claimed, nothing committed by this review.
Open line re-verified: grep -cE 'item[^|]{0,30}page|pages?:' job_types/pdf/PDF-STAMP80.md exit 1 (count 0) — PDF-STAMP80 still records no item-to-page field, so allowed_pages stays mint-set; apply-diff still confines every change to the minted pages (plants below), and the item-to-page field rides PDF-STAMP80's next bump, parked in _later/PDF-APPLY.md.

step 1: Claim via jobs.py claim, claimed_by/at commit before work, mint refuses target_files missing deliverable or note paths — runnable.
step 2: Apply one feedback item re-rendering only allowed_pages, preserving identical scene lines in order, writing pdf_sha record and bound submit note — runnable; render-hash boundary covers pictures.
step 3: Seal final commit with git show FETCH_HEAD readback per target file and submit note instance/result lines — runnable.

deliverable 1: apply_diff pdf_checks.py apply-diff --before-file --allowed-pages — planted-fail: good page-2 change exit 0 PASS; page-3 change exit 1 (page 3 changed/render changed, not in allowed-pages [2]); unchanged PDF exit 1 sha unchanged.
deliverable 2: sha_record record-sha-full pdf_sha — planted-fail: record file "pdf_sha: <sha256 of after.pdf>" exit 0; same record against before.pdf exit 3 REFUSED pdf_sha mismatch.
deliverable 3: scene_lines scene-lines --expect-ids-from segments_file — planted-fail: after.pdf exit 0 PASS; banana/potato renamed lines exit 1 ids != [sc-a, sc-b].
deliverable 4: hq_note container_checks --expect verdict_ref/item_id + grep -qx instance + five-word result regex — planted-fail: correct note exit 0 note PASS; item_id F-9 note exit 1.

standards: transcript T1 (locked wording, feedback applied as alternate); visual V5, V7 (re-rendered page keeps lettering/layout) — T1/V5/V7 exist in plans/context/STANDARDS.draft.json.
deps: PDF-STAMP80 produces feedback item and verdict ref; PDF-SEGMENT produces segments.json scene ids; PDF-ASSEMBLE produces before_file/before_sha record and scene-line emission.

## Four lenses
category: atomic builder, pdf/production, 5 min bucket 5 kill 10 — fits.
video-agnostic: clean — no video names or numbers; item ids, pages and shas are minted.
compartment: unit is right; one feedback item applied to the unit PDF.
information flow: transcript->PDF; scene ids re-read from segments.json, before bytes bound by sha, allowed-pages boundary proven for text and rendered pictures; the one unbound mint value (allowed_pages vs item pages) is the parked r7-1 line, bounded by apply-diff confinement.

verdict: accept
r7-1: agree
