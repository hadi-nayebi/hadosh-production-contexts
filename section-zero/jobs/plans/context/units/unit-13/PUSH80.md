# Unit 13 PUSH80 (2026-12-17 22:38 EST, U13 worker)

## What changed vs REG6
- REG6 had panel images with typed captions under them (storyboard grid, process text on the cover). This version letters every beat of TRANSCRIPT_LOCKED.md (17 beats, B103–B104.6, story order, exact words) as cream scalloped hand-lettered balloons (PatrickHand-Regular, 26 px at 150 dpi ≈ 12.5 pt) on the panels, approved U4 layout: A4 landscape, 2×2 panels, header line, small P#·beat tag. 5 pages (4,4,4,4,1). No cover score, no process text.
- Panel images were NOT regenerated: all 17 parallel media-generation calls (warm workshop style, ref panel-refs/u4p2-P2-ref.png, prompts in ~/workspace/scratch/push80/u13/prompts.py) returned 429 rate_limited at ~22:36; treated as a hard stop. The images are the existing PDF-PANEL-IMAGE-U13 PROD images (dark-navy look per PDF_IMAGE_PROMPT.md, not the warm U1–U5 workshop look).

## Sources (sha256)
- 891091586b0b068682b802edec3de8a8dee53aabd6b800b49771fd1f278d3d3f  context/units/unit-13/TRANSCRIPT_LOCKED.md
- 0f173b3e6cb6d1af25babf7f0057c5ac4ee11f9992b0469bb817e967ef4ad0fc  context/units/unit-01/fonts/PatrickHand-Regular.ttf
- bae0003b93dd1da60e25b865911b6cda11e239ea401eef2f8d492f40caa97196  job_instances/PDF-PANEL-IMAGE-U13S1P1-noema-PROD/P1.png
- 75cf384754a3d8dcbba103d8a160e13899f01818a32764c4fe42dd3ca1572924  job_instances/PDF-PANEL-IMAGE-U13S1P2-noema-PROD/P2.png
- 46a963e36f34fc3814097f13f7d9677cb81f7a48126c2bad8df296775cf840e7  job_instances/PDF-PANEL-IMAGE-U13S1P3-noema-PROD/P3.png
- 2cf27a93b0f1fd760c2a00132f7b177928c099a4788a36df3acd8bbbc01cca72  job_instances/PDF-PANEL-IMAGE-U13S2P4-noema-PROD/P4.png
- b05717a2d8e11d408643e6c6eaeb59b7c63becfec216b620a1d06d5db715520b  job_instances/PDF-PANEL-IMAGE-U13S2P5-noema-PROD/P5.png
- f3ccab3ae950d13af9cafbbcd14b3a6a940fbd100c6ca733a1b38aa97abfecd2  job_instances/PDF-PANEL-IMAGE-U13S3P6-noema-PROD/P6.png
- 147534f6944b24522c1d0bdab46e0a706c79307fe1e76948a2552253019c29f4  job_instances/PDF-PANEL-IMAGE-U13S3P7-noema-PROD/P7.png
- 88582d43ce84ce460dac65bdd396e1156e01c3e1a5398c9f9354da803ab4479b  job_instances/PDF-PANEL-IMAGE-U13S3P8-noema-PROD/P8.png
- c2280c73b4cd08893f77d78dd904e0b536bf599b2a65a32b93c33fb1208baaa7  job_instances/PDF-PANEL-IMAGE-U13S4P10-noema-PROD/P10.png
- 11e4db092cd70229bfb5b6fb1e6a6159b99bf4b46ec6e7e5ea10712bb0f9145b  job_instances/PDF-PANEL-IMAGE-U13S4P9-noema-PROD/P9.png
- e1d65273fcee2d564b2cbe7749dc1ac7ec7d9b18c069a31b418fbf3e4a98e7a8  job_instances/PDF-PANEL-IMAGE-U13S5P11-noema-PROD/P11.png
- e9d8593ab63eb03f83e5c15b21e8ab5ef4470bebd7730218a6f8bf5e3e34e588  job_instances/PDF-PANEL-IMAGE-U13S5P12-noema-PROD/P12.png
- 81aeeee7e08c8c624aa4176a7b5bfefbf81d61d77ba1f74799b86ed69aff786b  job_instances/PDF-PANEL-IMAGE-U13S6P13-noema-PROD/P13.png
- b2e34917765569379145b7601f3aebd86f9f85b8cf734f2aaa3bc6f1c2d1b6d2  job_instances/PDF-PANEL-IMAGE-U13S6P14-noema-PROD/P14.png
- 75bc2e447449eea1228e4055e324fbaf66af285e44c0826b75f435dd561b9464  job_instances/PDF-PANEL-IMAGE-U13S7P15-noema-PROD/P15.png
- b116322c725dbe235277de8d63ae683e73a94a250ac0d85313c567000efeb480  job_instances/PDF-PANEL-IMAGE-U13S7P16-noema-PROD/P16.png
- 695c0d0450ea4d8e58ce265223377bd0ee88c93fc9b9a484b304fb5f73064dcb  job_instances/PDF-PANEL-IMAGE-U13S8P17-noema-PROD/P17.png

