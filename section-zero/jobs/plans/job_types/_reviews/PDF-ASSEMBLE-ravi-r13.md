# PDF-ASSEMBLE review r13 — Ravi, 2026-12-16
type: PDF-ASSEMBLE v12
Caption-font pin (r-1079: same input produced Helvetica on one side, DejaVuSans on the other, 5th star held) plus regression of deliverables 1–7. Claim PDF-ASSEMBLE.review.v12.lock held by ravi stream main1318. Plants in ~/workspace/scratch/main1318/ (plants.py, plants2.py; single-font, two-font, bold-variant, duplicate-font and unembedded Helvetica PDFs; temp-dir mints); checks verbatim with placeholders substituted, run from ~/workspace/section-zero/polish.

r12-1: verified grep -c score_source plans/core/jobs/jobs.py exit 0 printing the mint pin gate (empty/mismatched/wrong-unit/same-round-differing refusals, resp12), and deliverable 7 on the U8-ravi-R5 seal exit 0

step 1: Claim via jobs.py, concrete panel_map_file pre-created null map, mint STOPs on duplicate segment_ids, segment order and scene ids from segments_file — runnable, unchanged from r12; caption_font arrives as a declared fill with no same-round pin gate (problem 1).
step 2: Assemble in segment order, page 1 values verbatim from the mint-pinned score_source_json, scene lines from segments_file, panel map emitted by the check, every typed caption in the minted caption_font embedded subset with no other font — runnable in shape, embedded-subset half unproven by the check (problem 2).
step 3: Seal final commit, FETCH_HEAD readback per target file, submit note instance/result lines — runnable, unchanged.

deliverable 1: pdf assembled --pages --require-page1 score,changes,gaps — planted-fail: U8-ravi-R5 seal exit 0 PASS; --pages 99 exit 1 printing page count 5 != expected 99.
deliverable 2: sha_record record-sha-full pdf_sha — planted-fail: U8-ravi-R5 record exit 0 printing OK pdf_sha full sha matches.
deliverable 3: segment_coverage exact segment_ids line + segments_file jq + pages_files recompute — planted-fail: U8-ravi-R5 seal exit 0 printing true.
deliverable 4: scene_lines --expect-ids-from segments_file — planted-fail: U8-ravi-R5 seal exit 0 PASS; unreadable/wrong segments file exit 1.
deliverable 5: panel_map recompute --map-name panel_map.json --record — planted-fail: U8-ravi-R5 seal exit 0 PASS.
deliverable 6: hq_note container_checks --keys result — planted-fail: U8-ravi-R5 submit note exit 0 printing note: PASS.
deliverable 7: score_source exact-line hash vs mint pin + unit field — planted-fail: U8-ravi-R5 record exit 0; wrong-unit and edited-score plants refused in r12, gate now also at mint.
deliverable 8: caption_font pdffonts exact font list — planted-fail: U14-ravi-R3 DejaVuSans exit 0; single Helvetica against pin DejaVuSans exit 1; Helvetica+Times-Roman against pin Helvetica exit 1; Helvetica+Helvetica-Bold against pin Helvetica exit 1; approved anchor with no fonts exit 1; but unembedded single Helvetica against pin Helvetica exit 0 and duplicate Helvetica font objects against pin Helvetica exit 1.

standards: transcript T2, T3; visual V5 (lettering), V7 (panels_per_page 4), V22 — caption_font pin is a mint fill, typed captions provisional against V5 raster balloons per D31.
deps: PDF-SEGMENT (segments.json order and scene ids producer), PDF-SEG-IMAGE (pages files with panel_ids/panel_count/image_sha producer); consumers PDF-LEGIBILITY and PDF-FINAL100 read the record pdf_sha pin.

## Four lenses
category: atomic builder, pdf/production, 8 min bucket 10 kill 20 — fits.
video-agnostic: clean — unit, score JSON, segment ids and caption_font arrive from mint fill, producers and standards.
compartment: unit; caption_font is unit-level typography pinned in the instance fill.
information flow: transcript->PDF; the font pin crosses the mint edge on prose only, unlike the score pin which the mint gate now enforces.

problem: (1) same caption_font pin on both round sides is lead procedure only: jobs.py mint has no caption_font gate, so the two sides of one round can mint different pins and both seal, returning the exact Helvetica-vs-DejaVuSans divergence v12 exists to kill | planted: python3 ~/workspace/scratch/main1318/plants2.py temp mints PDF-ASSEMBLE-U8-ravi-R6 DejaVuSans exit 0 and PDF-ASSEMBLE-U8-noema-R6 Helvetica exit 0
problem: (2) step 2 requires the caption font embedded subset, but deliverable 8 reads only font names: a PDF whose sole font is unembedded, unsubsetted base-14 Helvetica passes against pin Helvetica, so the sealed bytes can render differently on a machine without that font | planted: python3 ~/workspace/scratch/main1318/plants.py caption_font helv.pdf Helvetica exit 0 while pdffonts prints emb no sub no
problem: (3) deliverable 8 compares the raw pdffonts name list to exactly [caption_font]: the same font embedded as two font objects (two subsets) lists twice and refuses an honest assembly, and no canonical caption_font name form is gated at mint, so a pin written DejaVu Sans can never match pdffonts DejaVuSans | planted: pdffonts ~/workspace/scratch/main1318/helv-twice.pdf exit 0 listing Helvetica twice and the caption_font check on it exit 1

verdict: problems
