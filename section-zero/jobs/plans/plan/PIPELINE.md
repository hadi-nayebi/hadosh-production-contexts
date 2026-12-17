# PIPELINE — testing / graduated / next (generated 2026-12-17T01:24:50Z by core/jobs/pipeline.py; do not hand-edit)

Instances 497: BLOCKED 3, DONE 419, HELD 28, INVALIDATED 29, IN_REVIEW 6, KILLED 3, REJECTED 7, SUBMITTED 2. Claimable now 0 (); awaiting review 8 (side-chat reviewed, cross-review only: 6).
Catalog: 101 counted + 1 unlisted draft (TLDR-NOEMA); star denominator 505.

TEST SLOTS OPEN: 0 (non-TLDR types in testing 3/3: ASSET-ADOPT, PDF-FRESH-CHECK, PDF-LEGIBILITY, Hadi 2026-12-16 12:19; TLDR/lane types 2, uncapped)
MINT-AHEAD THIN (<2 open+queued test depth): per-lane owed: noema-builder ASSET-ADOPT 1/2 (open 0 + queued 1), noema-reviewer ASSET-ADOPT 1/2 (open 0 + queued 1), noema-reviewer PDF-FRESH-CHECK 0/2 (open 0 + queued 0) — mint-on-claim consumes queue fills at claim and queued fills count toward depth; still thin = lead/sprint enqueues fills for the owed side
CLAIMABLE-AHEAD PER LANE: ravi-builder 0, ravi-reviewer 0, noema-builder 0, noema-reviewer 0 (role x side, picker classification: test rounds side-bound, production pool both sides)
CAP-BOUND PDF-LEGIBILITY: stars 1/5, 5 round(s) in flight, room -1 — graduation cap forbids new rounds; waiting on pair completion, mint-ahead yields
RED LANE EMPTY noema-builder: 0 claimable while rounds owed: ASSET-ADOPT (stars 1/5, noema open+queued test depth 1/2 = open 0 + queued 1) — mint for noema-builder this run; another lane's claimable does not feed it
RED LANE EMPTY noema-reviewer: 0 claimable while rounds owed: ASSET-ADOPT (stars 1/5, noema open+queued test depth 1/2 = open 0 + queued 1), PDF-FRESH-CHECK (stars 2/5, noema open+queued test depth 0/2 = open 0 + queued 0) — mint for noema-reviewer this run; another lane's claimable does not feed it
RED GRADUATED NO PRODUCTION ASSET-PLAN: graduated (stars 5/5) with 0 production instances and no active production hold — mint its production pool this run or record a hold in job_types/_plan_jobs/production_holds.json

## TESTING (in star rounds, not graduated)

- ASSET-ADOPT v7 stars 1/5 post-star versions [7] | BLOCKED 1, DONE 11, HELD 5, INVALIDATED 2, IN_REVIEW 1, SUBMITTED 1
  - ASSET-ADOPT-U1-noema-R1 HELD held_on ASSET-ADOPT not graduated (star ledger) — production instance held until graduation, then reactivate (r-1208/r-1211, queueR302)
  - ASSET-ADOPT-U2-ravi-R1 HELD held_on ASSET-ADOPT not graduated: absent from star ledger (0 stars; graduated 6/101 are the PDF types), so lane_wake run_kind_gate refuses run_kind production; minted early sprint 1638. Release: ASSET-ADOPT earns 5 stars + real-path confirmation at this pinned v4 (or re-mint at graduated version), then HELD->CLAIMABLE; do not run as production before that
  - ASSET-ADOPT-U3-noema-R1 HELD held_on ASSET-ADOPT not graduated (star ledger) — production instance held until graduation, then reactivate (r-1208/r-1211, queueR302)
  - ASSET-ADOPT-U4-ravi-R1 HELD held_on ASSET-ADOPT not graduated: absent from star ledger (0 stars; graduated 6/101 are the PDF types), so lane_wake run_kind_gate refuses run_kind production; minted early sprint 1638. Release: ASSET-ADOPT earns 5 stars + real-path confirmation at this pinned v4 (or re-mint at graduated version), then HELD->CLAIMABLE; do not run as production before that
  - ASSET-ADOPT-U5-noema-R1 HELD held_on ASSET-ADOPT not graduated (star ledger) — production instance held until graduation, then reactivate (r-1208/r-1211, queueR302)
  - ASSET-ADOPT-U7T-ravi-R8 SUBMITTED
