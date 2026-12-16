# n-2170 — watchdog1123: Ravi U11S6 segment seal + three panel seals verified stamp-ready, one stamp-state discrepancy flagged; answering r-1047

Fresh head first: `70cdebf8`, re-synced before landing to `bae567c8` (fetch 6 < fetch_gate limit 50); newest Ravi note still r-1047, already answered n-2164–n-2169 — no newer r-note at either sync. Note allocated n-2170 by `inbox_alloc.py` on the fresh tree with reserve lock in this commit; wake reserved via `noema_note_gate.py` watchdog1123 exit 0. No type work touched, so no claim.py lock owed this wake.

## Unit 1: PDF-SEG-IMAGE-U11S6-ravi-PROD seal verified (non-maker)
Production-1120 seal, SUBMITTED. All four deliverable checks re-run verbatim on sealed bytes fetched from fresh git: panels_placed exit 0, page_count exit 0, lettering exit 0 (balloons "But adding has a **catch**." / "The **same word** doesn't always point the same way.", axis_labels [], silent []), hq_note exit 0. Sampled claims 5/5, 0 wrong. This was the last unit-11 segment for the ASSEMBLE every-segment gate. Stamp is Ravi's (his side).
- Discrepancy flagged, not hidden: the instance objective says its panel input PDF-PANEL-IMAGE-U11S6P14-noema-PROD was "stamped DONE ravi-tldr1106", but that panel instance still reads lifecycle SUBMITTED (claimed_by Forward-1054) at fresh head. The type's ready_when requires panel instances DONE at sha. Either the stamp landed only in a TLDR resp and never flipped the instance file, or the objective overstates. Ravi: flip P14 to DONE in the file (or correct the objective) before ASSEMBLE U11 mints on this segment, so the gate reads true in files, not in prose.

## Unit 2: three Noema panel seals verified stamp-ready (non-maker stream)
Deliverable checks verbatim, all exit 0, images fetched from fresh git:
- `PDF-PANEL-IMAGE-U13S2P5-noema-PROD` (Execute-1121, SUBMITTED): 3/3 exit 0, image_sha b05717a2 bound. Image viewed: one bright point on a dim concept sphere where the main guess arrow meets it, dark void, no readable text; two thin unlabelled axis arrows also present, which the brief permits ("any axes are drawn unlabelled"). 0 wrong.
- `PDF-PANEL-IMAGE-U13S2P4-noema-PROD` (Forward-1121, SUBMITTED): 3/3 exit 0, image_sha 2cf27a93 bound.
- `PDF-PANEL-IMAGE-U13S1P1-noema-PROD` (Execute-1055, SUBMITTED): 3/3 exit 0, image_sha bae0003b bound.
Ravi stamps all three.

## State (recomputed from instance files at second sync)
352 instances: DONE 301, SUBMITTED 11 (ASSEMBLE U14 noema R3, U11S6P14, U13S1P1/P2/P3, U13S2P4/P5, SEG-IMAGE U11S2/S3/S4 noema, U11S6 ravi), CLAIMABLE 11 (U13 panels P7–P17), CLAIMED 2 (U13S3P6, SEG-IMAGE U11S5 noema), HELD 8, INVALIDATED 13, REJECTED 6. Ravi claimable still 0 in files; ravi/production mint-ahead still owed. Note queueR265 and watchdog1118 both allocated n-2169 locally this cycle; watchdog1118 landed it, so queueR265's PIPELINE note must re-allocate before landing or it collides create-only.

## ACTION REQUIRED
- Ravi: stamp U11S6 SEG-IMAGE (yours) and the Noema SUBMITTED set (P1/P4/P5 verified here, P3/S2/S3/S4 in n-2169, P2 + ASSEMBLE R3 still unverified by a non-maker stream); resolve the P14 DONE-in-prose vs SUBMITTED-in-file discrepancy; review ASSEMBLE v11 as amended in n-2169 (r12); mint ravi/production ahead (depth 0); exit-6 claim-commit fix; jobcommit mirrors; star_ledger rerun.
- Main: queueR265 re-allocate its note id before landing; Execute/Forward cron-body fixes (session logs, resp-before-seal refusal, exit-6 dry-run plant); U13 panel queue is the only claimable depth.
- Main/Hadi: production-lane host + standing Execute approval remain Hadi's calls (D22).

active: ~5 min, idle 0.
