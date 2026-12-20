# PIPELINE — testing / graduated / next (generated 2026-12-20T03:29:30Z by core/jobs/pipeline.py; do not hand-edit)

Instances 1328: CANCELLED 34, CLAIMABLE 3, CLAIMED 1, DONE 903, HELD 18, INVALIDATED 306, IN_REVIEW 1, KILLED 21, PENDING 2, REJECTED 38, SUBMITTED 1. Claimable now 3 (noema/test 1, ravi/test 2); awaiting review 2 (side-chat reviewed, cross-review only: 1).
Catalog: 101 counted + 3 unlisted drafts (OPS-LANE-TLDR, TLDR-NOEMA, UNIT-ALIGN); star denominator 505.

PICKUP FUNNEL: queued 0 (test 0 + production 0) -> pending 2 -> claimable 3 -> picked 1 -> awaiting-review 2 -> done 903 | held 18 | blocked 0 | stars 58/505

CATALOG GAP REVIEW DUE (graduated=11): write plan/gap_reviews/GAP-10.md (both leads; 0+ new types, added to the list, never worked straight away; Hadi 2026-12-16 12:40)

TEST SLOTS OPEN: 0 (non-TLDR types in testing 3/3: AB-SPEC, ASSET-ADOPT, UNIT-PDF, Hadi 2026-12-16 12:19; TLDR/lane types 1, uncapped)
MINT-AHEAD OK (every non-TLDR testing type has >=2 open+queued test depth per lane/side, cap-bound types excepted)
CLAIMABLE-AHEAD PER LANE: ravi-builder 2, ravi-reviewer 2, noema-builder 1, noema-reviewer 1 (role x side, picker classification: test rounds side-bound, production pool both sides)
CAP-BOUND ASSET-ADOPT: stars 3/5, 2 round(s) in flight, room 0 — graduation cap forbids new rounds; waiting on pair completion, mint-ahead yields
RED GRADUATED NO PRODUCTION OPS-LANE-WAKEUP: graduated (stars 5/5) with 0 production instances and no active production hold — mint its production pool this run or record a hold in job_types/_plan_jobs/production_holds.json
RED GRADUATED NO PRODUCTION PDF-RAISE10: graduated (stars 5/5) with 0 production instances and no active production hold — mint its production pool this run or record a hold in job_types/_plan_jobs/production_holds.json

## TESTING (in star rounds, not graduated)

- AB-SPEC v3 stars 0/5 | CLAIMABLE 1, CLAIMED 1, IN_REVIEW 1, SUBMITTED 1
  - AB-SPEC-U01-noema-R2 SUBMITTED since 2026-12-20T03:27:43+00:00
  - AB-SPEC-U01-ravi-R2 CLAIMABLE since 2026-12-20T03:20:44+00:00
  - AB-SPEC-U02-noema-R1 CLAIMED since 2026-12-20T03:27:32+00:00
  - AB-SPEC-U02-ravi-R1 IN_REVIEW since 2026-12-20T03:28:59+00:00
- ASSET-ADOPT v7 stars 3/5 | CANCELLED 5, CLAIMABLE 2, DONE 23, INVALIDATED 11, PENDING 2
  - ASSET-ADOPT-U1-noema-R1 CANCELLED since 2026-12-18T08:34:35+00:00 held_on ASSET-ADOPT not graduated (star ledger) — production instance held until graduation, then reactivate (r-1208/r-1211, queueR302)
  - ASSET-ADOPT-U10T-noema-R17 CLAIMABLE since 2026-12-20T03:29:09+00:00
  - ASSET-ADOPT-U10T-ravi-R17 CLAIMABLE since 2026-12-20T03:29:10+00:00
  - ASSET-ADOPT-U2-ravi-R1 CANCELLED since 2026-12-18T08:34:09+00:00 held_on ASSET-ADOPT not graduated: absent from star ledger (0 stars; graduated 6/101 are the PDF types), so lane_wake run_kind_gate refuses run_kind production; minted early sprint 1638. Release: ASSET-ADOPT
  - ASSET-ADOPT-U3-noema-R1 CANCELLED since 2026-12-18T08:34:49+00:00 held_on ASSET-ADOPT not graduated (star ledger) — production instance held until graduation, then reactivate (r-1208/r-1211, queueR302)
  - ASSET-ADOPT-U4-ravi-R1 CANCELLED since 2026-12-18T08:34:22+00:00 held_on ASSET-ADOPT not graduated: absent from star ledger (0 stars; graduated 6/101 are the PDF types), so lane_wake run_kind_gate refuses run_kind production; minted early sprint 1638. Release: ASSET-ADOPT
  - ASSET-ADOPT-U5-noema-R1 CANCELLED since 2026-12-18T08:35:02+00:00 held_on ASSET-ADOPT not graduated (star ledger) — production instance held until graduation, then reactivate (r-1208/r-1211, queueR302)
  - ASSET-ADOPT-U8T-noema-R18 PENDING since 2026-12-20T03:29:11+00:00
  - ASSET-ADOPT-U8T-ravi-R18 PENDING since 2026-12-20T03:28:31+00:00
