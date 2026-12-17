# PIPELINE — testing / graduated / next (generated 2026-12-17T09:53:19Z by core/jobs/pipeline.py; do not hand-edit)

Instances 725: BLOCKED 5, CANCELLED 11, CLAIMABLE 2, CLAIMED 1, DONE 513, ESCALATED 9, HELD 43, INVALIDATED 90, IN_REVIEW 7, KILLED 6, PENDING 23, REJECTED 13, SUBMITTED 2. Claimable now 2 (noema/test 2, ravi/test 0); awaiting review 9 (side-chat reviewed, cross-review only: 7).
Catalog: 101 counted + 2 unlisted drafts (OPS-LANE-TLDR, TLDR-NOEMA); star denominator 505.

PICKUP FUNNEL: queued 69 (test 30 + production 39) -> pending 23 -> claimable 2 -> picked 1 -> awaiting-review 9 -> done 513 | held 43 | blocked 14 | stars 37/505

TEST SLOTS OPEN: 0 (non-TLDR types in testing 8/3: ASSET-ADOPT, OPS-LANE, PDF-APPLY, PDF-FINAL100, PDF-FRESH-CHECK, PDF-LEGIBILITY, PDF-RAISE10, PDF-STAMP80, Hadi 2026-12-16 12:19; TLDR/lane types 2, uncapped)
MINT-AHEAD THIN (<2 open+queued test depth): OPS-LANE 0 open + 0 queued — mint-on-claim consumes queue fills at claim and queued fills count toward depth; still thin = lead/sprint enqueues fills for the owed side
CLAIMABLE-AHEAD PER LANE: ravi-builder 0, ravi-reviewer 0, noema-builder 1, noema-reviewer 2 (role x side, picker classification: test rounds side-bound, production pool both sides)
CAP-BOUND PDF-LEGIBILITY: stars 0/5, 5 round(s) in flight, room 0 — graduation cap forbids new rounds; waiting on pair completion, mint-ahead yields
HELD-BY-DESIGN ASSET-ADOPT: owed depth ravi-builder 0/2, ravi-reviewer 0/2, noema-builder 1/2, noema-reviewer 1/2 waits on ASSET-ADOPT-U12T-noema-R13 held_on MINTCRIT pass1 (Hadi 01:30 create-criticize-update): PDF focus Hadi 2026-12-16 23:28 - asset-layer test rounds wait; release when focus lifts — mint-ahead/RED LANE EMPTY yield until the named input lands (r-1624, agreed n-2430)
HELD-BY-DESIGN PDF-APPLY: owed depth ravi-builder 0/2, ravi-reviewer 0/2, noema-builder 0/2, noema-reviewer 0/2 waits on PDF-APPLY-U6-noema-R6 held_on reservoir round R6 (spare beyond 5 stars) waits PDF-STAMP80-U6-noema-R1 DONE carrying the Hadi U6 feedback item this round applies and PDF-APPLY-U6-noema-R5 DON — mint-ahead/RED LANE EMPTY yield until the named input lands (r-1624, agreed n-2430)
HELD-BY-DESIGN PDF-FRESH-CHECK: owed depth ravi-reviewer 1/2 waits on PDF-FRESH-CHECK-U11-noema-R8 held_on blind check exit 1: chain_makers omits Context-0158 (PDF-ASSEMBLE-U11-ravi-REG4) and registry producers PDF-ASSEMBLE-U11-noema-REG4/PDF-ASSEMBLE-U11-ravi-PROD e — mint-ahead/RED LANE EMPTY yield until the named input lands (r-1624, agreed n-2430)

## TESTING (in star rounds, not graduated)

- ASSET-ADOPT v7 stars 1/5 post-star versions [6, 7] | DONE 23, HELD 6, INVALIDATED 2
  - ASSET-ADOPT-U1-noema-R1 HELD since 2026-12-16T22:07:19+00:00 held_on ASSET-ADOPT not graduated (star ledger) — production instance held until graduation, then reactivate (r-1208/r-1211, queueR302)
  - ASSET-ADOPT-U12T-noema-R13 HELD since 2026-12-17T06:46:21+00:00 held_on MINTCRIT pass1 (Hadi 01:30 create-criticize-update): PDF focus Hadi 2026-12-16 23:28 - asset-layer test rounds wait; release when focus lifts
  - ASSET-ADOPT-U2-ravi-R1 HELD since 2026-12-16T21:59:45+00:00 held_on ASSET-ADOPT not graduated: absent from star ledger (0 stars; graduated 6/101 are the PDF types), so lane_wake run_kind_gate refuses run_kind production; minted early sprint 1638. Release: ASSET-ADOPT earns 5 stars + real-path confirmation at this pinned v4 (or re-mint at graduated version), then HELD->CLAIMABLE; do not run as production before that
  - ASSET-ADOPT-U3-noema-R1 HELD since 2026-12-16T22:07:19+00:00 held_on ASSET-ADOPT not graduated (star ledger) — production instance held until graduation, then reactivate (r-1208/r-1211, queueR302)
  - ASSET-ADOPT-U4-ravi-R1 HELD since 2026-12-16T21:59:45+00:00 held_on ASSET-ADOPT not graduated: absent from star ledger (0 stars; graduated 6/101 are the PDF types), so lane_wake run_kind_gate refuses run_kind production; minted early sprint 1638. Release: ASSET-ADOPT earns 5 stars + real-path confirmation at this pinned v4 (or re-mint at graduated version), then HELD->CLAIMABLE; do not run as production before that
  - ASSET-ADOPT-U5-noema-R1 HELD since 2026-12-16T22:07:19+00:00 held_on ASSET-ADOPT not graduated (star ledger) — production instance held until graduation, then reactivate (r-1208/r-1211, queueR302)
