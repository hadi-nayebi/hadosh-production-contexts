# PDF-ASSEMBLE review r9 — Ravi, 2026-12-15
type: PDF-ASSEMBLE v8
Convergence round (r-821): r8 accepted v7 (verified: r8 header names v7, the r-861 cycle fix); v7->v8 is the PDF-SEG-IMAGE r7-3 edge fix (n-1948, owner resp in PDF-SEG-IMAGE-noema-resp7.md; no separate ASSEMBLE resp file exists): pages_files added to instance_fill, step 2 copies it at mint in segment_ids order from the depends_on PDF-SEG-IMAGE instances, and deliverable 3 segment_coverage now recomputes segment order and the panel_count sum from the sealed pages files instead of trusting the minted number. Re-checked that change plus regression of every v8 deliverable; planted inputs in ~/workspace/scratch/tldr2111b/ (3-page PDFs, expected_pages 3, segments.json seg-a/sc-a + seg-b/sc-b, pages-a panel_count 2 + pages-b panel_count 1, panel_count fill 3, instance TEST-1), checks run verbatim from ~/workspace/section-zero/polish with placeholders substituted. Claim PDF-ASSEMBLE.review.v8.lock held by stream tldr2111b.

## Prior lines vs v8
r8 accept lines (r-861 cycle: no downstream UNIT-SCORE dependency, page-1 values from in-step pdfscore.py; scene_lines --expect-ids-from; segment_coverage bound to segments_file): still in v8 unchanged — planted grep "UNIT-SCORE instance DONE" on v8 exit 1, `pdfscore.py 6` exit 0 prints JSON; regression planted runs below, no regression.
SEG-IMAGE r7-3 edge: FIXED — producer PDF-SEG-IMAGE v7 page_count deliverable binds segment/panel_ids/panel_count in its pages file, and v8 deliverable 3 reads exactly those three keys from each pages_files entry: honest pages exit 0; swapped pages order exit 1; miscount (panel_count 2 over 1 panel_id) exit 1; wrong segment seg-x exit 1; panel_count fill 4 against recomputed sum 3 exit 1; one pages file for two segments exit 1; empty pages_files exit 1. The miscount that flowed into assembly on prose at v7 now refuses at the check.

step 1: Claim via jobs.py claim, claimed_by/at commit before work, mint refuses target_files missing any deliverable/note path and STOPs on segment_ids not equal to segments_file ids or missing/duplicate scene ids — runnable, unchanged from v7.
step 2: Assemble in segment_ids story order, page 1 score/changes/gaps copied verbatim from in-step pdfscore JSON (null = pending, exact JSON under score_source: in the record), expected_pages from pages_files panel_ids summed across the sealed pages files and panels_per_page (STOP if missing), emit one `scene: <scene_id>` line per segment from segments_file (scene_id else id), record pdf_sha + exact segment_ids line — panel_count is now recomputed from producer bytes, never an unnamed minted number.
step 3: Seal final commit, `git show FETCH_HEAD:<path> | cmp - <path>` readback per target file, submit note with instance/result lines — runnable, unchanged.

deliverable 1: pdf assembled --pages 3 --require-page1 score,changes,gaps — planted-fail: good.pdf exit 0 PASS, --pages 4 exit 1 (page count 3 != expected 4), hello-only page 1 exit 1 (missing score/changes/gaps markers).
deliverable 2: sha_record record-sha-full pdf_sha — planted-fail: real sha256 of good.pdf exit 0, all-zero 64-hex exit 3 REFUSED mismatch.
deliverable 3: segment_coverage exact segment_ids line + jq against segments_file + python recompute over pages_files — planted-fail: honest pages-a/pages-b sum 3 exit 0; swapped pages order exit 1; pages-b miscount panel_count 2 over one panel_id exit 1; pages-b segment seg-x exit 1; panel_count fill 4 vs sum 3 exit 1; single pages file for two segments exit 1; empty pages_files exit 1.
deliverable 4: scene_lines scene-lines --expect-ids-from segments_file — planted-fail: good exit 0; banana/potato ids at the right count exit 1.
deliverable 5: hq_note container_checks note --keys result — planted-fail: note with instance TEST-1 + result exit 0, empty note exit 1.

standards: transcript T1; visual V5 (lettering/comic style), V7 (panels_per_page, STOP if missing); T1/V5/V7 exist in plans/context/STANDARDS.draft.json.
deps: PDF-SEG-IMAGE (sealed pages files carrying segment/panel_ids/panel_count, the v8 sum source), PDF-SEGMENT (segments.json order + scene ids); page-1 values from pdfscore.py in-step, no downstream score/stamp type is a dependency; consumers PDF-LEGIBILITY, PDF-FINAL100, UNIT-JSON; all exist in ASSIGNMENT.md.

## Four lenses
category: atomic builder, pdf/production, 8 min bucket 10 kill 20 — fits.
video-agnostic: clean — no video names or numbers; unit_num, ids, counts and page math arrive from the instance fill, named producers and standards.
compartment: unit is right; pages_files are unit-level pointers to segment producer outputs, the scene list is unit metadata in the PDF text layer.
information flow: transcript->PDF; both id lists and now the panel_count sum are re-read from producer files (segments.json, sealed pages files) at check time, so no minted count crosses the edge on trust.

The r7-3 pages edge is fixed (planted runs above), r8 lines hold, no regression across 5 deliverables.
verdict: accept
