# Unit 11 — PUSH80 (2026-12-17)

Deliverable: `plans/context/units/unit-11/unit-11-push80-20261217.pdf` (sha256 5322e1364c6f82d56c2be43ce282e80ed33b3baca3503b67a7deb0fa88364114), 5 pages A4, pages in `push80-pages/`.
Byte-identical to the chain output `plans/job_instances/PDF-ASSEMBLE-U11-ravi-PUSH80/unit-11.pdf`, built by `plans/core/pdf/build_unit_pdf.py --instance PDF-ASSEMBLE-U11-ravi-PUSH80`.

## Chain path (per CHAIN RULE 22:37)
- Reused unchanged: PDF-SEGMENT-U11-ravi-PROD (segments.json), SEG-CONTEXT / SEG-DRAFT PROD for S1–S6, PANEL-IMAGE P2–P5, P7–P13 (noema PROD), SEG-IMAGE S3, S4, S5 (noema PROD), REG6 score pin (score_source_json + sha 4cb806f8…).
- Re-run PANEL-IMAGE on P1, P6, P14 (weakest REG6 panels), with images generated 22:36 before the 429 stop (no generation after the stop):
  - P1 (B095): REG6 was a near-empty dim field → glowing exploded arrow constellation left, open space right. sha 59e0bf27…
  - P6 (B095.5): REG6 was a starfield with no equations → many tiny arrow-equations over a settling arrow map. sha 6054803…
  - P14 (B098.3): REG6 showed two app windows, not one word pointing two ways → one tagged arrow origin with two diverging directions (river bank / columned building). sha 0284647…
  - Prompts in each `PDF-PANEL-IMAGE-U11S?P?-ravi-PUSH80/P?.provenance.txt`; style ref = unit-05-APPROVED-v7.pdf p8; generator media-generation --image-gen 1344x768.
- Re-run SEG-IMAGE S1, S2, S6 (pages.json copied from the REG6 inputs, only the swapped panel's image_file/provenance/image_sha/prompt_sha changed; lettering unchanged): S1 61c24d51…, S2 d11738c5…, S6 2072f592….
- ASSEMBLE checks run on the output: assembled (5 pages, page-1 markers, no maker score) PASS; scene-lines PASS; record-sha-full PASS; panel-map (emitted) PASS; caption font = PatrickHand-Regular only, embedded and subset.
- PDF-LEGIBILITY not run: the type refuses the maker (chain_makers), so a non-maker has to run it.
- Inputs: TRANSCRIPT_LOCKED.md sha 8a4e10fe…; font context/units/unit-01/fonts/PatrickHand-Regular.ttf sha 0f173b3e….

## Self-critique (a non-maker scores this)
- p1: cover with markers and scene lines only. Fine for the chain, but it isn't a comic cover.
- p2 (P1–P4): the new P1 reads well. P2/P3 are busy collages with symbol glyphs. Captions sit under the images in a 2×2 storyboard grid with lots of white space.
- p3 (P5–P8): P6 is now on-message. P7/P8 are good.
- p4 (P9–P12): the strongest images (lake/lantern). The P12 caption runs to 5 lines.
- p5 (P13–P14): P14 is now on-message but a different look (clean 3D) from the busier collage panels.
- Weakest across the PDF: the layout. The chain's ASSEMBLE builder sets typed captions below small panels at 4 per page. The approved U1–U5 pages have full-bleed panels with hand-lettered balloons overlaid. SEG-IMAGE refuses balloons baked into the plate ("overlay baked into plate"), so the chain can't produce the approved balloon look right now. That needs a lead to change the type and builder, not a worker.
- Style mix: P1/P6/P14 are clean 3D glowing-tube images (closer to U5 approved), while the other 11 are busy collages.

## Non-chain reference
Before the chain rule I built a freestyle 7-page balloon-overlay version from 14 new images (all panels, the same clean-3D look). It is kept for comparison only, outside the deliverable path: `~/workspace/scratch/push80/u11/freestyle-v1-nonchain.pdf`. Its images are in `~/workspace/scratch/push80/u11/gen/P01..P14/`.