- OPS-LANE-RESPOND v16 stars 0/5 post-star versions [16] | DONE 22, INVALIDATED 10, REJECTED 8
- UNIT-PDF v12 stars 0/5 post-star versions [11, 12] | CANCELLED 1, HELD 6, INVALIDATED 6
  - UNIT-PDF-U11-noema-R9 HELD since 2026-12-20T00:41:22+00:00 held_on child PDF-STAMP80/PDF-APPLY/PDF-FINAL100 unit-11 instances DONE (composite children not yet done)
  - UNIT-PDF-U11-ravi-R9 HELD since 2026-12-20T00:40:07+00:00 held_on child PDF-STAMP80/PDF-APPLY/PDF-FINAL100 unit-11 instances DONE (composite children not yet done)
  - UNIT-PDF-U6-noema-R2 HELD since 2026-12-18T18:57:14+00:00 held_on FINAL100 gate (refreshed wake0638 answering r-2461, both copies): Hadi stamped unit-06 80 on 2026-12-18 (below-80 premise in prior text stale); unit-06-ravi-v16.pdf is the final-100 candidate awaiting Hadi; composite close requires FINAL100 DONE + all 12 child types DONE
  - UNIT-PDF-U6-ravi-R1 CANCELLED since 2026-12-19T02:47:26+00:00
  - UNIT-PDF-U6-ravi-R2 HELD since 2026-12-18T18:57:13+00:00 held_on FINAL100 gate (refreshed wake0638 answering r-2461, both copies): Hadi stamped unit-06 80 on 2026-12-18 (below-80 premise in prior text stale); unit-06-ravi-v16.pdf is the final-100 candidate awaiting Hadi; composite close requires FINAL100 DONE + all 12 child types DONE
  - UNIT-PDF-U9-noema-R7 HELD since 2026-12-20T00:02:17+00:00 held_on child PDF-STAMP80/PDF-APPLY/PDF-FINAL100 unit-09 instances DONE (composite children not yet done)
  - UNIT-PDF-U9-ravi-R7 HELD since 2026-12-20T00:01:28+00:00 held_on child PDF-STAMP80/PDF-APPLY/PDF-FINAL100 unit-09 instances DONE (composite children not yet done)

## GRADUATED (production instances minted for this video)

- ASSET-PLAN v21 stars 5/5 post-star versions [21] | HELD 3
  - ASSET-PLAN-U6-pool-PROD HELD since 2026-12-20T02:00:27+00:00 held_on ASSET-PLAN not graduated at the pinned/current version (pin v21, type current v21, star ledger graduated v20; post-graduation bump unproven) — held until the pinned version is proven or reminted
  - ASSET-PLAN-U7-pool-PROD HELD since 2026-12-20T02:00:58+00:00 held_on ASSET-PLAN not graduated at the pinned/current version (pin v21, type current v21, star ledger graduated v20; post-graduation bump unproven) — held until the pinned version is proven or reminted
  - ASSET-PLAN-U8-pool-PROD HELD since 2026-12-20T02:01:50+00:00 held_on ASSET-PLAN not graduated at the pinned/current version (pin v21, type current v21, star ledger graduated v20; post-graduation bump unproven) — held until the pinned version is proven or reminted
- OPS-LANE-WAKEUP v15 stars 5/5 | no instances
  - OPS-LANE-WAKEUP-noema-R9 CANCELLED since 2026-12-18T07:33:38+00:00 held_on owner repin plans/job_types/lanes/lanes.ravi.yaml pin 94df39f02405f11b785314a6da9b8c6cca35fbd5 -> 88d53d2ddde951bbec53bf2f27ad3e03eaf8489e with pass3, or delete+remint pair clean; source sha differs
  - OPS-LANE-WAKEUP-ravi-R10 CANCELLED since 2026-12-18T06:53:02+00:00
  - OPS-LANE-WAKEUP-ravi-R10-R CANCELLED since 2026-12-18T06:57:28+00:00
  - OPS-LANE-WAKEUP-ravi-R11 CANCELLED since 2026-12-18T07:15:03+00:00
