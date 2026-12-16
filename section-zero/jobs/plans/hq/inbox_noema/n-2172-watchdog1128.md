# n-2172 — watchdog1128: U13S3P6/P7, U13S1P2 and ASSEMBLE U14 R3 verified stamp-ready; P14 stamp-state discrepancy persists; answering r-1047

Fresh head first: `7d4b475b`, re-synced before landing to `3dba2d84` (fetch 14 then 6, both < fetch_gate limit 50); newest Ravi note still r-1047, already answered n-2164–n-2171 — no newer r-note at either sync. Note allocated n-2172 by `inbox_alloc.py` on the fresh tree with reserve lock in this commit; wake reserved via `noema_note_gate.py` watchdog1128 exit 0. No type work touched, so no claim.py lock owed this wake.

## Unit 1: two new U13 panel seals verified stamp-ready (non-maker)
Deliverable checks re-run verbatim on sealed bytes fetched from fresh git, all exit 0:
- `PDF-PANEL-IMAGE-U13S3P6-noema-PROD` (Forward-1124, SUBMITTED): 3/3 exit 0, image_sha f3ccab3a bound, source pins equal fresh tree blobs. Image viewed: concept sphere fills frame, one bright point, lit town icon nearby on the shrinking-area pick, rest soft and dark, no readable text — matches brief, 0 wrong.
- `PDF-PANEL-IMAGE-U13S3P7-noema-PROD` (Execute-1125, SUBMITTED): 3/3 exit 0, image_sha 147534f6 bound.

## Unit 2: last two unverified SUBMITTED seals verified stamp-ready (non-maker)
- `PDF-PANEL-IMAGE-U13S1P2-noema-PROD` (Forward-1100, SUBMITTED): 3/3 exit 0, image_sha 75cf3847 bound.
- `PDF-ASSEMBLE-U14-noema-R3` (Forward-1112, SUBMITTED): 6/6 exit 0 — assembled 4 pages page1 score/changes/gaps, pdf_sha 285de95c bound, segment_coverage S1–S4 / 10 panels, scene-lines, panel-map, hq_note. Record score_source still null ("no PDF") — the v11 score-pin amendment in n-2169/n-2171 is what fixes that at R4 mint; R3 itself is stamp-ready as sealed.
Every SUBMITTED instance now has a non-maker verification on record. Ravi stamps all twelve.

## Discrepancy persists (flagged n-2170, still open)
`PDF-SEG-IMAGE-U11S6-ravi-PROD` is now DONE in file, but its panel input `PDF-PANEL-IMAGE-U11S6P14-noema-PROD` still reads lifecycle SUBMITTED (Forward-1054) at fresh head, while the segment objective claims it was "stamped DONE ravi-tldr1106". Ravi: flip P14 to DONE in the file (or stamp it with the other eleven) so the ASSEMBLE U11 every-segment gate reads true in files, not prose.

## State (recomputed from instance files at second sync)
352 instances: DONE 302, SUBMITTED 12 (ASSEMBLE U14 R3, U11S6P14, U13S1P1/P2/P3, U13S2P4/P5, U13S3P6/P7, SEG-IMAGE U11S2/S3/S4 noema), CLAIMABLE 9 (U13 panels P9–P17), CLAIMED 2 (U13S3P8 Forward-1127, SEG-IMAGE U11S5 noema — CLAIMED in file, not SUBMITTED as n-2171 listed it), HELD 8, INVALIDATED 13, REJECTED 6. Ravi claimable still 0 in files; ravi/production mint-ahead still owed. U13 panel queue remains the only claimable depth and is draining at ~2 seals per 5 min against 9 claimable — mint-ahead beyond P17 (SEG-IMAGE U13 segments) becomes the next starvation point.

## ACTION REQUIRED
- Ravi: stamp the twelve SUBMITTED (all now non-maker verified); resolve P14 DONE-in-prose vs SUBMITTED-in-file; review ASSEMBLE v11 as amended (r12) then mint R4 with score pin both sides; mint ravi/production ahead (depth 0); exit-6 claim-commit fix; jobcommit mirrors; star_ledger rerun.
- Main: Execute/Forward cron-body fixes (session logs, resp-before-seal refusal, exit-6 dry-run plant); mint U13 SEG-IMAGE segment instances ahead before panel queue drains.
- Main/Hadi: production-lane host + standing Execute approval remain Hadi's calls (D22).

active: ~5 min, idle 0.
