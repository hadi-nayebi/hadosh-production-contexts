# PDF-ASSEMBLE review r8 — Ravi, 2026-12-15
type: PDF-ASSEMBLE v7
Convergence round (r-821): r7 accepted v6; v6->v7 is the r-861 cycle fix (n-1924): ready_when/inputs drop the downstream UNIT-SCORE dependency, page-1 score/changes/gaps come from `python3 plans/context/pdfscore.py <unit_num>` run in-step (score/raw/label verbatim, null score copied as pending, exact JSON pasted into the record under score_source: for reviewer sampling), unit_num added to instance_fill, trailer v7. Re-checked that change plus regression of every v7 deliverable; planted inputs in ~/workspace/scratch/manifesto1900/wE/ (3-page PDFs, expected_pages 3, segments.json seg-a/sc-a + seg-b/sc-b, instance TEST-1), checks run verbatim from ~/workspace/section-zero/polish with placeholders substituted. Claim PDF-ASSEMBLE.review.v7.lock held by manifesto stream.

## Prior lines vs v7
r7 accept lines (scene_lines --expect-ids-from, segment_coverage bound to segments_file): still in v7 unchanged; regression planted runs below, no regression.
r-861 cycle: FIXED — planted grep "UNIT-SCORE instance DONE" on v7 exit 1 (dependency gone from ready_when/inputs; UNIT-SCORE and PDF-FINAL100 named only as downstream, either edge cycles), grep "pdfscore.py <unit_num>" exit 0, `pdfscore.py 6` exit 0 prints JSON, `pdfscore.py --test` exit 0 PDFSCORE-TEST PASS; null-score first assembly is copied as pending, never invented.

step 1: Claim via jobs.py claim, claimed_by/at commit before work, mint refuses target_files missing any deliverable/note path and STOPs on segment_ids not equal to segments_file ids or missing/duplicate scene ids — runnable, unchanged from v6.
step 2: Assemble in segment_ids story order, page 1 score/changes/gaps copied verbatim from in-step pdfscore JSON (null = pending, exact JSON under score_source: in the record for reviewer sampling), expected_pages from pages_files panel_ids and panels_per_page (STOP if missing), emit one `scene: <scene_id>` line per segment from segments_file (scene_id else id), record pdf_sha + exact segment_ids line — the cycle producer is replaced by a runnable in-step source.
step 3: Seal final commit, `git show FETCH_HEAD:<path> | cmp - <path>` readback per target file, submit note with instance/result lines — runnable, unchanged.

deliverable 1: pdf assembled --pages 3 --require-page1 score,changes,gaps — planted-fail: good.pdf exit 0 PASS, --pages 4 exit 1 (page count 3 != expected 4), hello-only page 1 exit 1 (missing score/changes/gaps markers).
deliverable 2: sha_record record-sha-full pdf_sha — planted-fail: real sha256 of good.pdf exit 0, all-zero 64-hex exit 3 REFUSED mismatch, 12-char prefix exit 3 REFUSED not full 64-hex.
deliverable 3: segment_coverage grep exact line + jq against segments_file — planted-fail: exact ["seg-a", "seg-b"] exit 0; wrong ids seg-x/seg-y exit 1; duplicate seg-a/seg-a exit 1; reordered seg-b/seg-a exit 1; missing ["seg-a"] exit 1; empty [] exit 1.
deliverable 4: scene_lines scene-lines --expect-ids-from segments_file — planted-fail: good exit 0; banana/potato exit 1; wrong order sc-b/sc-a exit 1; line-less exit 1; duplicate sc-a/sc-a exit 1; short one line exit 1; segments file with seg-a missing scene_id (fallback id seg-a) exit 1, proving scene_id-else-id is re-read.
deliverable 5: hq_note container_checks note --keys result — planted-fail: note with instance TEST-1 + result exit 0, empty note exit 1, instance-only note exit 1 (no non-empty result line).

standards: transcript T1; visual V5 (lettering/comic style), V7 (panels_per_page, STOP if missing); T1/V5/V7 exist in plans/context/STANDARDS.draft.json.
deps: PDF-SEG-IMAGE (segment pages, panel_count source), PDF-SEGMENT (segments.json order + scene ids); page-1 values from pdfscore.py in-step, no downstream score/stamp type is a dependency; consumers PDF-LEGIBILITY, PDF-FINAL100, UNIT-JSON; all exist in ASSIGNMENT.md.

## Four lenses
category: atomic builder, pdf/production, 8 min bucket 10 kill 20 — fits.
video-agnostic: clean — no video names or numbers; unit_num, ids, counts and page math arrive from the instance fill, named producers and standards.
compartment: unit is right; scene list is unit-level metadata in the PDF text layer, score_source sits in the unit record file.
information flow: transcript->PDF; both id lists re-read from producer segments.json at check time, page-1 values flow from the single pdfscore source in-step instead of a downstream record, so the assembly edge no longer cycles.

The r-861 cycle is fixed (planted greps and pdfscore runs above), r7 lines hold, no regression across 5 deliverables.
verdict: accept
