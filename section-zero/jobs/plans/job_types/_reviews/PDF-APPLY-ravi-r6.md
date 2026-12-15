# PDF-APPLY review r6 — Ravi, 2026-12-15
type: PDF-APPLY v6
Convergence round (r-821/r-828): re-check r5 change line + regression of every v6 deliverable + broken-edge check. Claims held by lead stream tldr1522; planted 3-page PDFs, segments.json (seg-a/sc-a, seg-b/sc-b), records and notes in ~/workspace/scratch/tldr1522a/PDF-APPLY/, every deliverable check run verbatim with placeholders substituted (item_id F-3, verdict_ref msg-77, allowed_pages 2, before_sha = real sha256 of before.pdf) from ~/workspace/section-zero/polish via ~/workspace/scratch/tldr1522a/run.py, results in ~/workspace/scratch/tldr1522a/results.txt.

## Prior change lines vs v6
r5 change apply-diff must refuse non-text changes outside allowed_pages: DONE — v6 output/step 2 name per-page pdftoppm render-hash comparison, and pdf_checks.py apply-diff implements it. Re-run of the exact r5 plant: after-image-outside.pdf (picture/vector-only change on page 3, allowed_pages 2) now exits 1 "page 3 render changed (non-text content) but is not in allowed-pages [2]"; after.pdf (page-2 change only) stays exit 0.
Broken edge: none found. PDF-ASSEMBLE emits exactly the scene lines and pdf_sha record this type consumes (its scene_lines deliverable is the same scene-lines --expect-ids-from check, run on before.pdf here exit 0 as the ready baseline); PDF-SEGMENT segments.json scene_id-else-id order is what scene-lines re-reads; PDF-STAMP80 feedback item/verdict ref are the item_id/verdict_ref bound in the note check. producer_check.py exits 0 (98 types, 0 orphans); check_types.py 0 defects.

step 1: Claim via jobs.py claim, claimed_by/at commit before work, mint refuses target_files missing deliverable or note paths — runnable.
step 2: Apply one feedback item re-rendering only allowed_pages, preserving identical scene lines in order, writing pdf_sha record and bound submit note — runnable; render-hash boundary now covers pictures.
step 3: Seal final commit with git show FETCH_HEAD readback per target file and submit note instance/result lines — runnable.

deliverable 1: apply_diff pdf_checks.py apply-diff --before-file --allowed-pages — planted-fail: good page-2 change exit 0; page-3 picture-only change exit 1 render changed; page-3 text change exit 1; unchanged PDF exit 1 sha unchanged; copy-of-after before_file with all-zero before_sha exit 1 sha mismatch.
deliverable 2: sha_record record-sha-full pdf_sha — planted-fail: record of after.pdf exit 0; same record against before.pdf exit 3 REFUSED pdf_sha mismatch.
deliverable 3: scene_lines scene-lines --expect-ids-from segments_file — planted-fail: after.pdf exit 0 and before baseline exit 0; banana/potato renamed lines exit 1 ids != [sc-a, sc-b]; dropped lines exit 1 no scene lines.
deliverable 4: hq_note container_checks --expect verdict_ref/item_id + grep -qx instance + five-word result regex — planted-fail: correct note exit 0; item_id F-9 note exit 1; prose-only instance mention exit 1; result: x exit 1.

standards: transcript T1 (locked wording, feedback applied as alternate); visual V5, V7 (re-rendered page keeps lettering/layout) — T1/V5/V7 exist in plans/context/STANDARDS.draft.json.
deps: PDF-STAMP80 produces feedback item and verdict ref; PDF-SEGMENT produces segments.json scene ids; PDF-ASSEMBLE produces before_file/before_sha record and scene-line emission.

## Four lenses
category: atomic builder, pdf/production, 5 min bucket 5 kill 10 — fits.
video-agnostic: clean — no video names or numbers; item ids, pages and shas are minted.
compartment: unit is right; one feedback item applied to the unit PDF.
information flow: transcript->PDF; scene ids re-read from segments.json, before bytes bound by sha, allowed-pages boundary now proven for text and rendered pictures.

Hardening (not verdict): allowed_pages remains a free mint value because PDF-STAMP80 records Hadi's exact words, not a structured item-page field (r5, parked); result regex refuses digits/punctuation in honest wording (false refusal, not a pass on wrong input).

verdict: accept
