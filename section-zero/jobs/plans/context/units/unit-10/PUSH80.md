# Unit 10 — PUSH80 (2026-12-17 22:41 EST)

Deliverable: unit-10-push80-20261217.pdf (8 pages), pages in push80-pages/page-01..08.png (pdftoppm -r 80).
sha256: 67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5 — byte-identical to PDF-ASSEMBLE-U10-ravi-REG6/unit-10.pdf.

## How it was made (chain rule, Hadi 22:37)
- PDF-ASSEMBLE re-run: `plans/core/pdf/build_unit_pdf.py --instance PDF-ASSEMBLE-U10-ravi-REG6` (out ~/workspace/scratch/push80/u10/chain/, build.log + record.txt there). Same inputs gave the same bytes.
- Reused unchanged: PDF-SEGMENT-U10-ravi-PROD segments.json; PDF-SEG-IMAGE-U10S1..S6-ravi-PROD pages.json; PDF-PANEL-IMAGE-U10S*P1..P25-ravi-PROD images; score pin from the REG6 record.
- Deliverable checks run on it: pdf_checks assembled --pages 8 --require-page1 score,changes,gaps --refuse-maker-score PASS; scene-lines --expect-ids-from segments.json PASS; pdffonts = only PatrickHand-Regular, embedded+subset.
- PDF-LEGIBILITY: reused PDF-LEGIBILITY-U10-ravi-R22 and -noema-R22 (both on this same sha 67757ff5…): 22/22 lettered panels pass V43, 12 pt PatrickHand, no banned fonts.
- No types re-run on panels: media-generation hit 429 rate_limited ~22:36 → hard stop on generation. So PANEL-IMAGE / SEG-IMAGE were not re-run.

## Off-chain draft set aside
An earlier freestyle 24-panel comic draft (generated 22:35–22:36 before the chain rule) is NOT the deliverable; moved to ~/workspace/scratch/push80/u10/offchain/ for reference only.

## Self-critique per page (maker; non-maker scores later)
- p1: cover is the v15 blind text-only page (score/changes/gaps withheld, scene list) — reads as bookkeeping, not a comic cover.
- p2 (P1–P4): dark cinematic plates, typed captions below; P1 has 13 arrows but they are grey/flat, boatness not visibly lit; P3 (pile of boats) fine.
- p3 (P5–P8): token wall P5 good; P8 single-halo "invention" ok.
- p4 (P9–P12): house joining is unclear (no house visible in P9); P12 ness lines ok.
- p5 (P13–P16): P14 "skyscraper" works; P13/P16 silent plates abstract.
- p6 (P17–P20): pull-back path readable; phantom origins (P20) hard to see.
- p7 (P21–P24): fan-out P21 good; P22 counter dial nice; P24 token-space field weak as "reveal".
- p8 (P25): final reveal good, lone panel on page.
Whole unit: dark cinematic + typed captions below plates, not the approved U1–U5 raster hand-lettered balloon comic. This is the gap to 80.

## What new images would fix (when generation is allowed again)
PANEL-IMAGE re-run (approved-comic style, balloons via SEG-IMAGE): P1 (boatness lighting up among 13 arrows), P9 (house line joining with its ness arrow), P10, P13, P20 (phantom origins visible), P24 (full tree-like token space reveal); then SEG-IMAGE S1/S2/S5/S6 and ASSEMBLE. Bigger fix: the whole unit restyled to the U1–U5 raster balloon look — that is a type change (SEG-IMAGE/ASSEMBLE render typed captions under plates by design), not a panel swap.

## Starting-point comparison (22:42)
- PDF-ASSEMBLE-U10-noema-REG6/unit-10.pdf is byte-identical to ravi-REG6 (sha 67757ff5…): nothing to pick between them.
- unit-10-raise10-ravi-r8.pdf (sha 922c5088…): same 25 images, captions add bracketed production notes ("[B091.1 NEW VISUAL: real 3D render, not yet in film]") — worse as a reader-facing page, so REG6 captions kept.
- Already-generated alternative: 24 comic-style panels made 22:35–22:36 (before the 429), ~/workspace/scratch/push80/u10/img/p00..p23 (sheet: gen_sheet.png). Clearer story (boat/house icons, halos, ness skyscrapers, phantom origins, tree reveal) but portrait 768x1024, one per transcript beat (24) vs the chain's 25 panels, and no PANEL-IMAGE provenance (prompts not from SEG-DRAFT briefs). Not swapped in.
