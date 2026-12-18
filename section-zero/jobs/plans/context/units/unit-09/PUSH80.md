# Unit 9 push80 (2026-12-17 22:42 EST)
PDF: unit-09-push80-20261217.pdf sha256 3e2d867f758f241a287fdddbb3a5ad9fa539fccae59602c83aed0b8b96118588 (4 pages: cover + 3 pages of 4 panels, 12 panels P1–P12, segments S1–S5)
Built by: the graduated assembler plans/core/pdf/build_unit_pdf.py (build_unit_pdf.build + resolve_inputs, same code PDF-ASSEMBLE-U9-ravi-REG6 used), fills from PDF-ASSEMBLE-U9-ravi-REG6.md (score pin, caption_font PatrickHand-Regular), segments_file PDF-SEGMENT-U9-ravi-R6/segments.json (reused, unchanged).
Checks run: pdf_checks.py assembled --pages 4 --require-page1 score,changes,gaps --refuse-maker-score = PASS; scene-lines vs segments.json = PASS; pdffonts = one font PatrickHand-Regular embedded+subset. Cover carries withheld markers only, no maker score. PDF-LEGIBILITY not run as a full instance (needs a minted instance with chain_makers/rule fills) — owed.

## What changed vs REG6 (sha 77d63727fa60b4c48159781d233e9c84468975e07dbe678017e246212c251b71)
- PANEL-IMAGE: all 12 panel images replaced. REG6 panels were mixed styles (P2 watercolour, P5/P7 bokeh, P8/P10/P12 stock-photo 3D with paper cards and calculators) and did not show the beat. New panels = 15 images generated 22:35 (before the 429 stop) with each REG/v3 storyboard panel (context/units/unit-09/panels_v3/pNN.jpg) as layout reference and the unit's PROMPTS.md descriptions + one stable computer-space comic style suffix; 12 mapped onto the segment panels (P1←v3 p01, P2←p03, P3←p04, P4←p05, P5←p06, P6←p07, P7←p08, P8←p09, P9←p11, P10←p12, P11←p13, P12←p15). Sources, shas, prompts: push80-chain/provenance.json. Unused generations (v3 p02, p10, p14) in ~/workspace/scratch/push80/u9/gen/.
- SEG-IMAGE: pages.json re-emitted per segment (push80-chain/pages-S1..S5.json) with the new image shas; lettering restored to the FULL locked transcript per beat (REG6 dropped text: B086.2 "A model learns them from translations: books, laws, websites, subtitles", B086.3 algebra + training sentences, B086.4 "text calculators", B086.5 "In fact", B086.6 "Every relationship we add pins the directions down a little more"). P5 silent (B085.1).
- ASSEMBLE: rebuilt through build_unit_pdf.py; record in push80-chain/record.txt.

## Self-critique per page (maker; non-maker scores later)
- p1 cover: assembler's withheld-marker cover, plain text; no title art (assembler format).
- p2 P1–P4: clean, consistent glowing-arrow look; boat reads; P2 is the two-beam carry (v3 p03) so the "travel down to the average" half is implied, not shown.
- p3 P5–P8: P6 boats at every tip read well; P7 wide reveal strong; P8 sentence streams read as arcs of light.
- p4 P9–P12: P9 settled-threads image (tightening shown, wobble 'before' not shown); P10 calculator frame + chat bubble good; P11 blank paper (no title on it); P12 push toward English cluster good.
- Whole: captions are typed under panels (assembler layout), not balloons on the art like U1–U5 — this is the gap to 80.