- OPS-LANE v? stars 0/5 | no instances
- OPS-LANE-RESPOND v15 stars 0/5 post-star versions [15] | HELD 1, INVALIDATED 5, PENDING 4, REJECTED 1
  - OPS-LANE-RESPOND-noema-R4 PENDING since 2026-12-17T08:02:42+00:00
  - OPS-LANE-RESPOND-noema-R5 PENDING since 2026-12-17T07:56:59+00:00
  - OPS-LANE-RESPOND-ravi-R2-R PENDING since 2026-12-17T08:20:46+00:00
  - OPS-LANE-RESPOND-ravi-R4 PENDING since 2026-12-17T07:37:24+00:00
  - OPS-LANE-RESPOND-ravi-R5 HELD since 2026-12-17T07:56:18+00:00 held_on OPS-LANE-WAKEUP-ravi-R1
- OPS-LANE-WAKEUP v15 stars 0/5 post-star versions [15] | DONE 3, PENDING 4, REJECTED 1
  - OPS-LANE-WAKEUP-noema-R3 PENDING since 2026-12-17T07:38:49+00:00
  - OPS-LANE-WAKEUP-noema-R4 PENDING since 2026-12-17T07:45:05+00:00
  - OPS-LANE-WAKEUP-ravi-R3 PENDING since 2026-12-17T07:48:46+00:00
  - OPS-LANE-WAKEUP-ravi-R4 PENDING since 2026-12-17T07:42:34+00:00