Builder: ~/workspace/scratch/push80/u13/build.py

## Output
- 7e03313d8d5b02f1501c9761b08e8b3bf9068cb11ab7674e70743e2a0bc958e4  context/units/unit-13/unit-13-push80-20261217.pdf

## Self-critique per page (no score claimed)
- p1 (B103–B103.3): river row + blank + extended arrow + rise to sphere all read; images are dark cinematic, not warm workshop.
- p2 (B103.4–B103.7): point, zoom, candidates read; candidate cards are blank (no field/town/village words on image), the pick on 'town' only in the balloon.
- p3 (B103.8–B104.1): bias pull and growing sentence clear; two-balloon panels a bit crowded.
- p4 (B104.2–B104.5): guess-vs-real and dense sphere read; P15 sea-of-text weakest image.
- p5 (B104.6): single landing panel, fine; page mostly white.
- Unit-wide: biggest gap is style continuity with U1–U5 (warm workshop); needs regeneration once image_gen limit clears.

## Fix pass 22:45 EST (after non-maker 66/100) — overlay/assembly only, no new images
- Builder now ~/workspace/scratch/push80/u13/build2.py (v1 kept as build_v1.py). Same 17 PANEL-IMAGE PROD plates (shas above), REG6 ravi/noema unit-13.pdf checked: byte-identical (b217123b…), typed-caption storyboard on the same plates, nothing better to take.
- SEG-IMAGE overlay layer: hand-lettered label tags (PatrickHand 20–21 px ≈ 10 pt, cream chip, orange outline = chosen/blank) placed on grounded tile positions: P1/P2 river sentence word-per-tile ending in "___"; P3 "…and flooded the" + "___" on the dashed blank; P7/P8 fields/town/village with town hot; P9/P10 bank → town (hot), village; P11/P12 chain tiles covered with the real sentence words, "town" hot as the new word; P13 "guess" vs "real word" pair.
- Balloons: P13 narrowed (40% width, 22 px), corners away from the arc; P15 both balloons moved off the glowing centre ribbon to left-side top/bottom.
- ASSEMBLE layout: 4 pages 4-4-4-5 (last page 2 wide + 3 tall-ish), panels 3:2, no blank page / empty bottom third.
- Output sha256: aa5c9fb19d5e03f4c94316d95afc4a5572921d23dc145f69f2063a3fbf4ac702

## v3 (2026-12-17 22:52, no new images, builder ~/workspace/scratch/push80/u13/build3.py)
- P1/P2/P12 word tiles now read The river · rose · over · its · bank, · and · flooded · the, left to right in one line (locked B103 wording).
- P7 town highlight removed (pick only in P8); P11 tags cut to 2 strips + town; P13 tags village/town.
- Warm cream page and gutters, ink frames; P14/P16 brightened; P14-P16 one larger balloon each + locked-wording tags; bottom row stretched to fill page.
- v2 kept as unit-13-push80-v2-20261217.pdf.
