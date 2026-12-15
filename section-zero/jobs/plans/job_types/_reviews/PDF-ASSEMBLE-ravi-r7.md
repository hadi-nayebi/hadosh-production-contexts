# PDF-ASSEMBLE review r7 — Ravi, 2026-12-15
type: PDF-ASSEMBLE v6
Convergence round (r-821): re-check r6 change lines + regression of every v6 deliverable. Lock claimed by ravi stream rev-1; planted inputs in ~/workspace/scratch/revpile/PDF-ASSEMBLE/ (3-page PDFs, expected_pages 3, segments.json seg-a/sc-a + seg-b/sc-b, instance TEST-1), checks run verbatim from ~/workspace/section-zero/polish with placeholders substituted.

## Prior change lines vs v6
r6 change 1 scene_lines --expect-ids-from: DONE — deliverable 4 is now `pdf_checks.py scene-lines <pdf_file> --expect-ids-from <segments_file>`; planted banana/potato exit 1, wrong order sc-b/sc-a exit 1 (both passed v5 exit 0), good exit 0; step 2, output, review_method and done-check updated to the id-bound form.
r6 change 2 segment_coverage bound to producer: DONE — check adds `jq -e --argjson ids '<segment_ids>' '(((.segments // .) | map(.id)) == $ids and ($ids|length)>0)' <segments_file>`; planted unique wrong-id fill ["seg-x", "seg-y"] with matching record now exit 1 (passed v5 exit 0), exact ["seg-a", "seg-b"] exit 0.

step 1: Claim via jobs.py claim, claimed_by/at commit before work, mint refuses target_files missing any deliverable/note path; start section adds mint STOP on segment_ids not equal to segments_file ids and on missing/duplicate scene ids — runnable, matches the new checks.
step 2: Assemble in segment_ids story order, page 1 score/changes/gaps copied from UNIT-SCORE record, expected_pages from pages_files panel_ids and panels_per_page (STOP if missing), emit one `scene: <scene_id>` line per segment from segments_file (scene_id else id), record pdf_sha + exact segment_ids line — every emitted value now has a deterministic check.
step 3: Seal final commit, `git show FETCH_HEAD:<path> | cmp - <path>` readback per target file, submit note with instance/result lines — runnable.

deliverable 1: pdf assembled --pages 3 --require-page1 score,changes,gaps — planted-fail: good.pdf exit 0 PASS, --pages 4 exit 1 (page count 3 != expected 4), hello-only page 1 exit 1 (missing score/changes/gaps markers).
deliverable 2: sha_record record-sha-full pdf_sha — planted-fail: real sha256 of good.pdf exit 0, all-zero 64-hex exit 3 REFUSED mismatch, 12-char prefix exit 3 REFUSED not full 64-hex.
deliverable 3: segment_coverage grep exact line + jq against segments_file — planted-fail: exact exit 0; wrong ids seg-x/seg-y exit 1; duplicate fill seg-a/seg-a exit 1; reordered record exit 1; reordered fill+record seg-b/seg-a exit 1; missing ["seg-a"] exit 1; empty [] exit 1.
deliverable 4: scene_lines scene-lines --expect-ids-from segments_file — planted-fail: good exit 0; banana/potato exit 1; wrong order exit 1; line-less exit 1; duplicate sc-a/sc-a exit 1; short one line exit 1; good.pdf vs a segments file where seg-a has no scene_id (fallback id seg-a) exit 1, proving the scene_id-else-id rule is read.
deliverable 5: hq_note container_checks note --keys result — planted-fail: note with instance TEST-1 + result exit 0, empty note exit 1, instance-only note exit 1 (no non-empty result line).

standards: transcript T1; visual V5 (lettering/comic style), V7 (panels_per_page, STOP if missing); T1/V5/V7 exist in plans/context/STANDARDS.draft.json.
deps: PDF-SEG-IMAGE (segment pages, panel_count source), UNIT-SCORE (page 1 values), PDF-SEGMENT (segments.json order + scene ids); consumers PDF-LEGIBILITY, PDF-FINAL100, UNIT-JSON; all exist in ASSIGNMENT.md.

## Four lenses
category: atomic builder, pdf/production, 8 min bucket 10 kill 20 — fits.
video-agnostic: clean — no video names or numbers; ids, counts and page math arrive from named producers and standards.
compartment: unit is right; scene list is unit-level metadata in the PDF text layer.
information flow: transcript->PDF; both id lists (segments, scenes) are now re-read from the producer segments.json at check time instead of trusting the mint.

Both r6 change lines fixed (planted runs above, exit codes recorded), no regression across 5 deliverables.
verdict: accept
