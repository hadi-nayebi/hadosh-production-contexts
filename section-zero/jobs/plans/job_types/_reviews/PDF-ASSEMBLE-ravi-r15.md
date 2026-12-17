# PDF-ASSEMBLE review r15 — Ravi, 2026-12-17
type: PDF-ASSEMBLE v15
Canonical review of v15 (r14 reviewed v14; v15 is the ENGFIX2-1528 blindness bump: page-1 score/changes/gaps values withheld, deliverable 1 gains --refuse-maker-score). Claim PDF-ASSEMBLE.review.v15.lock held by ravi stream backlog-w6 (A-447). Plants in ~/workspace/scratch/backlog/w6/plants.py (output plants.out), checker copies in ~/workspace/scratch/backlog/w6/checkers/, two-segment fixture (seg1/s1, seg2/s2, one panel each) with every deliverable check run honest and planted-fail; pdf_checks.py --selftest PASS 112/112 exit 0 in scratch. Producer form read in core/pdf/build_unit_pdf.py COVER_LINES: the three withheld cover lines exactly as step 2 names them.

step 1: Claim via jobs.py before work, concrete panel_map_file pre-created as the null map with JSON-pointer target_paths, mint STOPs on duplicate segment_ids, on segment order or scene ids diverging from segments_file, and on an empty or mis-hashing score pin — runnable, unchanged since r14.
step 2: Assemble in segment_ids story order with page-1 score/changes/gaps markers carrying withheld values only, the pinned score_source_json written verbatim into the record, scene lines read from segments_file, panel map emitted by the deliverable-5 recompute, captions in the minted caption_font embedded subset — runnable; the withheld cover is the producer's COVER_LINES form, and the refusal pattern set in done-check matches the enumerated score/raw/label/held/cap/N-over-100 forms the v14 cover actually rendered.
step 3: Seal the final commit, FETCH_HEAD readback per target file, submit note carrying instance and result lines — runnable, unchanged.

deliverable 1: assembled --pages --require-page1 score,changes,gaps --refuse-maker-score — planted-fail: withheld-cover fixture exit 0 PASS; leak fixture rendering score: 66.0 raw: 66.0 label: held<=79 cap 79 exit 1 naming page 1 maker score, and the real v14 REG5 seal unit-10.pdf copied to scratch exit 1 under the v15 flag naming its rendered score/raw/label/cap values; --pages 99 exit 1 page count 2 != expected 99.
deliverable 2: sha_record record-sha-full pdf_sha — planted-fail: honest record exit 0 OK pdf_sha full sha matches; record file substituted as the pdf exit 3 REFUSED sha mismatch.
deliverable 3: segment_coverage exact segment_ids line plus segments jq plus pages_files recompute — planted-fail: honest two-segment fixture exit 0 printing true; panel_count 999 substituted exit 1.
deliverable 4: scene_lines --expect-ids-from segments_file — planted-fail: honest scene s1/s2 fixture exit 0 PASS; scene banana/potato at the right count exit 1 ids unequal to segment scene ids.
deliverable 5: panel_map recompute --map-name panel_map.json --record — planted-fail: --emit from the null map exit 0, emitted map rechecked exit 0 PASS; p1 hash hand-written to zeroes exit 1 content hash != recomputed from segments+pages.
deliverable 6: hq_note container_checks note --keys result — planted-fail: honest submit note exit 0 note: PASS; same note name under the wrong lead inbox exit 1 FINDING note missing or empty.
deliverable 7: score_source exact-line hash against the mint pin plus unit field — planted-fail: honest record line exit 0; zeroed pin sha exit 1; pinned JSON unit checked against unit 8 exit 1.
deliverable 8: caption_font pdffonts exact font set with emb/sub — planted-fail: fixture PDF exit 1 printing ['Helvetica'] emb-sub False against pin Helvetica (unembedded base-14 refused) and exit 1 against pin PatrickHand-Regular (wrong font refused); the real REG5 seal copied to scratch exit 0 printing ['PatrickHand-Regular'] emb-sub True against its minted pin.

standards: transcript T2, T3; visual V5 (lettering), V7 (panels_per_page), V44 (caption_font PatrickHand-Regular, embedded subset) — v15 changes no standard value; blindness withholds the score from the PDF while the record keeps the pin.
deps: PDF-SEGMENT (segments.json order and scene ids producer), PDF-SEG-IMAGE (pages files with panel_ids/panel_count/image_sha producer); consumers PDF-LEGIBILITY and PDF-FINAL100 read the record pdf_sha pin.

## Four lenses
category: atomic builder, pdf/production, 8 min bucket 10 kill 20 — fits.
video-agnostic: clean — unit, score JSON, segment ids and caption_font arrive from mint fill, producers and standards; the withheld cover text names no unit or score.
compartment: unit; the score value now lives only in the record compartment, the PDF carries markers without values, panel map and record bind to the same PDF bytes.
information flow: transcript->PDF; score pin, font pin and scene ids cross the mint edge gated, and v15 closes the return leak where the assembled PDF handed the maker score to the blind fresh check.

r14-1 still open and owner-unassessed, re-planted on v15: front matter graduated_version is still 12 while the star ledger graduated this type at v14 (r14 problem 1, ask A-289; manifesto 2026-12-17 16:00 still records check_types 1 defect on exactly this mark), so the type file understates its graduated version by two bumps and no resp14 has assessed it. No new problem line is added for the same defect; the owner assessment of r14-1 is what this round waits on. Planted: grep -n '^graduated_version:' on the v15 type exit 0 printing graduated_version: 12.

verdict: problems
