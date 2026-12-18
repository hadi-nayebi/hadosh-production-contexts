# PDF-ASSEMBLE review r16 — Ravi, 2026-12-18
type: PDF-ASSEMBLE v16
Canonical review of v16 (r15 reviewed v15; v16 carries style_examples and, since the 2026-12-18 12:04 owner fix, graduated_version: 16 — r14-1/r15's open mark is closed, verified by grep exit 0 printing version: 16 and graduated_version: 16). Claim PDF-ASSEMBLE.review.v16.lock held by ravi stream manifesto1500. Plants rerun 2026-12-18 ~15:08 EST in ~/workspace/scratch/manifesto1500/plants.py (output plants.out) against the current plans/core/jobs checkers in place, two-segment fixture (seg1/s1, seg2/s2, one panel each), every deliverable check run honest and planted-fail.

step 1: Claim via jobs.py before work, concrete panel_map_file pre-created as the null map with JSON-pointer target_paths, mint STOPs on duplicate segment_ids, on segment order or scene ids diverging from segments_file, and on an empty or mis-hashing score pin — runnable, unchanged since r15.
step 2: Assemble in segment_ids story order with page-1 score/changes/gaps markers carrying withheld values only, the pinned score_source_json written verbatim into the record, scene lines read from segments_file, panel map emitted by the deliverable-5 recompute, captions in the minted caption_font embedded subset — runnable; plants rerun today reproduce r15's honest and planted exits on the current checkers.
step 3: Seal the final commit, FETCH_HEAD readback per target file, submit note carrying instance and result lines — runnable, unchanged.

deliverable 1: assembled --pages --require-page1 score,changes,gaps --refuse-maker-score — planted-fail: withheld-cover fixture exit 0 PASS; leak fixture rendering score: 66.0 raw: 66.0 label: held<=79 cap 79 exit 1 naming page 1 maker score; --pages 99 exit 1 page count 2 != expected 99.
deliverable 2: sha_record record-sha-full pdf_sha — planted-fail: honest record exit 0 OK pdf_sha full sha matches; record file substituted as the pdf exit 3 REFUSED sha mismatch.
deliverable 3: segment_coverage exact segment_ids line plus segments jq plus pages_files recompute — planted-fail: honest two-segment fixture exit 0 printing true; panel_count 999 substituted exit 1.
deliverable 4: scene_lines --expect-ids-from segments_file — planted-fail: honest scene s1/s2 fixture exit 0 PASS; scene banana/potato at the right count exit 1 ids unequal to segment scene ids.
deliverable 5: panel_map recompute --map-name panel_map.json --record — planted-fail: --emit from the null map exit 0, emitted map rechecked exit 0 PASS; p1 hash hand-written to zeroes exit 1 content hash != recomputed from segments+pages.
deliverable 6: hq_note container_checks note --keys result — planted-fail: honest submit note exit 0 note: PASS; same note name under the wrong lead inbox exit 1 FINDING note missing or empty.
deliverable 7: score_source exact-line hash against the mint pin plus unit field — planted-fail: honest record line exit 0; zeroed pin sha exit 1; pinned JSON unit checked against unit 8 exit 1.
deliverable 8: caption_font pdffonts exact font set with emb/sub — planted-fail: fixture PDF exit 1 printing ['Helvetica'] emb-sub False against pin Helvetica (unembedded base-14 refused) and exit 1 against pin PatrickHand-Regular (wrong font refused).

standards: transcript T2, T3; visual V5 (lettering), V7 (panels_per_page), V44 (caption_font PatrickHand-Regular, embedded subset) — v16 changes no standard value; blindness withholds the score from the PDF while the record keeps the pin.
deps: PDF-SEGMENT (segments.json order and scene ids producer), PDF-SEG-IMAGE (pages files with panel_ids/panel_count/image_sha producer); consumers PDF-LEGIBILITY and PDF-FINAL100 read the record pdf_sha pin.

## Four lenses
category: atomic builder, pdf/production, 8 min bucket 10 kill 20 — fits.
video-agnostic: clean — unit, score JSON, segment ids and caption_font arrive from mint fill, producers and standards; the withheld cover text names no unit or score.
compartment: unit; the score value lives only in the record compartment, the PDF carries markers without values, panel map and record bind to the same PDF bytes.
information flow: transcript->PDF; score pin, font pin and scene ids cross the mint edge gated, and the withheld cover keeps the maker score from the blind fresh check.

problem: (1) step 5 report trailer still names Job-Type:PDF-ASSEMBLE@v15 while the type is v16, so a worker following the type stamps the wrong version into git and version-keyed readers (star ledger, census) misattribute the seal | planted: grep -n 'Job-Type:PDF-ASSEMBLE@v15' job_types/pdf/PDF-ASSEMBLE.md exit 0

verdict: problems
