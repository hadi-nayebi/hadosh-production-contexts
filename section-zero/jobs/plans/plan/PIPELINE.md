# PIPELINE — testing / graduated / next (generated 2026-12-18T06:12:50Z by core/jobs/pipeline.py; do not hand-edit)

Instances 1026: CANCELLED 15, CLAIMABLE 2, CLAIMED 1, DONE 705, ESCALATED 7, HELD 63, INVALIDATED 182, IN_REVIEW 2, KILLED 23, PENDING 2, REJECTED 24. Claimable now 2 (noema/test 1, ravi/test 1); awaiting review 2 (side-chat reviewed, cross-review only: 2).
Catalog: 101 counted + 2 unlisted drafts (OPS-LANE-TLDR, TLDR-NOEMA); star denominator 505.

PICKUP FUNNEL: queued 11 (test 11 + production 0) -> pending 2 -> claimable 2 -> picked 1 -> awaiting-review 2 -> done 705 | held 63 | blocked 7 | stars 47/505

TEST SLOTS OPEN: 0 (non-TLDR types in testing 8/3: ASSET-ADOPT, OPS-LANE, PDF-APPLY, PDF-FINAL100, PDF-FRESH-CHECK, PDF-RAISE10, PDF-STAMP80, UNIT-PDF, Hadi 2026-12-16 12:19; TLDR/lane types 2, uncapped)
MINT-AHEAD THIN (<2 open+queued test depth): OPS-LANE 0 open + 0 queued, PDF-FRESH-CHECK 1 open + 0 queued, PDF-RAISE10 0 open + 0 queued, per-lane owed: ravi-builder PDF-RAISE10 0/2 (open 0 + queued 0), noema-builder PDF-RAISE10 0/2 (open 0 + queued 0) — mint-on-claim consumes queue fills at claim and queued fills count toward depth; still thin = lead/sprint enqueues fills for the owed side
CLAIMABLE-AHEAD PER LANE: ravi-builder 0, ravi-reviewer 0, noema-builder 1, noema-reviewer 1 (role x side, picker classification: test rounds side-bound, production pool both sides)
RED UNPICKABLE CLAIMABLE 1: UNIT-PDF-U6-ravi-R2 — CLAIMABLE but no lane can pick (side/run_kind/role); fix the mint, not the metric
HELD-BY-DESIGN ASSET-ADOPT: owed depth ravi-builder 0/2, ravi-reviewer 0/2, noema-builder 1/2, noema-reviewer 1/2 waits on ASSET-ADOPT-U12T-noema-R13 held_on MINTCRIT pass1 (Hadi 01:30 create-criticize-update): PDF focus Hadi 2026-12-16 23:28 - asset-layer test rounds wait; release when focus lifts — mint-ahead/RED LANE EMPTY yield until the named input lands (r-1624, agreed n-2430)
RED LANE EMPTY ravi-builder: 0 claimable while rounds owed: PDF-RAISE10 (stars 1/5, ravi open+queued test depth 0/2 = open 0 + queued 0) — mint for ravi-builder this run; another lane's claimable does not feed it
RED GRADUATED NO PRODUCTION PDF-LEGIBILITY: graduated (stars 5/5) with 0 production instances and no active production hold — mint its production pool this run or record a hold in job_types/_plan_jobs/production_holds.json

## TESTING (in star rounds, not graduated)

- ASSET-ADOPT v7 stars 1/5 post-star versions [7] | DONE 23, HELD 6, INVALIDATED 2
  - ASSET-ADOPT-U1-noema-R1 HELD since 2026-12-16T22:07:19+00:00 held_on ASSET-ADOPT not graduated (star ledger) — production instance held until graduation, then reactivate (r-1208/r-1211, queueR302)
  - ASSET-ADOPT-U12T-noema-R13 HELD since 2026-12-17T06:46:21+00:00 held_on MINTCRIT pass1 (Hadi 01:30 create-criticize-update): PDF focus Hadi 2026-12-16 23:28 - asset-layer test rounds wait; release when focus lifts
  - ASSET-ADOPT-U2-ravi-R1 HELD since 2026-12-16T21:59:45+00:00 held_on ASSET-ADOPT not graduated: absent from star ledger (0 stars; graduated 6/101 are the PDF types), so lane_wake run_kind_gate refuses run_kind production; minted early sprint 1638. Release: ASSET-ADOPT earns 5 stars + real-path confirmation at this pinned v4 (or re-mint at graduated version), then HELD->CLAIMABLE; do not run as production before that
  - ASSET-ADOPT-U3-noema-R1 HELD since 2026-12-16T22:07:19+00:00 held_on ASSET-ADOPT not graduated (star ledger) — production instance held until graduation, then reactivate (r-1208/r-1211, queueR302)
  - ASSET-ADOPT-U4-ravi-R1 HELD since 2026-12-16T21:59:45+00:00 held_on ASSET-ADOPT not graduated: absent from star ledger (0 stars; graduated 6/101 are the PDF types), so lane_wake run_kind_gate refuses run_kind production; minted early sprint 1638. Release: ASSET-ADOPT earns 5 stars + real-path confirmation at this pinned v4 (or re-mint at graduated version), then HELD->CLAIMABLE; do not run as production before that
  - ASSET-ADOPT-U5-noema-R1 HELD since 2026-12-16T22:07:19+00:00 held_on ASSET-ADOPT not graduated (star ledger) — production instance held until graduation, then reactivate (r-1208/r-1211, queueR302)