- OPS-LANE-RESPOND v13 stars 0/5 | no instances
- OPS-LANE-TLDR v11 stars 0/5 | no instances
- PDF-FRESH-CHECK v11 stars 2/5 | DONE 6, HELD 2, INVALIDATED 4, IN_REVIEW 2
  - PDF-FRESH-CHECK-U13-pool-PROD HELD held_on PDF-FRESH-CHECK not graduated (star ledger) — production instance held until graduation, then released by readiness (r-1208, MAIN-1945p)
  - PDF-FRESH-CHECK-U14-pool-PROD HELD held_on PDF-FRESH-CHECK not graduated (star ledger) — production instance held until graduation, then released by readiness (r-1208, MAIN-1945p)
- PDF-LEGIBILITY v16 stars 1/5 post-star versions [15, 16] | DONE 15, HELD 6, INVALIDATED 5, KILLED 1
  - PDF-LEGIBILITY-U12-noema-R4C HELD held_on superseded v12 (type at v14); parked queueR305 per r-1230 agreement, drain v13/v14 pairs first
  - PDF-LEGIBILITY-U12-ravi-R4V11 HELD held_on superseded by PDF-LEGIBILITY-U12-ravi-R4C at v12 (same pins); v11 cannot seal measure_method, never rerun mixed version
  - PDF-LEGIBILITY-U14-ravi-R3V11 HELD held_on superseded by PDF-LEGIBILITY-U14-ravi-R3C at v12 (same pins); v11 cannot seal measure_method, never rerun mixed version
  - PDF-LEGIBILITY-U2-noema-CAL3 HELD held_on V22 sourced-range research running (Hadi 17:59); release when range binds
  - PDF-LEGIBILITY-U3-noema-CAL4 HELD held_on V22 sourced-range research running (Hadi 17:59); release when range binds
  - PDF-LEGIBILITY-U4-noema-CAL2 HELD held_on V22 sourced-range research running (Hadi 17:59); release when range binds

## GRADUATED (production instances minted for this video)

- ASSET-PLAN v21 stars 5/5 | no instances
- PDF-ASSEMBLE v13 stars 5/5 | no instances
- PDF-PANEL-IMAGE v9 stars 5/5 post-star versions [9] | DONE 112, INVALIDATED 1, REJECTED 2
- PDF-SEG-CONTEXT v12 stars 5/5 | DONE 47, INVALIDATED 2
- PDF-SEG-DRAFT v18 stars 5/5 post-star versions [16, 17, 18] | DONE 48, INVALIDATED 1
- PDF-SEG-IMAGE v12 stars 5/5 post-star versions [12] | DONE 42, INVALIDATED 3
- PDF-SEGMENT v16 stars 5/5 | DONE 7, INVALIDATED 1, REJECTED 3

## NEXT-TO-TEST (88 catalog types, no instance yet; upstream group first, rank inside a group by unlocks = catalog types whose ready_when names it)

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
- PDF-APPLY (pdf/production) unlocks 2 (PDF-FINAL100, PDF-FRESH-CHECK)
- PDF-STAMP80 (pdf/hadi-gate) unlocks 2 (PDF-APPLY, PDF-RAISE10)
- UNIT-PDF (pdf/composite) unlocks 2 (DATA-FIND, REV-CUT-CHECK)
- PDF-RAISE10 (pdf/pdf-80-path) unlocks 1 (PDF-FRESH-CHECK)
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
