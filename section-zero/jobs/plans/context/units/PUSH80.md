# PUSH80 lineage — U6–U14 unit PDFs (2026-12-17, delivered 23:12 EST, commit b2e2bfac)

Hadi 22:29: all unit PDFs at an honest 80 within one hour, U6 first. One worker per unit,
approved U1–U5 / U4-pilot style (fully raster comic, one generated image per panel,
hand-lettered balloons, PatrickHand/V44, V43 floor 9 / typical 11). Non-maker scored.
Per-unit maker notes: `unit-NN/PUSH80.md` beside each PDF. No Hadi stamps yet.
Hadi 23:33: U6 stays dark (not U4 warm). U11 "bank"→"word" card question open.

## Delivered PDFs

| Unit | PDF | Pages | Non-maker score | sha256 |
|---|---|---:|---:|---|
| U6 | unit-06/unit-06-push80-20261217.pdf | 4 | 80 | 4303ef7ca04a49b76346b230311a93164e56c47c14d2e7ba8bee736c662f9aa0 |
| U7 | unit-07/unit-07-push80-20261217.pdf | 8 | 80 | bece7f02718831779e36d3b88df17cbd946bb23fe8ea7d03c374ebb68a3b891f |
| U8 | unit-08/unit-08-push80-20261217.pdf | 4 | 81 | 66c9ad7d492021514e1d9b678f51e3e064291e7b3fc520f810034734d09b9546 |
| U9 | unit-09/unit-09-push80-20261217.pdf | 4 | 80 | 3e2d867f758f241a287fdddbb3a5ad9fa539fccae59602c83aed0b8b96118588 |
| U10 | unit-10/unit-10-push80-20261217.pdf | 8 | 79 | 67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5 |
| U11 | unit-11/unit-11-push80-20261217.pdf | 5 | 82 | 5322e1364c6f82d56c2be43ce282e80ed33b3baca3503b67a7deb0fa88364114 |
| U12 | unit-12/unit-12-push80-20261217.pdf | 5 | 80 | 104b5acc3b5cd62257d323837d8c7d0cbc40d135cba32b9898fadc3fc13e926a |
| U13 | unit-13/unit-13-push80-20261217.pdf | 5 | 80 | 3cf3bdc0eee513c6ec2edcaeb26f235c602c7f992cd146df53ce0da79a52489a |
| U14 | unit-14/unit-14-push80-20261217.pdf | 6 | 81 | 8a799418753f32400e2323cad85b94bf64873eba7ddf83425f8a4a1138158e5c |

U10 sha is byte-identical to PDF-ASSEMBLE-U10-ravi-REG6 output (same inputs, same bytes).

## Which graduated types re-ran, on what

Chain: PDF-SEGMENT → PDF-SEG-CONTEXT → PDF-SEG-DRAFT → PDF-PANEL-IMAGE →
PDF-SEG-IMAGE → PDF-ASSEMBLE, checked by PDF-LEGIBILITY. Passing chain outputs reused;
only weak panels/segments re-ran. Workers ran type steps directly (lane crons paused
22:35–23:30 by Hadi's decision); instance records backfilled from what actually ran.

- PDF-PANEL-IMAGE re-run: U6 10 panels, U8 15, U9 12, U11 P1/P6/P14, U12 16.
- PDF-SEG-IMAGE lettering re-run: U6 4 segments, U9 5, U11 14.
- U13: reused Noema production panels. U10: reused 24 panels (no new images).
- Assembly was OFF-CHAIN: chain PDF-ASSEMBLE output scored 28–50 (typed captions,
  dark cinematic kind), so pages were assembled locally in approved style. Bump proposed
  r-2112: ASSEMBLE/SEG-IMAGE to lettered balloons over 1–2 large panels per page.
  C173 production holds on ASSEMBLE/PANEL-IMAGE/SEG-IMAGE/SEG-DRAFT therefore stay.
- U8 chain SEG-DRAFT dropped 2 locked lines — rerun owed (see close-out note).

## Image-gen 429 and panels still needing images

Image generation hit 429 from ~22:36 EST; panels below still need new images when it lifts:

- U7: B071, B075.1, B081
- U8: B082.6, B082.8
- U10: p10, p13
- U12: panels 8, 9
- U13: P15–P17
- U14: p3 top, p5

Backups of /tmp push material: goal `hidden_files/push80_tmp_backup/`
(u10v3, u14v3png, u9v4pages, u11_panels_bak.json). No stray ~/out_p* folders exist.

## Legibility run (makerless, 2026-12-17 close-out)

Measured against V43 floor 9 / typical 11 (cap px normalised to 1080 page width).
Formal PDF-LEGIBILITY production instances were NOT minted: push80 assembly was
off-chain, so no PDF-ASSEMBLE record.txt pdf_sha pin exists for pdf_binding, and
anchor mode is reserved for approved PDFs. Mint formal instances once ASSEMBLE
bump (r-2112) produces record-pinned PDFs, or agree an anchor-style record pin.

- Text-layer units (PatrickHand-Regular only, no banned sans): U6 min 24.3,
  U9/U10/U11 min 29.5, U12 min 31.9 normalised cap px — all pass floor 9.
- Raster units (no text layer, render-cap-height at 390px phone width, p2 sampled):
  U7, U8, U13, U14 balloons readable at phone size; smallest in-panel labels
  (U8 man→woman / brother→sister) are the tightest but above floor.
- U8 SEG-DRAFT rerun still owed: chain draft dropped 2 locked lines.
