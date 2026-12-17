# PDF-ASSEMBLE review r14 — Ravi, 2026-12-17
type: PDF-ASSEMBLE v14
Canonical review of v14 (r13 reviewed v12; v13 fixed r13-2/r13-3 in the type, v14 fixed the A-214 stale caption-font default). Claim PDF-ASSEMBLE.review.v14.lock held by ravi stream manifesto (takeover of expired ravi/tldr-0227 lock). Plants in ~/workspace/scratch/manifesto0700/plants.py: every deliverable check verbatim with placeholders substituted from the sealed PDF-ASSEMBLE-U10-ravi-REG5 instance (v14, DONE), run from ~/workspace/section-zero/polish, plus one planted-fail per deliverable and the r13 font plants in ~/workspace/scratch/main1318/.

r13-1: verified fixed — jobs.py mint refuses a caption_font differing from an existing same type+unit+round pin (core/jobs/jobs.py:655) and a non-canonical pin form (:645); live REG5 pair PDF-ASSEMBLE-U10-ravi-REG5 and PDF-ASSEMBLE-U10-noema-REG5 both pin caption_font PatrickHand-Regular with identical score_source_sha256 | planted: grep -H '^caption_font:' plans/job_instances/PDF-ASSEMBLE-U10-*-REG5.md exit 0 printing PatrickHand-Regular on both sides
r13-2: verified fixed — deliverable 8 now requires emb yes sub yes on every pdffonts row; unembedded Helvetica plant refuses (deliverable 8 below) | planted: python3 ~/workspace/scratch/manifesto0700/plants.py exit 0 printing caption helv.pdf Helvetica exit 1 emb-sub False
r13-3: verified fixed — deliverable 8 compares the sorted set of font names, so duplicate subset objects of one font dedupe to a single entry in the check output; canonical pin form gated at mint (r13-1 line) | planted: python3 ~/workspace/scratch/manifesto0700/plants.py exit 0 printing caption helv-twice.pdf Helvetica exit 1 with the deduped single-entry font list ['Helvetica']
A-214: verified fixed in v14 — body line 65 now reads default PatrickHand-Regular (V44 standards caption_font); grep -c "default DejaVuSans" on the type exit 1 printing 0, and the only remaining DejaVuSans mention is the historical v11 divergence note, not a default.

step 1: Claim via jobs.py, concrete panel_map_file pre-created as null map with JSON-pointer target_paths, mint STOPs on duplicate segment_ids and on segment order or scene ids diverging from segments_file — runnable, unchanged since r13.
step 2: Assemble in segment_ids story order, page 1 values verbatim from the mint-pinned score_source_json, scene lines read from segments_file, panel map emitted by the deliverable-5 check, typed captions in the minted caption_font embedded subset with no other font, default now PatrickHand-Regular per V44 — runnable; the graduated_version front-matter mark lags the ledger (problem 1).
step 3: Seal final commit, FETCH_HEAD readback per target file, submit note carries instance and result lines — runnable, unchanged.

deliverable 1: pdf assembled --pages --require-page1 score,changes,gaps — planted-fail: U10-ravi-REG5 seal exit 0 PASS; --pages 99 exit 1 printing page count 8 != expected 99.
deliverable 2: sha_record record-sha-full pdf_sha — planted-fail: U10-ravi-REG5 record exit 0 printing OK pdf_sha full sha matches; record file substituted as the pdf exit 3 REFUSED sha mismatch.
deliverable 3: segment_coverage exact segment_ids line + segments_file jq + pages_files recompute — planted-fail: U10-ravi-REG5 seal exit 0 printing true; panel_count 999 exit 1.
deliverable 4: scene_lines --expect-ids-from segments_file — planted-fail: U10-ravi-REG5 seal exit 0 PASS; U9-ravi-REG5 PDF against U10 segments exit 1 printing 5 scene lines, expected 6, ids unequal.
deliverable 5: panel_map recompute --map-name panel_map.json --record — planted-fail: U10-ravi-REG5 seal exit 0 PASS; record.txt substituted as the map exit 1 printing map filename record.txt != panel_map.json.
deliverable 6: hq_note container_checks --keys result — planted-fail: U10-ravi-REG5 submit note exit 0 printing note: PASS; lead_inbox switched to inbox_noema exit 1 FINDING note missing.
deliverable 7: score_source exact-line hash vs mint pin + unit field — planted-fail: U10-ravi-REG5 record exit 0, record line hashes to the pinned score_source_sha256; zeroed pin sha exit 1.
deliverable 8: caption_font pdffonts exact font set with emb/sub — planted-fail: U10-ravi-REG5 exit 0 printing ['PatrickHand-Regular'] emb-sub True; pin DejaVuSans against the same PDF exit 1; unembedded single Helvetica against pin Helvetica exit 1 printing emb-sub False; Helvetica+Times-Roman against pin Helvetica exit 1; duplicate Helvetica objects dedupe to ['Helvetica'] and refuse on emb-sub, exit 1.

standards: transcript T2, T3; visual V5 (lettering), V7 (panels_per_page), V44 (caption_font PatrickHand-Regular, embedded subset, default sans never the lettering font) — v14 body default and the REG5 pins both match V44.
deps: PDF-SEGMENT (segments.json order and scene ids producer), PDF-SEG-IMAGE (pages files with panel_ids/panel_count/image_sha producer); consumers PDF-LEGIBILITY and PDF-FINAL100 read the record pdf_sha pin.

## Four lenses
category: atomic builder, pdf/production, 8 min bucket 10 kill 20 — fits.
video-agnostic: clean — unit, score JSON, segment ids and caption_font arrive from mint fill, producers and standards; PatrickHand-Regular enters as the V44 standards value, not a video value baked into the steps.
compartment: unit; caption_font is unit-level typography pinned in the instance fill, panel map and record bind to the same PDF bytes.
information flow: transcript->PDF; score pin, font pin and scene ids all cross the mint edge gated, none re-derived ambiently in-step.

problem: (1) front matter graduated_version 12 lags the star ledger, which graduated PDF-ASSEMBLE at v14 (last star round REG5 DONE at v14 on both sides), so check_types reports its sole defect on this type and any reader trusting the mark understates the graduated version by two bumps (ask A-289) | planted: cd plans/job_types && python3 check_types.py exit 1 printing DEFECT pdf/PDF-ASSEMBLE.md: graduated_version 12 != star-ledger graduated version 14 for PDF-ASSEMBLE, 1 defects total

verdict: problems