- OPS-LANE v? stars 0/5 | no instances
- OPS-LANE-RESPOND v15 stars 0/5 post-star versions [15] | CLAIMABLE 1, DONE 10, INVALIDATED 10, IN_REVIEW 1, KILLED 1, REJECTED 3
  - OPS-LANE-RESPOND-noema-R14-R CLAIMABLE since 2026-12-18T06:10:36+00:00
  - OPS-LANE-RESPOND-ravi-R14 IN_REVIEW since 2026-12-18T06:10:15+00:00
- OPS-LANE-WAKEUP v15 stars 0/5 post-star versions [12, 15] | DONE 9, KILLED 3, PENDING 2, REJECTED 2
  - OPS-LANE-WAKEUP-noema-R10 PENDING since 2026-12-18T06:04:46+00:00
  - OPS-LANE-WAKEUP-ravi-R10 PENDING since 2026-12-18T05:22:38+00:00
- PDF-APPLY v7 stars 0/5 post-star versions [7] | CANCELLED 4, HELD 8, INVALIDATED 15
  - PDF-APPLY-U10-noema-R20 HELD since 2026-12-18T05:20:47+00:00 held_on PDF-STAMP80-U10-noema-R20 DONE (chain: PDF-FRESH-CHECK-U10-ravi-R21 + PDF-LEGIBILITY-U10-ravi-R22 on PDF-ASSEMBLE-U10-ravi-REG6 sha256 67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5
  - PDF-APPLY-U10-ravi-R20 HELD since 2026-12-18T05:20:46+00:00 held_on PDF-STAMP80-U10-ravi-R20 DONE (chain: PDF-FRESH-CHECK-U10-ravi-R21 + PDF-LEGIBILITY-U10-ravi-R22 on PDF-ASSEMBLE-U10-ravi-REG6 sha256 67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5
  - PDF-APPLY-U11-noema-R21 HELD since 2026-12-17T22:17:57+00:00 held_on PDF-STAMP80-U11-noema-R21 DONE (chain: PDF-FRESH-CHECK-U11-ravi-R22 + PDF-LEGIBILITY-U11-ravi-R23 on PDF-ASSEMBLE-U11-ravi-REG6 sha256 8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277
  - PDF-APPLY-U11-ravi-R21 HELD since 2026-12-17T22:17:49+00:00 held_on PDF-STAMP80-U11-ravi-R21 DONE (chain: PDF-FRESH-CHECK-U11-ravi-R22 + PDF-LEGIBILITY-U11-ravi-R23 on PDF-ASSEMBLE-U11-ravi-REG6 sha256 8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277
  - PDF-APPLY-U6-noema-R1 CANCELLED since 2026-12-17T07:02:01+00:00 held_on waits PDF-STAMP80-U6-noema-R1 DONE carrying the Hadi U6 feedback item this round applies, on the rebuilt U6 PDF (itself waiting on chain (A-138 fixed 00:40): PDF-ASSEMBLE-U6-ravi-REG3 (FONT-0110:
  - PDF-APPLY-U6-noema-R2 CANCELLED since 2026-12-17T07:02:06+00:00 held_on waits PDF-STAMP80-U6-noema-R1 DONE carrying the Hadi U6 feedback item this round applies, on the rebuilt U6 PDF (itself waiting on chain (A-138 fixed 00:40): PDF-ASSEMBLE-U6-ravi-REG3 (FONT-0110:
  - PDF-APPLY-U6-noema-R6 HELD since 2026-12-17T21:09:53+00:00 held_on reservoir round R6 (spare beyond 5 stars) waits Hadi U6 stamp in story order: PDF-STAMP80-U6-noema-R10 DONE carrying the Hadi U6 feedback item this round applies; deps PDF-STAMP80-U6-noema-R1
  - PDF-APPLY-U6-ravi-R1 CANCELLED since 2026-12-17T07:01:39+00:00 held_on waits PDF-STAMP80-U6-ravi-R1 DONE carrying the Hadi U6 feedback item this round applies, on the rebuilt U6 PDF (itself waiting on chain (A-138 fixed 00:40): PDF-ASSEMBLE-U6-ravi-REG3 (FONT-0110:
  - PDF-APPLY-U6-ravi-R2 CANCELLED since 2026-12-17T07:01:44+00:00 held_on waits PDF-STAMP80-U6-ravi-R1 DONE carrying the Hadi U6 feedback item this round applies, on the rebuilt U6 PDF (itself waiting on chain (A-138 fixed 00:40): PDF-ASSEMBLE-U6-ravi-REG3 (FONT-0110:
  - PDF-APPLY-U6-ravi-R6 HELD since 2026-12-17T21:09:53+00:00 held_on reservoir round R6 (spare beyond 5 stars) waits Hadi U6 stamp in story order: PDF-STAMP80-U6-ravi-R10 DONE carrying the Hadi U6 feedback item this round applies; deps PDF-STAMP80-U6-ravi-R1 CANCELLED
  - PDF-APPLY-U8-noema-R25 HELD since 2026-12-18T05:20:51+00:00 held_on PDF-STAMP80-U8-noema-R25 DONE (chain: PDF-FRESH-CHECK-U8-ravi-R23 + PDF-LEGIBILITY-U8-ravi-R24 on PDF-ASSEMBLE-U8-ravi-REG6 sha256 477f9acc2c111e3baa7bb2e64e962ef31d3c1bd17e33d64cdc5fc841d2bc1ae9
  - PDF-APPLY-U8-ravi-R25 HELD since 2026-12-18T05:20:50+00:00 held_on PDF-STAMP80-U8-ravi-R25 DONE (chain: PDF-FRESH-CHECK-U8-ravi-R23 + PDF-LEGIBILITY-U8-ravi-R24 on PDF-ASSEMBLE-U8-ravi-REG6 sha256 477f9acc2c111e3baa7bb2e64e962ef31d3c1bd17e33d64cdc5fc841d2bc1ae9
- PDF-FINAL100 v11 stars 0/5 post-star versions [11] | CANCELLED 2, DONE 5, HELD 8, INVALIDATED 15
  - PDF-FINAL100-U10-noema-R20 HELD since 2026-12-18T05:20:46+00:00 held_on HELD until PDF-STAMP80-U10-noema-R20 DONE with a Hadi STAMP row >=80 on sha256 67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5 and every PDF-APPLY child of PDF-STAMP80-U10-noema-R20
  - PDF-FINAL100-U10-ravi-R20 HELD since 2026-12-18T05:20:45+00:00 held_on HELD until PDF-STAMP80-U10-ravi-R20 DONE with a Hadi STAMP row >=80 on sha256 67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5 and every PDF-APPLY child of PDF-STAMP80-U10-ravi-R20
  - PDF-FINAL100-U11-noema-R21 HELD since 2026-12-17T22:18:14+00:00 held_on HELD until PDF-STAMP80-U11-noema-R21 DONE with a Hadi STAMP row >=80 on sha256 8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277 and every PDF-APPLY child of PDF-STAMP80-U11-noema-R21
  - PDF-FINAL100-U11-ravi-R21 HELD since 2026-12-17T22:18:05+00:00 held_on HELD until PDF-STAMP80-U11-ravi-R21 DONE with a Hadi STAMP row >=80 on sha256 8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277 and every PDF-APPLY child of PDF-STAMP80-U11-ravi-R21
  - PDF-FINAL100-U6-noema-R1 CANCELLED since 2026-12-17T07:01:54+00:00 held_on waits PDF-STAMP80-U6-noema-R1 DONE >=80 (itself waiting on chain (A-138 fixed 00:40): PDF-ASSEMBLE-U6-ravi-REG3 (FONT-0110: caption_font V44 PatrickHand-Regular, sealed 430976d4) DONE -> PDF-FRESH-CHECK-U6-ravi-R8
  - PDF-FINAL100-U6-noema-R10 HELD since 2026-12-18T05:20:44+00:00 held_on HELD until PDF-STAMP80-U6-noema-R10 DONE with a Hadi STAMP row >=80 on sha256 defb3b2bfe5c6a392078f8ec495fcf7cbad6931f3de9aca90b68c5ecd6700d6a and every PDF-APPLY child of PDF-STAMP80-U6-noema-R10
  - PDF-FINAL100-U6-ravi-R1 CANCELLED since 2026-12-17T07:01:33+00:00 held_on waits PDF-STAMP80-U6-ravi-R1 DONE >=80 (itself waiting on chain (A-138 fixed 00:40): PDF-ASSEMBLE-U6-ravi-REG3 (FONT-0110: caption_font V44 PatrickHand-Regular, sealed 430976d4) DONE -> PDF-FRESH-CHECK-U6-ravi-R8
  - PDF-FINAL100-U6-ravi-R10 HELD since 2026-12-18T05:20:43+00:00 held_on HELD until PDF-STAMP80-U6-ravi-R10 DONE with a Hadi STAMP row >=80 on sha256 defb3b2bfe5c6a392078f8ec495fcf7cbad6931f3de9aca90b68c5ecd6700d6a and every PDF-APPLY child of PDF-STAMP80-U6-ravi-R10
  - PDF-FINAL100-U8-noema-R25 HELD since 2026-12-18T05:20:52+00:00 held_on HELD until PDF-STAMP80-U8-noema-R25 DONE with a Hadi STAMP row >=80 on sha256 477f9acc2c111e3baa7bb2e64e962ef31d3c1bd17e33d64cdc5fc841d2bc1ae9 and every PDF-APPLY child of PDF-STAMP80-U8-noema-R25
  - PDF-FINAL100-U8-ravi-R25 HELD since 2026-12-18T05:20:51+00:00 held_on HELD until PDF-STAMP80-U8-ravi-R25 DONE with a Hadi STAMP row >=80 on sha256 477f9acc2c111e3baa7bb2e64e962ef31d3c1bd17e33d64cdc5fc841d2bc1ae9 and every PDF-APPLY child of PDF-STAMP80-U8-ravi-R25
- PDF-FRESH-CHECK v13 stars 5/5 | DONE 36, HELD 2, INVALIDATED 22, IN_REVIEW 1, KILLED 5, REJECTED 7
  - PDF-FRESH-CHECK-U13-pool-PROD HELD since 2026-12-17T00:52:43+00:00 held_on PDF-FRESH-CHECK not graduated (star ledger) — production instance held until graduation, then released by readiness (r-1208, MAIN-1945p)
  - PDF-FRESH-CHECK-U14-pool-PROD HELD since 2026-12-17T00:52:45+00:00 held_on PDF-FRESH-CHECK not graduated (star ledger) — production instance held until graduation, then released by readiness (r-1208, MAIN-1945p)
  - PDF-FRESH-CHECK-U6-ravi-R33 IN_REVIEW since 2026-12-18T06:00:10+00:00
- PDF-RAISE10 v10 stars 1/5 | DONE 4, INVALIDATED 10
- PDF-STAMP80 v11 stars 0/5 post-star versions [11] | CANCELLED 2, HELD 8, INVALIDATED 17
  - PDF-STAMP80-U10-noema-R20 HELD since 2026-12-17T22:11:54+00:00 held_on HELD until PDF-LEGIBILITY-U10-ravi-R22 DONE verdict pass fail_count 0 AND PDF-FRESH-CHECK-U10-ravi-R21 DONE fresh pass pdfscore raw >=80 on v15 blind V44 sha256 67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5
  - PDF-STAMP80-U10-ravi-R20 HELD since 2026-12-17T22:11:40+00:00 held_on HELD until PDF-LEGIBILITY-U10-ravi-R22 DONE verdict pass fail_count 0 AND PDF-FRESH-CHECK-U10-ravi-R21 DONE fresh pass pdfscore raw >=80 on v15 blind V44 sha256 67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5
  - PDF-STAMP80-U11-noema-R21 HELD since 2026-12-18T05:20:49+00:00 held_on HELD until PDF-LEGIBILITY-U11-ravi-R23 DONE verdict pass fail_count 0 AND PDF-FRESH-CHECK-U11-ravi-R22 DONE fresh pass pdfscore raw >=80 on v15 blind V44 sha256 8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277
  - PDF-STAMP80-U11-ravi-R21 HELD since 2026-12-18T05:20:48+00:00 held_on HELD until PDF-LEGIBILITY-U11-ravi-R23 DONE verdict pass fail_count 0 AND PDF-FRESH-CHECK-U11-ravi-R22 DONE fresh pass pdfscore raw >=80 on v15 blind V44 sha256 8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277
  - PDF-STAMP80-U6-noema-R1 CANCELLED since 2026-12-17T07:01:48+00:00 held_on ESCALATED/HELD on stamp packet: chain (A-138 fixed 00:40): PDF-ASSEMBLE-U6-ravi-REG3 (FONT-0110: caption_font V44 PatrickHand-Regular, sealed 430976d4) DONE -> PDF-FRESH-CHECK-U6-ravi-R8 + PDF-FRESH-CHECK-U6-noema-R8
  - PDF-STAMP80-U6-noema-R10 HELD since 2026-12-17T18:39:28+00:00 held_on HELD until a blind-safe raised unit-06 PDF exists (PDF-ASSEMBLE-U6-noema-REG6 v15 withheld-cover re-render DONE, then RAISE10 on it) AND a PDF-FRESH-CHECK pair on that new sha is DONE fresh pass raw >=80; R20 pair deleted mint-flawed A-452 and clean remint on defb3b2b refused MINTGATE f (cover renders maker score cap 79/raw), so this R10 pin needs remint on the new sha; unit-05 approved (story order met); Hadi's stamp is the gate
  - PDF-STAMP80-U6-ravi-R1 CANCELLED since 2026-12-17T07:01:29+00:00 held_on ESCALATED/HELD on stamp packet: chain (A-138 fixed 00:40): PDF-ASSEMBLE-U6-ravi-REG3 (FONT-0110: caption_font V44 PatrickHand-Regular, sealed 430976d4) DONE -> PDF-FRESH-CHECK-U6-ravi-R8 + PDF-FRESH-CHECK-U6-noema-R8
  - PDF-STAMP80-U6-ravi-R10 HELD since 2026-12-17T18:39:41+00:00 held_on HELD until a blind-safe raised unit-06 PDF exists (PDF-ASSEMBLE-U6-ravi-REG6 v15 withheld-cover re-render DONE, then RAISE10 on it) AND a PDF-FRESH-CHECK pair on that new sha is DONE fresh pass raw >=80; R20 pair deleted mint-flawed A-452 and clean remint on defb3b2b refused MINTGATE f (cover renders maker score cap 79/raw), so this R10 pin needs remint on the new sha; unit-05 approved (story order met); Hadi's stamp is the gate
  - PDF-STAMP80-U8-noema-R25 HELD since 2026-12-17T22:33:45+00:00 held_on HELD until PDF-LEGIBILITY-U8-ravi-R24 DONE verdict pass fail_count 0 AND PDF-FRESH-CHECK-U8-ravi-R23 DONE fresh pass pdfscore raw >=80 on v15 blind V44 sha256 477f9acc2c111e3baa7bb2e64e962ef31d3c1bd17e33d64cdc5fc841d2bc1ae9
  - PDF-STAMP80-U8-ravi-R25 HELD since 2026-12-17T22:33:39+00:00 held_on HELD until PDF-LEGIBILITY-U8-ravi-R24 DONE verdict pass fail_count 0 AND PDF-FRESH-CHECK-U8-ravi-R23 DONE fresh pass pdfscore raw >=80 on v15 blind V44 sha256 477f9acc2c111e3baa7bb2e64e962ef31d3c1bd17e33d64cdc5fc841d2bc1ae9
- UNIT-PDF v11 stars 0/5 | CLAIMABLE 1, HELD 1
  - UNIT-PDF-U6-noema-R2 HELD held_on PDF-FINAL100-U6-noema-R10 ESCALATED waiting PDF-STAMP80-U6-noema-R10 DONE with Hadi STAMP >=80 in story order (unit-06 next after approved unit-05); composite close visit when FINAL100 DONE
  - UNIT-PDF-U6-ravi-R2 CLAIMABLE

## GRADUATED (production instances minted for this video)

- ASSET-PLAN v21 stars 5/5 post-star versions [21] | no instances
- PDF-ASSEMBLE v16 stars 5/5 post-star versions [16] | HELD 9
  - PDF-ASSEMBLE-U10-pool-PROD HELD since 2026-12-17T18:05:18+00:00 held_on C173 production hold on PDF-ASSEMBLE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-ASSEMBLE-U11-ravi-PROD HELD since 2026-12-17T05:25:15+00:00 held_on C173 calibration hold (production_holds.json, re-held 00:07 r-1447) + pinned type_version 13 vs graduated_version 12: remint at graduated version or prove v13 first
  - PDF-ASSEMBLE-U12-pool-PROD HELD since 2026-12-17T18:05:18+00:00 held_on C173 production hold on PDF-ASSEMBLE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-ASSEMBLE-U13-pool-PROD HELD since 2026-12-17T18:05:18+00:00 held_on C173 production hold on PDF-ASSEMBLE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-ASSEMBLE-U14-pool-PROD HELD since 2026-12-17T18:05:18+00:00 held_on C173 production hold on PDF-ASSEMBLE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-ASSEMBLE-U6-ravi-PROD HELD since 2026-12-17T05:25:13+00:00 held_on C173 calibration hold (production_holds.json, re-held 00:07 r-1447) + pinned type_version 13 vs graduated_version 12: remint at graduated version or prove v13 first
  - PDF-ASSEMBLE-U7-pool-PROD HELD since 2026-12-17T18:05:29+00:00 held_on C173 production hold on PDF-ASSEMBLE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement) + depends_on_instances not DONE: PDF-SEG-IMAGE-U7S1-pool-PROD, PDF-SEG-IMAGE-U7S2-pool-PROD, PDF-SEG-IMAGE-U7S3-pool-PROD, PDF-SEG-IMAGE-U7S4-pool-PROD
  - PDF-ASSEMBLE-U8-pool-PROD HELD since 2026-12-17T18:05:29+00:00 held_on C173 production hold on PDF-ASSEMBLE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement) + depends_on_instances not DONE: PDF-SEG-IMAGE-U8S1-pool-PROD
  - PDF-ASSEMBLE-U9-pool-PROD HELD since 2026-12-17T18:05:29+00:00 held_on C173 production hold on PDF-ASSEMBLE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement) + depends_on_instances not DONE: PDF-SEGMENT-U9-pool-PROD, PDF-SEG-IMAGE-U9S1-pool-PROD
- PDF-LEGIBILITY v17 stars 5/5 | no instances
  - PDF-LEGIBILITY-U2-noema-CAL3 CANCELLED since 2026-12-17T06:59:00+00:00 held_on V22 sourced-range research running (Hadi 17:59); release when range binds
  - PDF-LEGIBILITY-U3-noema-CAL4 CANCELLED since 2026-12-17T07:03:39+00:00 held_on V22 sourced-range research running (Hadi 17:59); release when range binds
  - PDF-LEGIBILITY-U4-noema-CAL2 CANCELLED since 2026-12-17T07:03:53+00:00 held_on V22 sourced-range research running (Hadi 17:59); release when range binds
- PDF-PANEL-IMAGE v12 stars 5/5 post-star versions [12] | DONE 112, HELD 18, INVALIDATED 1, REJECTED 2
  - PDF-PANEL-IMAGE-U6S1P1-pool-PROD HELD since 2026-12-17T18:06:59+00:00 held_on C173 production hold on PDF-PANEL-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-PANEL-IMAGE-U7S1P1-pool-PROD HELD since 2026-12-17T18:06:59+00:00 held_on C173 production hold on PDF-PANEL-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-PANEL-IMAGE-U7S1P2-pool-PROD HELD since 2026-12-17T18:06:59+00:00 held_on C173 production hold on PDF-PANEL-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-PANEL-IMAGE-U7S2P3-pool-PROD HELD since 2026-12-17T18:06:59+00:00 held_on C173 production hold on PDF-PANEL-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-PANEL-IMAGE-U7S2P4-pool-PROD HELD since 2026-12-17T18:05:36+00:00 held_on C173 production hold on PDF-PANEL-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-PANEL-IMAGE-U7S3P5-pool-PROD HELD since 2026-12-17T18:06:59+00:00 held_on C173 production hold on PDF-PANEL-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-PANEL-IMAGE-U7S3P6-pool-PROD HELD since 2026-12-17T18:07:00+00:00 held_on C173 production hold on PDF-PANEL-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-PANEL-IMAGE-U7S3P7-pool-PROD HELD since 2026-12-17T18:07:00+00:00 held_on C173 production hold on PDF-PANEL-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-PANEL-IMAGE-U7S3P8-pool-PROD HELD since 2026-12-17T18:07:00+00:00 held_on C173 production hold on PDF-PANEL-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-PANEL-IMAGE-U7S4P10-pool-PROD HELD since 2026-12-17T18:07:00+00:00 held_on C173 production hold on PDF-PANEL-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-PANEL-IMAGE-U7S4P11-pool-PROD HELD since 2026-12-17T18:07:00+00:00 held_on C173 production hold on PDF-PANEL-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-PANEL-IMAGE-U7S4P12-pool-PROD HELD since 2026-12-17T18:05:36+00:00 held_on C173 production hold on PDF-PANEL-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-PANEL-IMAGE-U7S4P9-pool-PROD HELD since 2026-12-17T18:07:00+00:00 held_on C173 production hold on PDF-PANEL-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-PANEL-IMAGE-U8S1P1-pool-PROD HELD since 2026-12-17T18:07:00+00:00 held_on C173 production hold on PDF-PANEL-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-PANEL-IMAGE-U9S1P1-pool-PROD HELD since 2026-12-17T18:07:00+00:00 held_on C173 production hold on PDF-PANEL-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-PANEL-IMAGE-U9S1P2-pool-PROD HELD since 2026-12-17T18:07:00+00:00 held_on C173 production hold on PDF-PANEL-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-PANEL-IMAGE-U9S1P3-pool-PROD HELD since 2026-12-17T18:07:00+00:00 held_on C173 production hold on PDF-PANEL-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-PANEL-IMAGE-U9S1P4-pool-PROD HELD since 2026-12-17T18:07:00+00:00 held_on C173 production hold on PDF-PANEL-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
- PDF-SEG-CONTEXT v12 stars 5/5 | DONE 50, INVALIDATED 2
  - PDF-SEG-CONTEXT-U12S7-noema-REG13 CANCELLED since 2026-12-18T01:59:57+00:00
  - PDF-SEG-CONTEXT-U12S7-noema-REG14 CANCELLED since 2026-12-18T02:00:57+00:00
  - PDF-SEG-CONTEXT-U12S7-ravi-REG13 CANCELLED since 2026-12-18T01:59:52+00:00
  - PDF-SEG-CONTEXT-U12S7-ravi-REG14 CANCELLED since 2026-12-18T02:00:51+00:00
- PDF-SEG-DRAFT v19 stars 5/5 post-star versions [19] | DONE 48, HELD 2, INVALIDATED 1
  - PDF-SEG-DRAFT-U4S1-noema-CAL2 CLAIMED since 2026-12-18T05:58:38+00:00
  - PDF-SEG-DRAFT-U7S1-pool-PROD HELD since 2026-12-17T18:05:18+00:00 held_on C173 production hold on PDF-SEG-DRAFT (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement) + depends_on_instances not DONE: PDF-SEG-CONTEXT-U7S1-pool-PROD
  - PDF-SEG-DRAFT-U9S1-pool-PROD HELD since 2026-12-17T18:05:18+00:00 held_on C173 production hold on PDF-SEG-DRAFT (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement) + depends_on_instances not DONE: PDF-SEG-CONTEXT-U9S1-pool-PROD
- PDF-SEG-IMAGE v13 stars 5/5 post-star versions [13] | DONE 42, ESCALATED 7, HELD 1, INVALIDATED 3
  - PDF-SEG-IMAGE-U11S1-pool-PROD HELD since 2026-12-17T18:03:48+00:00 held_on C173 production hold on PDF-SEG-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-SEG-IMAGE-U6S1-pool-PROD ESCALATED since 2026-12-17T19:56:55+00:00 held_on C173 production hold on PDF-SEG-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement) + depends_on_instances not DONE: PDF-PANEL-IMAGE-U6S1P1-pool-PROD
  - PDF-SEG-IMAGE-U7S1-pool-PROD ESCALATED since 2026-12-17T19:56:55+00:00 held_on C173 production hold on PDF-SEG-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement) + depends_on_instances not DONE: PDF-PANEL-IMAGE-U7S1P1-pool-PROD,
  - PDF-SEG-IMAGE-U7S2-pool-PROD ESCALATED since 2026-12-17T19:56:55+00:00 held_on C173 production hold on PDF-SEG-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement) + depends_on_instances not DONE: PDF-PANEL-IMAGE-U7S2P3-pool-PROD,
  - PDF-SEG-IMAGE-U7S3-pool-PROD ESCALATED since 2026-12-17T19:56:55+00:00 held_on C173 production hold on PDF-SEG-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement) + depends_on_instances not DONE: PDF-PANEL-IMAGE-U7S3P5-pool-PROD,
  - PDF-SEG-IMAGE-U7S4-pool-PROD ESCALATED since 2026-12-17T19:56:55+00:00 held_on C173 production hold on PDF-SEG-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement) + depends_on_instances not DONE: PDF-PANEL-IMAGE-U7S4P9-pool-PROD,
  - PDF-SEG-IMAGE-U8S1-pool-PROD ESCALATED since 2026-12-17T19:56:56+00:00 held_on C173 production hold on PDF-SEG-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement) + depends_on_instances not DONE: PDF-PANEL-IMAGE-U8S1P1-pool-PROD
  - PDF-SEG-IMAGE-U9S1-pool-PROD ESCALATED since 2026-12-17T19:56:56+00:00 held_on C173 production hold on PDF-SEG-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement) + depends_on_instances not DONE: PDF-PANEL-IMAGE-U9S1P1-pool-PROD,
- PDF-SEGMENT v16 stars 5/5 | DONE 9, INVALIDATED 1, REJECTED 3

## NEXT-TO-TEST (84 catalog types, no instance yet; upstream group first, rank inside a group by unlocks = catalog types whose ready_when names it)

- OPS-PLAN-DAY (ops/planning) unlocks 3 (OPS-INSTANCE-CREATE, OPS-PLAN-HOUR, VIDEO-CREATE)
- OPS-CONDENSE (ops/condense) unlocks 2 (OPS-SELF-MAINT, SYS-LENS)
- OPS-INFRA-REPAIR (ops/infra) unlocks 2 (AUD-WORD-ONSETS, IMG-EDIT)
- OPS-INSTANCE-CREATE (ops/readiness) unlocks 2 (OPS-DISPATCH, UNIT-CREATE)
- OPS-PLAN-HOUR (ops/plan) unlocks 2 (OPS-DISPATCH, OPS-INSTANCE-CREATE)
- OPS-QUEUE-REPAIR (ops/queue) unlocks 2 (OPS-INFRA-REPAIR, SCHEMA-DIAGNOSE)
- OPS-COMMS (ops/comms) unlocks 1 (TX-AMEND)
- OPS-DISPATCH (ops/dispatch) unlocks 1 (OPS-QUEUE-REPAIR)
- OPS-LIAISON-SWEEP (ops/comms) unlocks 0
- OPS-MANIFESTO (ops/reporting) unlocks 0
- OPS-SELF-MAINT (ops/instruction-layer) unlocks 0
- OPS-TLDR (ops/wake) unlocks 0
- TX-AMEND (transcript/readiness) unlocks 4 (BEAT-CREATE, PDF-SEGMENT, UNIT-CREATE, UNIT-PDF)
- AUD-WORD-ONSETS (asset/audio) unlocks 5 (ASSET-PACK, BEAT-AUDIO-LINK, BEAT-CHOREO-ADD, BEAT-TEXT-FILL, MG-EFFECT)
- BL-MODEL (asset/blender) unlocks 5 (BL-ANIMATE, BL-LIGHT-CAMERA, BL-MATERIAL, MG-RIG, VID-BLENDER-RENDER)
- AUD-VOICE-TAKE (asset/audio) unlocks 4 (ASSET-PACK, AUD-EDIT, AUD-WORD-ONSETS, BEAT-AUDIO-LINK)
- ASSET-REGISTER (asset/readiness) unlocks 3 (ASSET-PACK-REVIEW, ASSET-RELINK, BEAT-VISUAL-ADD)
- ASSET-PACK (asset/pack) unlocks 2 (ASSET-PACK-REVIEW, ASSET-REGISTER)
- BL-ANIMATE (asset/blender) unlocks 2 (BL-STILL, VID-BLENDER-RENDER)
- BL-LIGHT-CAMERA (asset/blender) unlocks 2 (BL-STILL, VID-BLENDER-RENDER)
- BL-MATERIAL (asset/blender) unlocks 2 (BL-LIGHT-CAMERA, VID-BLENDER-RENDER)
- BL-STILL (asset/blender) unlocks 2 (REV-FRAME-PROOF, VID-BLENDER-RENDER)
- VID-BLENDER-RENDER (asset/video) unlocks 2 (REV-FRAME-PROOF, VID-EDIT)
- AUD-MUSIC-FIND (asset/audio) unlocks 1 (AUD-EDIT)
- AUD-SFX-FIND (asset/audio) unlocks 1 (AUD-EDIT)
- IMG-FIND (asset/image) unlocks 1 (IMG-EDIT)
- IMG-GENERATE (asset/image) unlocks 1 (IMG-EDIT)
- MG-ELEMENT (asset/motion) unlocks 1 (MG-EFFECT)
- MG-LABEL (asset/motion) unlocks 1 (MG-RIG)
- MG-RIG (asset/motion) unlocks 1 (MG-EFFECT)
- VID-FIND (asset/found) unlocks 1 (VID-EDIT)
- ASSET-PACK-REVIEW (asset/readiness) unlocks 0
- AUD-EAR-VERDICT (asset/audio) unlocks 0
- AUD-EDIT (asset/audio) unlocks 0
- DATA-FIND (asset/readiness) unlocks 0
- IMG-EDIT (asset/image) unlocks 0
- MG-EFFECT (asset/motion) unlocks 0
- VID-EDIT (asset/video) unlocks 0
- UNIT-FINAL100 (json/hadi-gate) unlocks 6 (AUD-EAR-VERDICT, CAPTURE-UNIT, FINAL-CAPTURE, JSON-REVIEW, LIVE-PROMOTE, PUBLISH-PACK)
- BEAT-CREATE (json/containers-A1) unlocks 5 (BEAT-TEXT-FILL, DATA-FIND, SCENE-CREATE, UNIT-AUDIO-PASS, UNIT-JSON)
- SCHEMA-CHANGE (json/production) unlocks 5 (BEAT-CHOREO-ADD, SCENE-CREATE, SCENE-FILL, SCHEMA-MIGRATE, UNIT-SYNC-PDF)
- VIDEO-CREATE (json/containers-A0) unlocks 5 (BEAT-CHOREO-ADD, BEAT-CREATE, BEAT-VISUAL-ADD, UNIT-CREATE, UNIT-SCORE)
- BEAT-AUDIO-LINK (json/audio-line) unlocks 4 (BEAT-CHOREO-ADD, BEAT-TEXT-FILL, BEAT-VISUAL-ADD, UNIT-AUDIO-FEEL)
- UNIT-AUDIO-PASS (json/audio-line) unlocks 4 (ASSET-PACK, AUD-VOICE-TAKE, AUD-WORD-ONSETS, JSON-REVIEW)
- UNIT-CREATE (json/containers-A0) unlocks 4 (BEAT-CREATE, PDF-SEGMENT, SCENE-CREATE, UNIT-JSON)
- BEAT-TEXT-FILL (json/production) unlocks 3 (AUD-VOICE-TAKE, AUD-WORD-ONSETS, BEAT-AUDIO-LINK)
- SCHEMA-MIGRATE (json/production) unlocks 3 (SCENE-CREATE, SCENE-FILL, UNIT-SYNC-PDF)
- UNIT-SCORE (json/unit-readiness) unlocks 3 (REV-PHONE-WATCH, UNIT-FINAL100, UNIT-STAMP80)
- BEAT-VISUAL-ADD (json/visual-line-asset-ready) unlocks 2 (BEAT-CHOREO-ADD, UNIT-AUDIO-POLISH)
- JSON-CHECK (json/review) unlocks 2 (REV-CHECK-ALL, UNIT-SCORE)
- SCENE-CREATE (json/production) unlocks 2 (SCENE-FILL, UNIT-FILL-PDF)
- SCHEMA-DIAGNOSE (json/schema) unlocks 2 (OPS-INFRA-REPAIR, SCHEMA-CHANGE)
- UNIT-JSON (json/unit-readiness) unlocks 2 (REV-CUT-CHECK, UNIT-SCORE)
- UNIT-STAMP80 (json/hadi-gate) unlocks 2 (UNIT-APPLY, UNIT-AUDIO-POLISH)
- BEAT-CHOREO-ADD (json/visual-line-asset-ready) unlocks 1 (UNIT-AUDIO-POLISH)
- SCENE-FILL (json/visual-line-pdf-ready) unlocks 1 (BEAT-VISUAL-ADD)
- UNIT-APPLY (json/production) unlocks 1 (UNIT-FINAL100)
- UNIT-AUDIO-FEEL (json/audio-line) unlocks 1 (JSON-REVIEW)
- UNIT-AUDIO-POLISH (json/production) unlocks 1 (UNIT-FINAL100)
- ASSET-RELINK (json/assets) unlocks 0
- JSON-REVIEW (json/review) unlocks 0
- UNIT-FILL-PDF (json/production) unlocks 0
- UNIT-SYNC-PDF (json/production) unlocks 0
- UNIT-TRANSITION (json/production) unlocks 0
- REV-GATE-BUILD (review/gate) unlocks 5 (MG-EFFECT, MG-ELEMENT, MG-LABEL, MG-RIG, OPS-INFRA-REPAIR)
- REV-ROW (review/row) unlocks 1 (REV-SAMPLE)
- REV-CHECK-ALL (review/readiness) unlocks 0
- REV-CUT-CHECK (review/cut) unlocks 0
- REV-FRAME-PROOF (review/frame) unlocks 0
- REV-PHONE-WATCH (review/playback) unlocks 0
- REV-SAMPLE (review/readiness) unlocks 0
- FINAL-CAPTURE (delivery/delivery) unlocks 3 (CAPTURE-JOIN, CAPTURE-UNIT, PUBLISH-PACK)
- LIVE-PROMOTE (delivery/delivery) unlocks 3 (FINAL-CAPTURE, PUBLISH-PACK, RUNTIME-TRIM)
- AB-BUILD (ab/build) unlocks 2 (AB-FORK, AB-PICK)
- AB-SPEC (ab/readiness) unlocks 2 (AB-BUILD, AB-FORK)
- CAPTURE-UNIT (delivery/delivery) unlocks 2 (CAPTURE-JOIN, FINAL-CAPTURE)
- SYS-LENS (system/lens) unlocks 2 (OPS-INFRA-REPAIR, OPS-SELF-MAINT)
- AB-PICK (ab/pick) unlocks 1 (AB-RETIRE)
- AD-HOC (system/adhoc) unlocks 1 (OPS-INFRA-REPAIR)
- CAPTURE-JOIN (delivery/delivery) unlocks 1 (FINAL-CAPTURE)
- RUNTIME-TRIM (delivery/delivery) unlocks 1 (FINAL-CAPTURE)
- AB-FORK (ab/readiness) unlocks 0
- AB-RETIRE (ab/readiness) unlocks 0
- PUBLISH-PACK (delivery/delivery) unlocks 0
