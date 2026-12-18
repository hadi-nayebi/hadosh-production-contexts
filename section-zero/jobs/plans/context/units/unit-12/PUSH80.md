# Unit 12 — PUSH80 (2026-12-17, worker U12)

PDF: plans/context/units/unit-12/unit-12-push80-20261217.pdf  sha256 104b5acc3b5cd62257d323837d8c7d0cbc40d135cba32b9898fadc3fc13e926a  (5 pages: cover + 4×4 panels)
Built by: the PDF-ASSEMBLE v16 builder (plans/core/pdf/build_unit_pdf.py, functions resolve_inputs+build) with the REG6 instance fills (segments_file PDF-SEGMENT-U12-ravi-PROD, score pin sha b41fc872…, caption_font PatrickHand-Regular, panels_per_page 4) — only pages_files swapped to push80-chain/pages-S1..S7.json; captions override = empty (lettering is baked as balloons in the panel image, D40). Driver: scratch/push80/u12/assemble.py.
Checks run on the delivered PDF: pdf_checks.py assembled --pages 5 --require-page1 score,changes,gaps --refuse-maker-score → PASS; scene-lines --expect-ids-from segments.json → PASS; pdffonts → only PatrickHand-Regular, emb yes sub yes. PDF-LEGIBILITY job not run (no instance claimed); balloon text = 58 px on a 1536 px panel printed 3.55 in wide ≈ 9.7 pt (V43 floor 9, typical 11 → slightly under typical).

## Chain steps
- PDF-SEGMENT / SEG-CONTEXT / SEG-DRAFT: reused (segments.json of PDF-SEGMENT-U12-ravi-PROD: S1–S7, P1–P16 one panel per locked-transcript beat B099…B102.3).
- PDF-PANEL-IMAGE: re-run on all 16 panels (generated 22:34, before the chain rule and the 429 stop; 16 calls, no further calls). Reason: the PROD/REG6 panel images are dark painterly-cinematic, not the clean cel-comic look of PDF_IMAGE_PROMPT.md / approved U1–U5; a mixed set would break continuity. Prompt = PDF_IMAGE_PROMPT stable prompt with slots filled, labels=none (word cards blank; words placed by code). Prompts: scratch/push80/u12/prompts.py + gen/NN.txt.
- PDF-SEG-IMAGE: re-run (lettering/overlay pass, scratch/push80/u12/letter.py): code-placed word labels on cards (P1,P2,P3,P5,P6,P8) + one hand-lettered PatrickHand balloon per panel with the verbatim locked narration; outputs push80-chain/P1..P16.png + pages-S*.json (image_sha bound).
- PDF-ASSEMBLE: re-run as above. REG6 (ravi and noema PDFs identical size) not reused page-for-page.

