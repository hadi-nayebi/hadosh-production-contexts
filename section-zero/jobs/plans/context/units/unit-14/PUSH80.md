# Unit 14 PUSH80 (2026-12-17 22:39 EST, U14 worker)

## Sources (sha256)
4036b1c277339a77966eef5d54d2bd2ce8378996784dbf81c3c86fea321c5b10  /home/hatch/workspace/section-zero/polish/plans/context/units/unit-14/TRANSCRIPT_LOCKED.md
cb3f9141f9ea73fb85f11b179065787bd1ba217bb7e628331a24fea12b758c0d  /home/hatch/workspace/section-zero/polish/plans/context/units/unit-05-APPROVED-v7.pdf
0f173b3e6cb6d1af25babf7f0057c5ac4ee11f9992b0469bb817e967ef4ad0fc  /home/hatch/workspace/section-zero/polish/assets-intake/fonts/ofl_patrickhand_PatrickHand-Regular.ttf
4a590090470f46e57542be917904fcf2f6a782742e79d32adbebd674faaaa78e  /home/hatch/workspace/section-zero/polish/plans/context/units/unit-14/unit-14-push80-20261217.pdf
Style reference input image: U5 APPROVED v7 page 2 rendered at 70 dpi (/home/hatch/workspace/scratch/push80/u14/ref5-02.png)

## Method
13 panels, one generated image each (media-generation --image-gen, 1536x1024, U5 page as style input), one stable style prefix + per-panel scene (prompts: /home/hatch/workspace/scratch/push80/u14/prompts.tsv, script /home/hatch/workspace/scratch/push80/u14/gen.sh). Text never in the image; narration lettered verbatim from TRANSCRIPT_LOCKED v4 in PatrickHand caption boxes (≈14–18 pt at page scale), by /home/hatch/workspace/scratch/push80/u14/build.py. Every beat B106–B107.4 present in order. NOT built through the graduated chain type files (built before the 22:37 chain rule arrived).

## vs REG6
REG6 (ravi/noema) were 4-page A4 portrait; this is 6-page A4 landscape like U1–U5, all panels new warm workshop comic images, no reused REG6 panels.

## Self-critique per page
1 B106/B106.1: workshop + boat number line read well; WORDS/NUMBERS props are generic (letter-tile box, dial counter).
2 B106.2/B106.3: canoe/kayak arrows clear; 3D lift reads; starfield strong. Arrows don't share an exact origin like U2-U3 tray grammar.
3 B106.4/B106.5: thread-arrow diagram is clear but off-workshop (blank paper bg); bridge metaphor is new, outdoor setting breaks continuity.
4 B107: 2017 paper card good; TRANSFORMERS lettered once over gear-birth image; gears is a new metaphor.
5 B107.1/B107.2: timeline to chat window good; p11 introduces an unknown boy character not in prior units.
6 B107.3/B107.4: Chapter One banner + subscribe card ok; end card tray is small and hard to spot.

## Revision 22:45 EST (non-maker 74/100 applied; no generation)
pdf_sha256: 4220e937c6a18b0fc24f03b1d785c3f9dded09b6f7f0ab5b7de98422311ae1e1
Panel picks (sources in ~/workspace/scratch/push80/u14/used.json): alternates swapped p06 80a7598f (faint workshop props), p07 fb841cf8 (ABC tiles → numbers), p10 bbc068e7 (paper card toward chat window), p11 47540361 (lamps, no child), p13 da295e85 (cropped at assembly to x0.18–0.98/y0.30–0.98 so the arrow tray is large). Kept p01–p05, p08, p09, p12 (originals).
Lettering (SEG-IMAGE step, overlay only): beat chips B106.2/B106.3/B107.1 now visible as paper chips; B106.3 joined into one box; stage-note captions on p1/p4/p5 cut; burned END removed; SUBSCRIBE · FOLLOW replaced by PatrickHand speech balloon "Subscribe and follow!".
Chain base: REG6 ravi/noema unit-14.pdf (4 portrait pages, 10 dark cinematic panels, typed captions) inspected; every REG6 panel replaced by a warm push80 panel because mixing dark-cinematic and warm-comic pages breaks unit consistency. No REG6 page kept.
Checks: PANEL-IMAGE content/still-ext pass 13/13, single seam/inset pass 13/13 at minted pins 0.45/0.75; dims FAIL 13/13 at minted 1920x1080 (images are 1536x1024). ASSEMBLE pdf_checks assembled FAIL (page-1 score/changes/gaps markers absent; raster PDF, no scene text lines, no embedded font → caption_font check fails by construction). LEGIBILITY (maker self-measure, render-cap-height, 400 px): smallest lettering beat chips/footer 9.9 @1080 (floor 9) pass; captions 14.2–16.6 pass; pdffonts empty → font_binding consistent.
Weakest page: p3 (B106.4 diagram on blank paper, B106.5 outdoor bridge — new images needed to put both in the workshop).

## v3 (2026-12-17 22:51, no new images)
Caption boxes -> cream rounded PatrickHand balloons (36-40px @150dpi ≈17-19pt) with tails to subjects; B106/B107/B107.4 tailless narrator balloons; beat ids small inside balloons (no chips on art); subscribe tail to bell card; p3 diagram cropped tighter, warmed, cream frame; p4 2017 panel widened, B107 into cream space; p5 B107.1/B107.2 moved off paper card and ChatGPT window; p6 CHAPTER ONE re-lettered centred in sign. v2 kept as unit-14-push80-v2-20261217.pdf. Builder: scratch/push80/u14/build_v3.py.