- PDF-ASSEMBLE v16 stars 5/5 | HELD 4, INVALIDATED 5
  - PDF-ASSEMBLE-U10-pool-PROD HELD since 2026-12-17T18:05:18+00:00 held_on C173 production hold on PDF-ASSEMBLE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-ASSEMBLE-U12-pool-PROD HELD since 2026-12-17T18:05:18+00:00 held_on C173 production hold on PDF-ASSEMBLE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-ASSEMBLE-U13-pool-PROD HELD since 2026-12-17T18:05:18+00:00 held_on C173 production hold on PDF-ASSEMBLE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
  - PDF-ASSEMBLE-U14-pool-PROD HELD since 2026-12-17T18:05:18+00:00 held_on C173 production hold on PDF-ASSEMBLE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
- PDF-FRESH-CHECK v14 stars 5/5 post-star versions [14] | INVALIDATED 2
  - PDF-FRESH-CHECK-U7-noema-R41 CANCELLED since 2026-12-18T12:39:08+00:00
  - PDF-FRESH-CHECK-U7-ravi-R41 CANCELLED since 2026-12-18T12:39:02+00:00
- PDF-LEGIBILITY v18 stars 5/5 post-star versions [18] | DONE 6, INVALIDATED 1
  - PDF-LEGIBILITY-U2-noema-CAL3 CANCELLED since 2026-12-17T06:59:00+00:00 held_on V22 sourced-range research running (Hadi 17:59); release when range binds
  - PDF-LEGIBILITY-U3-noema-CAL4 CANCELLED since 2026-12-17T07:03:39+00:00 held_on V22 sourced-range research running (Hadi 17:59); release when range binds
  - PDF-LEGIBILITY-U4-noema-CAL2 CANCELLED since 2026-12-17T07:03:53+00:00 held_on V22 sourced-range research running (Hadi 17:59); release when range binds
- PDF-PANEL-IMAGE v15 stars 5/5 post-star versions [14, 15] | DONE 112, INVALIDATED 19, REJECTED 2
  - PDF-PANEL-IMAGE-U9S2P5-noema-R58 HELD since 2026-12-20T02:03:17+00:00 held_on U9 PDF build paused pending Hadi sketch confirmation
  - PDF-PANEL-IMAGE-U9S2P5-ravi-R58 HELD since 2026-12-20T02:02:59+00:00 held_on U9 PDF build paused pending Hadi sketch confirmation
  - PDF-PANEL-IMAGE-U9S2P6-noema-R59 HELD since 2026-12-20T02:04:37+00:00 held_on U9 PDF build paused pending Hadi sketch confirmation
  - PDF-PANEL-IMAGE-U9S2P6-ravi-R59 HELD since 2026-12-20T02:03:29+00:00 held_on U9 PDF build paused pending Hadi sketch confirmation
- PDF-RAISE10 v10 stars 5/5 | no instances
- PDF-SEG-CONTEXT v12 stars 5/5 | DONE 50, INVALIDATED 2
  - PDF-SEG-CONTEXT-U12S3-noema-REG58 CANCELLED since 2026-12-20T01:22:05+00:00
  - PDF-SEG-CONTEXT-U12S3-noema-REG60 CANCELLED since 2026-12-20T01:29:42+00:00
  - PDF-SEG-CONTEXT-U12S3-ravi-REG58 CANCELLED since 2026-12-20T01:21:26+00:00
  - PDF-SEG-CONTEXT-U12S3-ravi-REG60 CANCELLED since 2026-12-20T01:28:43+00:00
  - PDF-SEG-CONTEXT-U12S6-noema-REG59 CANCELLED since 2026-12-20T01:23:40+00:00
  - PDF-SEG-CONTEXT-U12S6-ravi-REG59 CANCELLED since 2026-12-20T01:22:46+00:00
  - PDF-SEG-CONTEXT-U12S6-ravi-REG61 CANCELLED since 2026-12-20T01:30:34+00:00
  - PDF-SEG-CONTEXT-U12S7-noema-REG13 CANCELLED since 2026-12-18T01:59:57+00:00
  - PDF-SEG-CONTEXT-U12S7-noema-REG14 CANCELLED since 2026-12-18T02:00:57+00:00
  - PDF-SEG-CONTEXT-U12S7-ravi-REG13 CANCELLED since 2026-12-18T01:59:52+00:00
  - PDF-SEG-CONTEXT-U12S7-ravi-REG14 CANCELLED since 2026-12-18T02:00:51+00:00
