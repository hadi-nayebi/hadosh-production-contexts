# PIPELINE — testing / graduated / next (generated 2026-12-16T20:08:53Z by core/jobs/pipeline.py; do not hand-edit)

Instances 434: BLOCKED 1, CLAIMABLE 12, CLAIMED 2, DONE 373, ESCALATED 1, HELD 11, INVALIDATED 20, KILLED 2, REJECTED 6, SUBMITTED 6. Claimable now 12 (noema/test 10, ravi/test 2); awaiting cross-review 6.
Catalog: 101 counted + 1 unlisted draft (TLDR-NOEMA); star denominator 505.

TEST SLOTS OPEN: 0 (non-TLDR types in testing 3/3: ASSET-PLAN, PDF-FRESH-CHECK, PDF-LEGIBILITY, Hadi 2026-12-16 12:19; TLDR/lane types 2, uncapped)
MINT-AHEAD THIN (<2 open test instances): per-lane owed: ravi-builder ASSET-PLAN 1/2, noema-reviewer PDF-FRESH-CHECK 1/2 — mint-on-claim consumes queue fills at claim; thin with queue 0 = lead/sprint enqueues fills
CLAIMABLE-AHEAD PER LANE: ravi-builder 0, ravi-reviewer 2, noema-builder 9, noema-reviewer 5 (role x side, picker classification: test rounds side-bound, production pool both sides)
RED LANE EMPTY ravi-builder: 0 claimable while rounds owed: ASSET-PLAN (stars 3/5, ravi open test depth 1/2) — mint for ravi-builder this run; another lane's claimable does not feed it
RED GRADUATED NO PRODUCTION PDF-ASSEMBLE: graduated (stars 5/5) with 0 production instances and no active production hold — mint its production pool this run or record a hold in job_types/_plan_jobs/production_holds.json

## TESTING (in star rounds, not graduated)

- ASSET-PLAN v20 stars 3/5 post-star versions [20] | CLAIMABLE 5, CLAIMED 2, DONE 14, KILLED 1, SUBMITTED 1
  - ASSET-PLAN-U1-noema-R11 CLAIMABLE
  - ASSET-PLAN-U1-noema-R7 CLAIMED
  - ASSET-PLAN-U2-noema-R12 CLAIMABLE
  - ASSET-PLAN-U2-noema-R6 CLAIMABLE
  - ASSET-PLAN-U2-ravi-R12 SUBMITTED
  - ASSET-PLAN-U3-noema-R8 CLAIMED
  - ASSET-PLAN-U4-noema-R5 CLAIMABLE
  - ASSET-PLAN-U4-noema-R9 CLAIMABLE
- OPS-LANE-RESPOND v10 stars 0/5 | no instances
- OPS-LANE-TLDR v11 stars 0/5 | no instances
- PDF-FRESH-CHECK v10 stars 0/5 post-star versions [10] | BLOCKED 1, CLAIMABLE 3, HELD 1
  - PDF-FRESH-CHECK-U10-noema-R2 CLAIMABLE
  - PDF-FRESH-CHECK-U10-ravi-R2 HELD held_on superseded by PDF-FRESH-CHECK-U10-ravi-R2-R v10 CLAIMABLE reviewer lane; v9 page-contract BLOCKED closed by replacement, never rerun; engine has no BLOCKED->INVALIDATED path [L:engine] proposed
  - PDF-FRESH-CHECK-U10-ravi-R2-R CLAIMABLE
  - PDF-FRESH-CHECK-U8-ravi-R1-R CLAIMABLE
- PDF-LEGIBILITY v13 stars 0/5 post-star versions [9, 10, 11, 12, 13] | CLAIMABLE 4, DONE 12, HELD 2, INVALIDATED 5, KILLED 1, SUBMITTED 1
  - PDF-LEGIBILITY-U12-noema-R4C CLAIMABLE
  - PDF-LEGIBILITY-U12-ravi-R4V11 HELD held_on superseded by PDF-LEGIBILITY-U12-ravi-R4C at v12 (same pins); v11 cannot seal measure_method, never rerun mixed version
  - PDF-LEGIBILITY-U14-ravi-R3V11 HELD held_on superseded by PDF-LEGIBILITY-U14-ravi-R3C at v12 (same pins); v11 cannot seal measure_method, never rerun mixed version
  - PDF-LEGIBILITY-U2-noema-CAL3 CLAIMABLE
  - PDF-LEGIBILITY-U3-noema-CAL4 CLAIMABLE
  - PDF-LEGIBILITY-U3-ravi-CAL4 SUBMITTED
  - PDF-LEGIBILITY-U4-noema-CAL2 CLAIMABLE

## GRADUATED (production instances minted for this video)