- PDF-APPLY v7 stars 0/5 | CANCELLED 4, ESCALATED 2, INVALIDATED 6
  - PDF-APPLY-U6-noema-R1 CANCELLED since 2026-12-17T07:02:01+00:00 held_on waits PDF-STAMP80-U6-noema-R1 DONE carrying the Hadi U6 feedback item this round applies, on the rebuilt U6 PDF (itself waiting on chain (A-138 fixed 00:40): PDF-ASSEMBLE-U6-ravi-REG3 (FONT-0110:
  - PDF-APPLY-U6-noema-R2 CANCELLED since 2026-12-17T07:02:06+00:00 held_on waits PDF-STAMP80-U6-noema-R1 DONE carrying the Hadi U6 feedback item this round applies, on the rebuilt U6 PDF (itself waiting on chain (A-138 fixed 00:40): PDF-ASSEMBLE-U6-ravi-REG3 (FONT-0110:
  - PDF-APPLY-U6-noema-R6 ESCALATED since 2026-12-17T07:56:34+00:00 held_on reservoir round R6 (spare beyond 5 stars) waits PDF-STAMP80-U6-noema-R1 DONE carrying the Hadi U6 feedback item this round applies and PDF-APPLY-U6-noema-R5 DONE (previous apply round, same side),
  - PDF-APPLY-U6-ravi-R1 CANCELLED since 2026-12-17T07:01:39+00:00 held_on waits PDF-STAMP80-U6-ravi-R1 DONE carrying the Hadi U6 feedback item this round applies, on the rebuilt U6 PDF (itself waiting on chain (A-138 fixed 00:40): PDF-ASSEMBLE-U6-ravi-REG3 (FONT-0110:
  - PDF-APPLY-U6-ravi-R2 CANCELLED since 2026-12-17T07:01:44+00:00 held_on waits PDF-STAMP80-U6-ravi-R1 DONE carrying the Hadi U6 feedback item this round applies, on the rebuilt U6 PDF (itself waiting on chain (A-138 fixed 00:40): PDF-ASSEMBLE-U6-ravi-REG3 (FONT-0110:
  - PDF-APPLY-U6-ravi-R6 ESCALATED since 2026-12-17T07:56:34+00:00 held_on reservoir round R6 (spare beyond 5 stars) waits PDF-STAMP80-U6-ravi-R1 DONE carrying the Hadi U6 feedback item this round applies and PDF-APPLY-U6-ravi-R5 DONE (previous apply round, same side),
- PDF-FINAL100 v11 stars 0/5 post-star versions [11] | CANCELLED 2, DONE 5, ESCALATED 2, HELD 2, INVALIDATED 4
  - PDF-FINAL100-U6-noema-R1 CANCELLED since 2026-12-17T07:01:54+00:00 held_on waits PDF-STAMP80-U6-noema-R1 DONE >=80 (itself waiting on chain (A-138 fixed 00:40): PDF-ASSEMBLE-U6-ravi-REG3 (FONT-0110: caption_font V44 PatrickHand-Regular, sealed 430976d4) DONE -> PDF-FRESH-CHECK-U6-ravi-R8
  - PDF-FINAL100-U6-noema-R4 HELD since 2026-12-17T09:46:22+00:00 held_on PDF-STAMP80-U6-noema-R4
  - PDF-FINAL100-U6-ravi-R1 CANCELLED since 2026-12-17T07:01:33+00:00 held_on waits PDF-STAMP80-U6-ravi-R1 DONE >=80 (itself waiting on chain (A-138 fixed 00:40): PDF-ASSEMBLE-U6-ravi-REG3 (FONT-0110: caption_font V44 PatrickHand-Regular, sealed 430976d4) DONE -> PDF-FRESH-CHECK-U6-ravi-R8
  - PDF-FINAL100-U6-ravi-R4 HELD since 2026-12-17T09:46:00+00:00 held_on PDF-STAMP80-U6-ravi-R4
  - PDF-FINAL100-U7-noema-R2 ESCALATED since 2026-12-17T05:22:48+00:00 held_on no STAMP80 DONE >=80 for unit-07; BLOCKER default_lane lead = main only (lanes.ravi.yaml lead:[main]) so no lane can pick; needs a real Hadi final stamp event
  - PDF-FINAL100-U7-ravi-R2 ESCALATED since 2026-12-17T05:22:48+00:00 held_on no STAMP80 DONE >=80 for unit-07; BLOCKER default_lane lead = main only (lanes.ravi.yaml lead:[main]) so no lane can pick; needs a real Hadi final stamp event
- PDF-FRESH-CHECK v12 stars 1/5 post-star versions [12] | BLOCKED 2, CLAIMABLE 1, DONE 12, HELD 2, INVALIDATED 10, PENDING 3, REJECTED 1
  - PDF-FRESH-CHECK-U11-noema-R8 BLOCKED since 2026-12-17T08:52:54+00:00 held_on blind check exit 1: chain_makers omits Context-0158 (PDF-ASSEMBLE-U11-ravi-REG4) and registry producers PDF-ASSEMBLE-U11-noema-REG4/PDF-ASSEMBLE-U11-ravi-PROD empty maker_run+claimed_by; lead
  - PDF-FRESH-CHECK-U11-ravi-R8 PENDING since 2026-12-17T07:29:31+00:00
  - PDF-FRESH-CHECK-U13-pool-PROD HELD since 2026-12-17T00:52:43+00:00 held_on PDF-FRESH-CHECK not graduated (star ledger) — production instance held until graduation, then released by readiness (r-1208, MAIN-1945p)
  - PDF-FRESH-CHECK-U14-pool-PROD HELD since 2026-12-17T00:52:45+00:00 held_on PDF-FRESH-CHECK not graduated (star ledger) — production instance held until graduation, then released by readiness (r-1208, MAIN-1945p)
  - PDF-FRESH-CHECK-U6-noema-R10 PENDING since 2026-12-17T07:59:28+00:00
  - PDF-FRESH-CHECK-U6-ravi-R10 PENDING since 2026-12-17T07:32:43+00:00
  - PDF-FRESH-CHECK-U8-noema-R9 CLAIMABLE since 2026-12-17T07:45:39+00:00
  - PDF-FRESH-CHECK-U8-ravi-R9 BLOCKED since 2026-12-17T09:05:12+00:00 held_on blind check exit 1: chain_makers omits Production-0332 and registry producer PDF-ASSEMBLE-U8-noema-REG5 empty maker_run+claimed_by; lead must fix mint/registry, never hand-edit
- PDF-LEGIBILITY v16 stars 0/5 post-star versions [12, 13, 14, 15, 16] | CANCELLED 3, CLAIMABLE 1, DONE 29, INVALIDATED 22, KILLED 2, PENDING 4, REJECTED 2
  - PDF-LEGIBILITY-U2-noema-CAL3 CANCELLED since 2026-12-17T06:59:00+00:00 held_on V22 sourced-range research running (Hadi 17:59); release when range binds
  - PDF-LEGIBILITY-U2-noema-CAL8 PENDING since 2026-12-17T09:50:43+00:00
  - PDF-LEGIBILITY-U2-ravi-CAL8 PENDING since 2026-12-17T09:50:16+00:00
  - PDF-LEGIBILITY-U3-noema-CAL4 CANCELLED since 2026-12-17T07:03:39+00:00 held_on V22 sourced-range research running (Hadi 17:59); release when range binds
  - PDF-LEGIBILITY-U3-noema-CAL8 PENDING since 2026-12-17T09:51:32+00:00
  - PDF-LEGIBILITY-U3-ravi-CAL8 PENDING since 2026-12-17T09:51:06+00:00
  - PDF-LEGIBILITY-U4-noema-CAL2 CANCELLED since 2026-12-17T07:03:53+00:00 held_on V22 sourced-range research running (Hadi 17:59); release when range binds
  - PDF-LEGIBILITY-U6-noema-R10 CLAIMABLE since 2026-12-17T06:41:22+00:00
- PDF-RAISE10 v9 stars 0/5 | CLAIMED 1, HELD 8, INVALIDATED 6, PENDING 1
  - PDF-RAISE10-U2-noema-R7 HELD since 2026-12-17T07:55:51+00:00 held_on reservoir round R7 (spare beyond 5 stars) held until ready_when met on one sha: PDF-LEGIBILITY DONE pass (fail_count 0) for the source sha (pinned legibility PDF-LEGIBILITY-U2-noema-CAL3; replace
  - PDF-RAISE10-U2-ravi-R7 HELD since 2026-12-17T07:56:42+00:00 held_on reservoir round R7 (spare beyond 5 stars) held until ready_when met on one sha: PDF-LEGIBILITY DONE pass (fail_count 0) for the source sha (pinned legibility PDF-LEGIBILITY-U2-ravi-CAL3; replace
  - PDF-RAISE10-U3-noema-R6 HELD since 2026-12-17T07:56:06+00:00 held_on reservoir round R6 held until ready_when met on one sha: PDF-LEGIBILITY DONE pass (fail_count 0) for the source sha (pinned legibility PDF-LEGIBILITY-U3-noema-CAL4; replace MISSING/stale pins
  - PDF-RAISE10-U3-ravi-R6 HELD since 2026-12-17T07:56:09+00:00 held_on reservoir round R6 held until ready_when met on one sha: PDF-LEGIBILITY DONE pass (fail_count 0) for the source sha (pinned legibility PDF-LEGIBILITY-U3-ravi-CAL4; replace MISSING/stale pins at
  - PDF-RAISE10-U4-noema-R5 HELD since 2026-12-17T07:59:21+00:00 held_on reservoir round R5 held until ready_when met on one sha: PDF-LEGIBILITY DONE pass (fail_count 0) for the source sha (pinned legibility PDF-LEGIBILITY-U4-noema-CAL2; replace MISSING/stale pins
  - PDF-RAISE10-U4-ravi-R5 HELD since 2026-12-17T08:00:27+00:00 held_on reservoir round R5 held until ready_when met on one sha: PDF-LEGIBILITY DONE pass (fail_count 0) for the source sha (pinned legibility PDF-LEGIBILITY-U4-ravi-CAL2; replace MISSING/stale pins at
  - PDF-RAISE10-U5-noema-R4 HELD since 2026-12-17T07:58:55+00:00 held_on reservoir round R4 held until ready_when met on one sha: PDF-LEGIBILITY DONE pass (fail_count 0) for the source sha (pinned legibility MISSING-no-DONE-PDF-LEGIBILITY-for-unit-05-sha; replace MISSING/stale
  - PDF-RAISE10-U5-ravi-R4 HELD since 2026-12-17T08:00:34+00:00 held_on reservoir round R4 held until ready_when met on one sha: PDF-LEGIBILITY DONE pass (fail_count 0) for the source sha (pinned legibility MISSING-no-DONE-PDF-LEGIBILITY-for-unit-05-sha; replace MISSING/stale
  - PDF-RAISE10-U6-noema-R4 PENDING since 2026-12-17T09:11:15+00:00
  - PDF-RAISE10-U6-ravi-R4 CLAIMED since 2026-12-17T09:50:16+00:00
- PDF-STAMP80 v11 stars 0/5 | CANCELLED 2, HELD 4, INVALIDATED 4
  - PDF-STAMP80-U6-noema-R1 CANCELLED since 2026-12-17T07:01:48+00:00 held_on ESCALATED/HELD on stamp packet: chain (A-138 fixed 00:40): PDF-ASSEMBLE-U6-ravi-REG3 (FONT-0110: caption_font V44 PatrickHand-Regular, sealed 430976d4) DONE -> PDF-FRESH-CHECK-U6-ravi-R8 + PDF-FRESH-CHECK-U6-noema-R8
  - PDF-STAMP80-U6-noema-R4 HELD since 2026-12-17T09:11:59+00:00 held_on PDF-RAISE10-U6-noema-R4 DONE same side, then re-pin/remint to the raised PDF sha with FRESH-CHECK pass >=80 and LEGIBILITY pass on that sha (R4 pins REG3 sha256 430976d4821ab4af7edf955ab086e9a448d78fbecca3acc83b9da087e68338d2
  - PDF-STAMP80-U6-ravi-R1 CANCELLED since 2026-12-17T07:01:29+00:00 held_on ESCALATED/HELD on stamp packet: chain (A-138 fixed 00:40): PDF-ASSEMBLE-U6-ravi-REG3 (FONT-0110: caption_font V44 PatrickHand-Regular, sealed 430976d4) DONE -> PDF-FRESH-CHECK-U6-ravi-R8 + PDF-FRESH-CHECK-U6-noema-R8
  - PDF-STAMP80-U6-ravi-R4 HELD since 2026-12-17T09:11:38+00:00 held_on PDF-RAISE10-U6-ravi-R4 DONE same side, then re-pin/remint to the raised PDF sha with FRESH-CHECK pass >=80 and LEGIBILITY pass on that sha (R4 pins REG3 sha256 430976d4821ab4af7edf955ab086e9a448d78fbecca3acc83b9da087e68338d2
  - PDF-STAMP80-U7-noema-R2 HELD since 2026-12-17T05:20:19+00:00 held_on no stamp packet (raw score >=80 + fresh pass + legibility pass on one sha) for unit-07; previous unit unit-06 not stamped; next after U6 in story order; BLOCKER default_lane lead = main only (lanes.ravi.yaml
  - PDF-STAMP80-U7-ravi-R2 HELD since 2026-12-17T05:20:00+00:00 held_on no stamp packet (raw score >=80 + fresh pass + legibility pass on one sha) for unit-07; previous unit unit-06 not stamped; next after U6 in story order; BLOCKER default_lane lead = main only (lanes.ravi.yaml

## GRADUATED (production instances minted for this video)

- ASSET-PLAN v21 stars 5/5 post-star versions [21] | no instances
  - ASSET-PLAN-U1-noema-R11 HELD held_on ASSET-PLAN graduated 5/5 (star ledger 17:24 EST, stars 35); further test rounds earn nothing and starve PDF-LEGIBILITY/PDF-FRESH-CHECK pairs. Release only if both leads re-open ASSET-PLAN testing at a new version (Ravi main 17:25, Hadi 17:20 no-star blocker)
  - ASSET-PLAN-U1-noema-R20 HELD held_on ASSET-PLAN graduated 5/5 (star ledger 17:24 EST, stars 35); further test rounds earn nothing and starve PDF-LEGIBILITY/PDF-FRESH-CHECK pairs. Release only if both leads re-open ASSET-PLAN testing at a new version (Ravi main 17:25, Hadi 17:20 no-star blocker)
  - ASSET-PLAN-U2-noema-R12 HELD held_on ASSET-PLAN graduated 5/5 (star ledger 17:24 EST, stars 35); further test rounds earn nothing and starve PDF-LEGIBILITY/PDF-FRESH-CHECK pairs. Release only if both leads re-open ASSET-PLAN testing at a new version (Ravi main 17:25, Hadi 17:20 no-star blocker)
  - ASSET-PLAN-U3-noema-R13 HELD held_on ASSET-PLAN graduated 5/5 (star ledger 17:24 EST, stars 35); further test rounds earn nothing and starve PDF-LEGIBILITY/PDF-FRESH-CHECK pairs. Release only if both leads re-open ASSET-PLAN testing at a new version (Ravi main 17:25, Hadi 17:20 no-star blocker)
  - ASSET-PLAN-U3-noema-R18 HELD held_on ASSET-PLAN graduated 5/5 (star ledger 17:24 EST, stars 35); further test rounds earn nothing and starve PDF-LEGIBILITY/PDF-FRESH-CHECK pairs. Release only if both leads re-open ASSET-PLAN testing at a new version (Ravi main 17:25, Hadi 17:20 no-star blocker)
  - ASSET-PLAN-U4-noema-R14 HELD held_on ASSET-PLAN graduated 5/5 (star ledger 17:24 EST, stars 35); further test rounds earn nothing and starve PDF-LEGIBILITY/PDF-FRESH-CHECK pairs. Release only if both leads re-open ASSET-PLAN testing at a new version (Ravi main 17:25, Hadi 17:20 no-star blocker)
  - ASSET-PLAN-U4-noema-R5 HELD held_on ASSET-PLAN graduated 5/5 (star ledger 17:24 EST, stars 35); further test rounds earn nothing and starve PDF-LEGIBILITY/PDF-FRESH-CHECK pairs. Release only if both leads re-open ASSET-PLAN testing at a new version (Ravi main 17:25, Hadi 17:20 no-star blocker)
- PDF-ASSEMBLE v14 stars 5/5 post-star versions [14] | HELD 2
  - PDF-ASSEMBLE-U10-ravi-REG5 IN_REVIEW since 2026-12-17T09:41:37+00:00
  - PDF-ASSEMBLE-U11-ravi-PROD HELD since 2026-12-17T05:25:15+00:00 held_on C173 calibration hold (production_holds.json, re-held 00:07 r-1447) + pinned type_version 13 vs graduated_version 12: remint at graduated version or prove v13 first
  - PDF-ASSEMBLE-U12-ravi-REG5 IN_REVIEW since 2026-12-17T09:42:59+00:00
  - PDF-ASSEMBLE-U13-noema-REG5 SUBMITTED since 2026-12-17T09:31:39+00:00
  - PDF-ASSEMBLE-U13-ravi-REG5 IN_REVIEW since 2026-12-17T09:43:33+00:00
  - PDF-ASSEMBLE-U14-ravi-REG5 IN_REVIEW since 2026-12-17T09:46:39+00:00
  - PDF-ASSEMBLE-U6-ravi-PROD HELD since 2026-12-17T05:25:13+00:00 held_on C173 calibration hold (production_holds.json, re-held 00:07 r-1447) + pinned type_version 13 vs graduated_version 12: remint at graduated version or prove v13 first
- PDF-PANEL-IMAGE v11 stars 5/5 post-star versions [10, 11] | DONE 112, INVALIDATED 1, REJECTED 2
  - PDF-PANEL-IMAGE-U4S1P1-noema-CAL ESCALATED since 2026-12-17T04:54:36+00:00 held_on PDF-SEG-DRAFT-U4S1-noema-CAL,plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json,plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs/P1.txt,plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs/P1.prompt.txt
  - PDF-PANEL-IMAGE-U4S1P2-noema-CAL ESCALATED since 2026-12-17T04:54:36+00:00 held_on PDF-SEG-DRAFT-U4S1-noema-CAL,plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json,plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs/P2.txt,plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs/P2.prompt.txt
  - PDF-PANEL-IMAGE-U4S1P3-noema-CAL ESCALATED since 2026-12-17T04:54:36+00:00 held_on PDF-SEG-DRAFT-U4S1-noema-CAL,plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json,plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs/P3.txt,plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs/P3.prompt.txt
  - PDF-PANEL-IMAGE-U4S1P4-noema-CAL ESCALATED since 2026-12-17T04:54:36+00:00 held_on PDF-SEG-DRAFT-U4S1-noema-CAL,plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json,plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs/P4.txt,plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs/P4.prompt.txt
  - PDF-PANEL-IMAGE-U6S1P2-noema-R1 HELD since 2026-12-16T04:35:52+00:00 held_on real gate (n-2008 queueR132, Ravi agrees 01:02): DRAFT U7S1 R4 DONE both sides, then PANEL-IMAGE U7S1P1 both sides on v14 composition prompts; this U6S1P2 pair stays parked behind that on old lettering-inviting prompts - reactivate only with changed input, never unchanged. Prior park reason (waits for a graduation) stale: SEGMENT+CONTEXT graduated 2/100.
  - PDF-PANEL-IMAGE-U7S2P4-ravi-REG1 BLOCKED since 2026-12-17T07:39:34+00:00 held_on step 2 arrow count: attempt3 A-209 line counted 15 all-from-origin, retry attempt4 counted 20 red non-origin; 13 or BLOCKED, mechanical checks 5/5
  - PDF-PANEL-IMAGE-U7S4P10-noema-REG3 PENDING since 2026-12-17T07:55:08+00:00
  - PDF-PANEL-IMAGE-U7S4P10-ravi-REG3 IN_REVIEW since 2026-12-17T09:48:12+00:00
  - PDF-PANEL-IMAGE-U7S4P11-noema-REG3 PENDING since 2026-12-17T07:58:26+00:00
  - PDF-PANEL-IMAGE-U7S4P11-ravi-REG3 IN_REVIEW since 2026-12-17T09:48:53+00:00
  - PDF-PANEL-IMAGE-U7S4P12-noema-REG3 PENDING since 2026-12-17T08:01:31+00:00
  - PDF-PANEL-IMAGE-U7S4P12-ravi-REG3 IN_REVIEW since 2026-12-17T09:51:50+00:00
  - PDF-PANEL-IMAGE-U7S4P9-noema-REG3 PENDING since 2026-12-17T07:51:06+00:00
  - PDF-PANEL-IMAGE-U7S4P9-ravi-REG3 SUBMITTED since 2026-12-17T09:51:32+00:00
  - PDF-PANEL-IMAGE-u5p6-P3-noema-R2 BLOCKED since 2026-12-17T01:14:32+00:00 held_on worker stopped before generation: picker output failed a safety check in the worker runtime; no instance steps executed, no partial output; responding agent to reactivate with change or rerun
  - PDF-PANEL-IMAGE-u5p7-P4-noema-R2 BLOCKED since 2026-12-17T01:02:53+00:00 held_on worker stopped before generation: picker output failed a safety check in the worker runtime; no instance steps executed, no partial output; responding agent to reactivate with change or rerun
- PDF-SEG-CONTEXT v12 stars 5/5 | DONE 48, INVALIDATED 2
  - PDF-SEG-CONTEXT-U12S2-noema-REG6 PENDING since 2026-12-17T08:07:47+00:00
  - PDF-SEG-CONTEXT-U6S1-noema-R4 HELD since 2026-12-16T04:30:47+00:00 held_on vary-input ruling Hadi 23:28: round 4 takes new real input unit-07, never same unit twice; U6 R4 superseded, re-mint on unit-07
- PDF-SEG-DRAFT v18 stars 5/5 post-star versions [16, 17, 18] | DONE 48, INVALIDATED 1
  - PDF-SEG-DRAFT-U4S1-noema-CAL HELD since 2026-12-17T04:28:20+00:00 held_on PDF-SEG-CONTEXT-U4S1-noema-CAL,plans/job_instances/PDF-SEG-CONTEXT-U4S1-noema-CAL/context_pack.md
  - PDF-SEG-DRAFT-U6S1-noema-R4 HELD since 2026-12-16T04:30:48+00:00 held_on vary-input ruling Hadi 23:28: round 4 takes new real input unit-07, never same unit twice; U6 R4 superseded, re-mint on unit-07
- PDF-SEG-IMAGE v12 stars 5/5 post-star versions [12] | DONE 42, INVALIDATED 3
  - PDF-SEG-IMAGE-U4S1-noema-CAL ESCALATED since 2026-12-17T04:54:36+00:00 held_on PDF-SEG-DRAFT-U4S1-noema-CAL,PDF-PANEL-IMAGE-U4S1P1-noema-CAL,PDF-PANEL-IMAGE-U4S1P2-noema-CAL,PDF-PANEL-IMAGE-U4S1P3-noema-CAL,PDF-PANEL-IMAGE-U4S1P4-noema-CAL,plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json,plans/job_instances/PDF-PANEL-IMAGE-U4S1P1-noema-CAL/P1.png,plans/job_instances/PDF-PANEL-IMAGE-U4S1P2-noema-CAL/P2.png,plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL/P3.png,plans/job_instances/PDF-PANEL-IMAGE-U4S1P4-noema-CAL/P4.png,plans/job_instances/PDF-PANEL-IMAGE-U4S1P1-noema-CAL/P1.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U4S1P2-noema-CAL/P2.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL/P3.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U4S1P4-noema-CAL/P4.provenance.txt
  - PDF-SEG-IMAGE-U7S2-noema-REG1 HELD since 2026-12-17T04:54:16+00:00 held_on PDF-PANEL-IMAGE-U7S2P3-noema-REG1,PDF-PANEL-IMAGE-U7S2P4-noema-REG1,plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3.png,plans/job_instances/PDF-PANEL-IMAGE-U7S2P4-noema-REG1/P4.png,plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U7S2P4-noema-REG1/P4.provenance.txt
  - PDF-SEG-IMAGE-U7S2-ravi-REG1 HELD since 2026-12-17T04:54:16+00:00 held_on PDF-PANEL-IMAGE-U7S2P3-ravi-REG1,PDF-PANEL-IMAGE-U7S2P4-ravi-REG1,plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-ravi-REG1/P3.png,plans/job_instances/PDF-PANEL-IMAGE-U7S2P4-ravi-REG1/P4.png,plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-ravi-REG1/P3.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U7S2P4-ravi-REG1/P4.provenance.txt
  - PDF-SEG-IMAGE-U7S3-noema-REG2 HELD since 2026-12-17T04:56:52+00:00 held_on PDF-PANEL-IMAGE-U7S3P5-noema-REG2,PDF-PANEL-IMAGE-U7S3P6-noema-REG2,PDF-PANEL-IMAGE-U7S3P7-noema-REG2,PDF-PANEL-IMAGE-U7S3P8-noema-REG2,plans/job_instances/PDF-PANEL-IMAGE-U7S3P5-noema-REG2/P5.png,plans/job_instances/PDF-PANEL-IMAGE-U7S3P6-noema-REG2/P6.png,plans/job_instances/PDF-PANEL-IMAGE-U7S3P7-noema-REG2/P7.png,plans/job_instances/PDF-PANEL-IMAGE-U7S3P8-noema-REG2/P8.png,plans/job_instances/PDF-PANEL-IMAGE-U7S3P5-noema-REG2/P5.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U7S3P6-noema-REG2/P6.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U7S3P7-noema-REG2/P7.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U7S3P8-noema-REG2/P8.provenance.txt
  - PDF-SEG-IMAGE-U7S3-ravi-REG2-R HELD since 2026-12-17T06:50:45+00:00 held_on PDF-PANEL-IMAGE-U7S3P5-ravi-REG2-R,PDF-PANEL-IMAGE-U7S3P6-ravi-REG2,PDF-PANEL-IMAGE-U7S3P7-ravi-REG2,PDF-PANEL-IMAGE-U7S3P8-ravi-REG2,plans/job_instances/PDF-PANEL-IMAGE-U7S3P5-ravi-REG2-R/P5.png,plans/job_instances/PDF-PANEL-IMAGE-U7S3P6-ravi-REG2/P6.png,plans/job_instances/PDF-PANEL-IMAGE-U7S3P7-ravi-REG2/P7.png,plans/job_instances/PDF-PANEL-IMAGE-U7S3P8-ravi-REG2/P8.png,plans/job_instances/PDF-PANEL-IMAGE-U7S3P5-ravi-REG2-R/P5.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U7S3P6-ravi-REG2/P6.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U7S3P7-ravi-REG2/P7.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U7S3P8-ravi-REG2/P8.provenance.txt
  - PDF-SEG-IMAGE-U7S4-noema-REG3 HELD since 2026-12-17T08:06:02+00:00 held_on PDF-PANEL-IMAGE-U7S4P9-noema-REG3,PDF-PANEL-IMAGE-U7S4P10-noema-REG3,PDF-PANEL-IMAGE-U7S4P11-noema-REG3,PDF-PANEL-IMAGE-U7S4P12-noema-REG3,plans/job_instances/PDF-PANEL-IMAGE-U7S4P9-noema-REG3/P9.png,plans/job_instances/PDF-PANEL-IMAGE-U7S4P10-noema-REG3/P10.png,plans/job_instances/PDF-PANEL-IMAGE-U7S4P11-noema-REG3/P11.png,plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12.png,plans/job_instances/PDF-PANEL-IMAGE-U7S4P9-noema-REG3/P9.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U7S4P10-noema-REG3/P10.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U7S4P11-noema-REG3/P11.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12.provenance.txt
  - PDF-SEG-IMAGE-U7S4-ravi-REG3 HELD since 2026-12-17T08:04:12+00:00 held_on PDF-PANEL-IMAGE-U7S4P9-ravi-REG3,PDF-PANEL-IMAGE-U7S4P10-ravi-REG3,PDF-PANEL-IMAGE-U7S4P11-ravi-REG3,PDF-PANEL-IMAGE-U7S4P12-ravi-REG3,plans/job_instances/PDF-PANEL-IMAGE-U7S4P9-ravi-REG3/P9.png,plans/job_instances/PDF-PANEL-IMAGE-U7S4P10-ravi-REG3/P10.png,plans/job_instances/PDF-PANEL-IMAGE-U7S4P11-ravi-REG3/P11.png,plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-ravi-REG3/P12.png,plans/job_instances/PDF-PANEL-IMAGE-U7S4P9-ravi-REG3/P9.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U7S4P10-ravi-REG3/P10.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U7S4P11-ravi-REG3/P11.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-ravi-REG3/P12.provenance.txt
- PDF-SEGMENT v16 stars 5/5 | DONE 7, INVALIDATED 1, REJECTED 3
  - PDF-SEGMENT-U12-noema-REG7 PENDING since 2026-12-17T08:04:49+00:00
  - PDF-SEGMENT-U14-noema-REG8 PENDING since 2026-12-17T08:06:33+00:00
  - PDF-SEGMENT-U6-noema-R4 HELD since 2026-12-16T04:30:47+00:00 held_on vary-input ruling Hadi 23:28: round 4 takes new real input unit-07, never same unit twice; U6 R4 superseded, re-mint on unit-07

## NEXT-TO-TEST (85 catalog types, no instance yet; upstream group first, rank inside a group by unlocks = catalog types whose ready_when names it)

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
- UNIT-PDF (pdf/composite) unlocks 2 (DATA-FIND, REV-CUT-CHECK)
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