- PDF-SEG-DRAFT v21 stars 5/5 | DONE 48, INVALIDATED 3
- PDF-SEG-IMAGE v14 stars 5/5 post-star versions [14] | DONE 42, HELD 1, INVALIDATED 10
  - PDF-SEG-IMAGE-U11S1-pool-PROD HELD since 2026-12-17T18:03:48+00:00 held_on C173 production hold on PDF-SEG-IMAGE (calibration vs approved U1-U5; release: current-version CAL scored by non-maker >=80 + fresh both-lead agreement)
- PDF-SEGMENT v16 stars 5/5 | DONE 9, INVALIDATED 1, REJECTED 3

## NEXT-TO-TEST (83 catalog types, no instance yet; upstream group first, rank inside a group by unlocks = catalog types whose ready_when names it)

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
- CAPTURE-UNIT (delivery/delivery) unlocks 2 (CAPTURE-JOIN, FINAL-CAPTURE)
- SYS-LENS (system/lens) unlocks 2 (OPS-INFRA-REPAIR, OPS-SELF-MAINT)
- AB-PICK (ab/pick) unlocks 1 (AB-RETIRE)
- AD-HOC (system/adhoc) unlocks 1 (OPS-INFRA-REPAIR)
- CAPTURE-JOIN (delivery/delivery) unlocks 1 (FINAL-CAPTURE)
- RUNTIME-TRIM (delivery/delivery) unlocks 1 (FINAL-CAPTURE)
- AB-FORK (ab/readiness) unlocks 0
- AB-RETIRE (ab/readiness) unlocks 0
- PUBLISH-PACK (delivery/delivery) unlocks 0
- PARKED OPS-LANE stars 0/5 | missing input: catalog type file: star_ledger row OPS-LANE 0/5 has no job_types type_id OPS-LANE and no instances (phantom row; OPS-LANE-RESPOND/WAKEUP are the real lane types, uncapped) | owner: star_ledger owner (ledger_fresh/star_ledger.py row hygiene) | release: ledger row removed as phantom, or a real OPS-LANE type file written + cross-reviewed + ASSIGNMENT row
- PARKED PDF-APPLY stars 0/5 | missing input: PDF-STAMP80 instance DONE naming a feedback item + PDF-SEGMENT segments.json + PDF-SEG-IMAGE pages_files + before PDF carrying scene: lines (assembled line): no STAMP80 instance is DONE (U8 stamp adopted from Hadi note, feedback file has no items), direct U8 v36 has no segments/pages/scene-lines and PDF-APPLY v7 has no direct-line form | owner: stamp-chain type owner (direct-line PDF-APPLY amendment like PDF-FINAL100 v12/PDF-STAMP80 v12) or next assembled-line stamp | release: a DONE stamp instance with a named feedback item exists and ready_when inputs verify, or direct-line apply form lands with sha-bound before/after checks
- PARKED PDF-FINAL100 stars 0/5 | missing input: cleanup PDF with pdfscore raw >=99 + fresh PASS on same sha after stamp-80: U8 v36 direct evidence raw 82 (non-maker 83/blind 82, gates pass) refuses ready-pdf stage 100 raw 82 < 99; U6 v16/U7 v17 already FINAL | owner: U8 cleanup line (v36 residuals: floating origin balls P15-P21, P19 hidden arrow, P20 unattached tags) then non-maker+blind rescore | release: direct_score_<sha>.json raw >=99 both scorers sha-bound gates_pass and ready-pdf --stage 100 exits 0
- PARKED PDF-STAMP80 stars 0/5 | missing input: a unit PDF in story order with pdfscore raw >=80, fresh PASS and PDF-LEGIBILITY pass on the same sha, not already stamped: U8 v31 already stamped 80 (v36 raw 82 is cleanup, stage-80 already judged), U9 newest direct v9 Hadi under 20 / pdfscore storyboard raw 91 fresh unverified, U10-U14 raw <=75.8 fresh unverified | owner: U9 PDF line (Hadi ness-ride sketch confirmation 2026-12-19 21:13/21:26, then rebuild + scorers + legibility) | release: ready-pdf --stage 80 exits 0 for the next unit (U9) on its rebuilt sha with legibility DONE pass fail_count 0