- PDF-ASSEMBLE v13 stars 5/5 | no instances
- PDF-PANEL-IMAGE v8 stars 5/5 | DONE 112, INVALIDATED 1, REJECTED 2
- PDF-SEG-CONTEXT v12 stars 5/5 | DONE 47, INVALIDATED 2
- PDF-SEG-DRAFT v16 stars 5/5 post-star versions [16] | DONE 48, INVALIDATED 1
- PDF-SEG-IMAGE v11 stars 5/5 | DONE 42, INVALIDATED 3
- PDF-SEGMENT v16 stars 5/5 | DONE 7, INVALIDATED 1, REJECTED 3

## NEXT-TO-TEST (89 catalog types, no instance yet; upstream group first, rank inside a group by instances graduation unlocks — set at mint planning)

- OPS-COMMS (ops/comms)
- OPS-CONDENSE (ops/condense)
- OPS-DISPATCH (ops/dispatch)
- OPS-INFRA-REPAIR (ops/infra)
- OPS-INSTANCE-CREATE (ops/readiness)
- OPS-LIAISON-SWEEP (ops/comms)
- OPS-MANIFESTO (ops/reporting)
- OPS-PLAN-DAY (ops/planning)
- OPS-PLAN-HOUR (ops/plan)
- OPS-QUEUE-REPAIR (ops/queue)
- OPS-SELF-MAINT (ops/instruction-layer)
- OPS-TLDR (ops/wake)
- PDF-APPLY (pdf/production)
- PDF-RAISE10 (pdf/pdf-80-path)
- PDF-STAMP80 (pdf/hadi-gate)
- UNIT-PDF (pdf/composite)
- TX-AMEND (transcript/readiness)
- ASSET-ADOPT (asset/readiness)
- ASSET-PACK (asset/pack)
- ASSET-PACK-REVIEW (asset/readiness)
- ASSET-REGISTER (asset/readiness)
- AUD-EAR-VERDICT (asset/audio)
- AUD-EDIT (asset/audio)
- AUD-MUSIC-FIND (asset/audio)
- AUD-SFX-FIND (asset/audio)
- AUD-VOICE-TAKE (asset/audio)
- AUD-WORD-ONSETS (asset/audio)
- BL-ANIMATE (asset/blender)
- BL-LIGHT-CAMERA (asset/blender)
- BL-MATERIAL (asset/blender)
- BL-MODEL (asset/blender)
- BL-STILL (asset/blender)
- DATA-FIND (asset/readiness)
- IMG-EDIT (asset/image)
- IMG-FIND (asset/image)
- IMG-GENERATE (asset/image)
- MG-EFFECT (asset/motion)
- MG-ELEMENT (asset/motion)
- MG-LABEL (asset/motion)
- MG-RIG (asset/motion)
- VID-BLENDER-RENDER (asset/video)
- VID-EDIT (asset/video)
- VID-FIND (asset/found)
- ASSET-RELINK (json/assets)
- BEAT-AUDIO-LINK (json/audio-line)
- BEAT-CHOREO-ADD (json/visual-line-asset-ready)
- BEAT-CREATE (json/containers-A1)
- BEAT-TEXT-FILL (json/production)
- BEAT-VISUAL-ADD (json/visual-line-asset-ready)
- JSON-CHECK (json/review)
- JSON-REVIEW (json/review)
- SCENE-CREATE (json/production)
- SCENE-FILL (json/visual-line-pdf-ready)
- SCHEMA-CHANGE (json/production)
- SCHEMA-DIAGNOSE (json/schema)
- SCHEMA-MIGRATE (json/production)
- UNIT-APPLY (json/production)
- UNIT-AUDIO-FEEL (json/audio-line)
- UNIT-AUDIO-PASS (json/audio-line)
- UNIT-AUDIO-POLISH (json/production)
- UNIT-CREATE (json/containers-A0)
- UNIT-FILL-PDF (json/production)
- UNIT-FINAL100 (json/hadi-gate)
- UNIT-JSON (json/unit-readiness)
- UNIT-SCORE (json/unit-readiness)
- UNIT-STAMP80 (json/hadi-gate)
- UNIT-SYNC-PDF (json/production)
- UNIT-TRANSITION (json/production)
- VIDEO-CREATE (json/containers-A0)
- REV-CHECK-ALL (review/readiness)
- REV-CUT-CHECK (review/cut)
- REV-FRAME-PROOF (review/frame)
- REV-GATE-BUILD (review/gate)
- REV-PHONE-WATCH (review/playback)
- REV-ROW (review/row)
- REV-SAMPLE (review/readiness)
- AB-BUILD (ab/build)
- AB-FORK (ab/readiness)
- AB-PICK (ab/pick)
- AB-RETIRE (ab/readiness)
- AB-SPEC (ab/readiness)
- AD-HOC (system/adhoc)
- CAPTURE-JOIN (delivery/delivery)
- CAPTURE-UNIT (delivery/delivery)
- FINAL-CAPTURE (delivery/delivery)
- LIVE-PROMOTE (delivery/delivery)
- PUBLISH-PACK (delivery/delivery)
- RUNTIME-TRIM (delivery/delivery)
- SYS-LENS (system/lens)
