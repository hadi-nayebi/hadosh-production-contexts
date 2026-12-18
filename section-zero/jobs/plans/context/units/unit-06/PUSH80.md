# Unit 6 push80 (2026-12-17 22:45 EST) — maker notes, no self-score

PDF: unit-06-push80-20261217.pdf sha256 4ae41bbf41f8e40487461e2d9bc33938e934e878e88df45ce9a72c1c87524930 · 4 pages (cover + 3 panel pages, 2x2 grid V7) · font PatrickHand-Regular embedded subset (lettering also Kalam Bold keywords per LETTERING_STANDARD, raster).

## Chain path (what was run / reused)
- PDF-SEGMENT: REUSED plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json sha 5de07abba0c9ffb25bc07c6baff56ad0168dc3be245a9e3721dc21b819ac8b9d (S1–S4, P1–P10).
- PDF-SEG-CONTEXT / PDF-SEG-DRAFT: REUSED via sealed balloons + axis_labels in the SEG-IMAGE pages files below (draft words verbatim, bold only).
  - PDF-SEG-IMAGE-U6S1-ravi-R4-R/pages.json sha ed814db99bc669115d96edb75eaeadd0baba6226cfd4788ce2c4537e27142549
  - PDF-SEG-IMAGE-U6S2-ravi-PROD/pages.json sha 28af2b291ad95756a6451941b69372e4aa00e2b7a5920ed1aa3153754b845ec4
  - PDF-SEG-IMAGE-U6S3-ravi-PROD/pages.json sha e7a1eed5d1f0c20053c4ce8fdd5d03a0873b12e0fef952a06ef8e9ce391bf323
  - PDF-SEG-IMAGE-U6S4-ravi-PROD/pages.json sha c119e05275a3bd800389264c0a35d104191c013b7543774ffee43ff836e55282
- PDF-PANEL-IMAGE: RE-RUN on all 10 panels P1–P10 (REG6 panels were the dark-cinematic typed-caption kind). Images generated 22:35 EST BEFORE the 429 stop (10 calls + 1 redo of P7 = 11 calls total; none after the stop). Stable prompt = PDF_IMAGE_PROMPT.md with a no-text variant (labels overlaid later). Prompts + provenance: push80-chain/PANEL-IMAGE/P*.prompt.txt, P*.provenance.txt (prompt_sha, image_sha).
- PDF-SEG-IMAGE: RE-RUN on all 4 segments: push80-chain/SEG-IMAGE/S*.pages.json + P*-lettered.png. Balloons = hand-lettering (unit-01/lettering.py, LETTERING_STANDARD), ≤2 per panel, verbatim draft text. P5 axis_labels lettered as numbered reel plates 1/2/3 + tags 'price / how much a boat can carry / the time people spend on board'.
- PDF-ASSEMBLE: RE-RUN (local assembler push80 assemble.py, not build_unit_pdf.py, because that entry renders typed captions under images — the style the brief bans). Checks run: pdf_checks.py assembled --pages 4 --require-page1 score,changes,gaps --refuse-maker-score PASS; scene-lines --expect-ids-from segments.json PASS; pdffonts = only PatrickHand-Regular emb+sub.
- PDF-LEGIBILITY: NOT run (reader must be non-maker). Self-measure: balloon main 42 px @300 dpi ≈ 10 pt, function words floor 10 pt, keywords ≈11.5 pt (V43 floor 9).

## Transcript: TRANSCRIPT_LOCKED.md sha 5783715db413350847da8eeece6cef517bfca7c0571b04a514ea5fba8b44a232; all 10 beats B057–B065 incl. B059.1 present in order.

## Self-critique per page
- p1 cover: slot machine (front-facing, grey, 3 reels, lever) big; title + withheld markers + scene lines. Fine; reels spinning blur.
- p2 P1–P4: P1 boats small, cutter/houseboat pair readable; P2 strong; P3 property cards — balloon 2 partly covers the clock/coin cards; P4 slot spin good.
- p3 P5–P8: P5 slot landed with 1/2/3 + tags (labels are overlay, not raised words on reels — Hadi wanted words on the reels); P6 clusters clear; P7 orange step joins blue tip, houseboat; P8 houseboat reads as a motor cruiser, arrows ok.
- p4 P9–P10: only 2 panels, centred; P9 house/boat/houseboat directions clear; P10 cluster of houses, arrow thick/tapered (not thin-shaft rule).

Changed vs REG6: every panel image replaced; typed captions replaced by hand-lettered balloons over panels; dark-navy comic page; same segments/beats/draft words.

## Fix pass 2026-12-17 ~22:52 EST (after non-maker 58/100) — no new images
- Backup of previous: unit-06-push80-v1-20261217.pdf (sha 4ae41bbf…4930), old pages in push80-pages-v1/.
- Assembler: ~/workspace/scratch/push80/u6/assemble_v2.py. New PDF sha ef5562548a4321b8d703bf7880a1df70a9c4c0d12688cccf7fb989607ae730d0, 4 pages.
- p1: all metadata text removed; cream title card "Section Zero / Unit 6 / A different three" in PatrickHand balloons + tight crop of the P5 vector fan (no slot machine, so no duplicate of P4).
- Re-flow: p2 P1–P4 (2x2), p3 P5 big + P6, P7, p4 P8, P9 + P10 big. Panel ID tags and "segments" line removed.
- P5 (SEG-IMAGE fix): balloons re-lettered verbatim, legend row dropped, the three property words from S2.pages.json axis_labels lettered on three cream reel faces (price / how much a boat can carry / the time people spend on board), ≥40 px @300 dpi ≈ 9.6 pt.
- Page background warm cream (247,241,226) with dark ink frames, like approved U4; header "Section Zero · Unit 6" + page n/4.
- Not done: P3 balloon still overlaps the clock/coin cards (no clear area without moving into other cards).