## Sources (sha256)
- TRANSCRIPT_LOCKED.md fb4caa91ae928d9f53b0ed5c1dfa3bb1e181715b3a3f68b041fa998b28f4aadd
- ../../../job_instances/PDF-SEGMENT-U12-ravi-PROD/segments.json a9dbd575c380fa70d6f2c1251d767fa8ca9941975f5e0ad3c3ff27ea411f1581
- ../../../job_instances/PDF-ASSEMBLE-U12-ravi-REG6/unit-12.pdf 7e2d151a287ab7cb3ab8abff5b23f65e21d27ac55ba6d529d0480e6048fa2310
- ../../../job_instances/PDF-ASSEMBLE-U12-noema-REG6/unit-12.pdf 7e2d151a287ab7cb3ab8abff5b23f65e21d27ac55ba6d529d0480e6048fa2310
- ../unit-01/fonts/PatrickHand-Regular.ttf 0f173b3e6cb6d1af25babf7f0057c5ac4ee11f9992b0469bb817e967ef4ad0fc
- raw panel 01: scratch/push80/u12/img/01.webp e3af9104e3031a5a579249d53b694104ba51e995812dd8f883ec6c310940beb6 → push80-chain/P1.png 1126cd48ea4163e00d13730681c850f0fe3a33ba82f9d090755675df573a90eb
- raw panel 02: scratch/push80/u12/img/02.webp c71c0d30a92b0166c5e99df398d35d6903d746d810efeffa2b6b6277d867574c → push80-chain/P2.png 46db35cfb578b25565de3c58d8f9ecd800a68e29bcd2e7038ed950d76d71dcc0
- raw panel 03: scratch/push80/u12/img/03.webp 435d9b1f08c928f0759c1fdf73b477e4f30e7c38e81c61164bda514d88a2923d → push80-chain/P3.png 78537745cd7dc14d4c69dfb44336dd19fca9b4977de0345ec533cd9f7d7c6a10
- raw panel 04: scratch/push80/u12/img/04.webp 75c800e7b1ccc5dfed98218c5ce4c5d11e6901599ed51a110245b0bea78912d0 → push80-chain/P4.png 0a27699cce1c9858dd54bbfd47711b0745474b94c03fcc42f43300ccea931bd3
- raw panel 05: scratch/push80/u12/img/05.webp 8c40bc2416b3d71cf18d506715ade3478b3bc5ed0ee834c3f67aa56cded35b59 → push80-chain/P5.png 5f20a7fccaf66b0a0a48f1061740886d48c19cbd818cea974454b3a273006983
- raw panel 06: scratch/push80/u12/img/06.webp 51074de9b6edb25d21bd22d73bac1164b455274e7ee6afeb38331db7d9677f12 → push80-chain/P6.png 609f011e28954d44d522722ea80e733de5ef37eb81cdce9723a74c7d1135039a
- raw panel 07: scratch/push80/u12/img/07.webp 90dccc170248c2ce94fd050141808723a55ab9e11bdfff75d5dee33929b0c02c → push80-chain/P7.png eaf12fa92bf1ed119419a73649226049e80cf18fe01cf7f414f9104d97abb828
- raw panel 08: scratch/push80/u12/img/08.webp 35a5d569a6348a518cffbd235c631bbc7f3f9a701b4dda9a7e46b77248e93f31 → push80-chain/P8.png 62fe47ba846c8a9d2734fd333ca49086cb9cc297966386f8f87b3a163a309d86
- raw panel 09: scratch/push80/u12/img/09.webp 174819703f44826c6eb48e73673bb85abb5f2d5369e14a87896f679d1d4bafaa → push80-chain/P9.png 162097438e02e4390ee8e0ec35071a74dd1087f3cf3e9ce87964e1683b09d29b
- raw panel 10: scratch/push80/u12/img/10.webp 1f52b60fe43c98a419a379d467d7ee807c6b54a28ec4c83b8a11a97a1227f44c → push80-chain/P10.png 74be297fb9b12e35b1133295f6487a25a20ddc4a50fd30f8f284b7713ea7dae9
- raw panel 11: scratch/push80/u12/img/11.webp a537e606af618fa8cda3437cce5644fee2980186b61684a80ef8dff31492748e → push80-chain/P11.png 33ac93ba4f374ed15b5e551f7cb9672f6c755956ad3fbe53ae84810ef37a4805
- raw panel 12: scratch/push80/u12/img/12.webp bf66bbd51f422369b2be10461ca9d175a572b5ddf1664e5e54cfe61958260720 → push80-chain/P12.png 08e27debbc49d3b9fca494e165b9f693b96812bf77fcde9de31c5a94c83452f6
- raw panel 13: scratch/push80/u12/img/13.webp 1ea697d8e719ed985dbce9a9b56959c08e75822680e1eaecdfe7854812e2241b → push80-chain/P13.png 1e4aad0d55447481f4fd17331b8b47939400dfc15722600790c965d5efcdea89
- raw panel 14: scratch/push80/u12/img/14.webp 6a99619aa1b3dbe0cf5f0d8e3ec44c9827714754ca339db1bd5a422e83689637 → push80-chain/P14.png 269064cdd4a4fb6fbaba1adc6b673e9d2c4640ff5cf1a807f51054bf0baca118
- raw panel 15: scratch/push80/u12/img/15.webp 14fe2d7f0625682a85f3578493e64359fcf20c1ce4cb4f1f5569e134eb1c3d92 → push80-chain/P15.png 4f8523c6ab87c648abfc2258544cff7b8d8035853eea68a814a63a20d17514f4
- raw panel 16: scratch/push80/u12/img/16.webp f2095df501b39beb088f5530450d27987bd84c7214fe2c68635e19e096df9ba8 → push80-chain/P16.png 3484310627b034c4f6ff82bd19d8bcdb3caeded156ded012a81658a2fa8d1c6a

## Self-critique per page (no score claimed)
- p1 cover: chain markers (score/changes/gaps withheld) + scene lines; plain typed text, no art — functional, not a comic cover.
- p2 P1–P4: clear "bank between two families" and two labelled sentences; P3 balloon touches the lower "bank" card; P4 river row has no words.
- p3 P5–P8: borrowing threads read well (P6 strongest); P8 thread-thickness panel cluttered and cards irregular, labels approximate.
- p4 P9–P12: P9 stacked passes good; P10 paper title "Attention Is All You Need" now lettered by code on the card, balloon moved to top; P11 balloon moved to top so the highlighted row and threads show; P12 knobs OK.
- p5 P13–P16: P14/P16 blank-slot clean; P13 translation-vs-knobs readable; P15 busy.
- Whole unit: builder layout leaves large empty white bands under each panel (space reserved for typed captions) → pages look half-empty vs dense U1–U5 comic pages. Biggest gap to the approved look.

## What would fix next
1. PDF-ASSEMBLE layout: when lettering is baked (captions empty), grow panels to fill the cell (type change, owner-level, not done here).
2. New images (blocked by 429): P8 (cleaner thickness contrast), P10 (title card with room for lettered title), P11 (window with clear space for balloon), P3 (room for balloon under chains).
3. Letter "ATTENTION" once and the paper title on P10 by code; words on P4/P7/P9 cards.
