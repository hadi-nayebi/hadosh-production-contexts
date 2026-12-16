# PIPELINE — testing / graduated / next (generated 2026-12-16T17:59:32Z by core/jobs/pipeline.py; do not hand-edit)

Instances 384: CLAIMABLE 6, CLAIMED 2, DONE 341, HELD 8, INVALIDATED 13, REJECTED 6, SUBMITTED 8. Claimable now 6 (noema/test 5, ravi/production 1); awaiting cross-review 8.
# PIPELINE — testing / graduated / next (generated 2026-12-16T18:00:32Z by core/jobs/pipeline.py; do not hand-edit)

# PIPELINE — testing / graduated / next (generated 2026-12-16T18:00:32Z by core/jobs/pipeline.py; do not hand-edit)

Instances 384: CLAIMABLE 6, CLAIMED 1, DONE 341, HELD 8, INVALIDATED 13, REJECTED 6, SUBMITTED 9. Claimable now 6 (noema/test 5, ravi/production 1); awaiting cross-review 9.

TEST SLOTS OPEN: 0 (non-TLDR types in testing 3/3, Hadi 2026-12-16 12:19; TLDR/lane types 2, uncapped)
MINT-AHEAD THIN (<2 open test instances): PDF-ASSEMBLE 1

## TESTING (in star rounds, not graduated)

- ASSET-PLAN v19 stars 0/5 | CLAIMABLE 1, CLAIMED 1, SUBMITTED 4
  - ASSET-PLAN-U3-noema-R1 SUBMITTED
  - ASSET-PLAN-U3-ravi-R1 SUBMITTED
  - ASSET-PLAN-U4-noema-R2 CLAIMED
- ASSET-PLAN v19 stars 0/5 | CLAIMABLE 1, SUBMITTED 5
  - ASSET-PLAN-U3-noema-R1 SUBMITTED
  - ASSET-PLAN-U3-ravi-R1 SUBMITTED
  - ASSET-PLAN-U4-noema-R2 SUBMITTED
  - ASSET-PLAN-U4-ravi-R2 SUBMITTED
  - ASSET-PLAN-U5-noema-R3 CLAIMABLE
  - ASSET-PLAN-U5-ravi-R3 SUBMITTED
- OPS-LANE-RESPOND v9 stars 0/5 | no instances
- OPS-LANE-TLDR v11 stars 0/5 | no instances
- PDF-ASSEMBLE v11 stars 4/5 | DONE 9, SUBMITTED 1
  - PDF-ASSEMBLE-U8-ravi-R5 SUBMITTED
- PDF-LEGIBILITY v10 stars 0/5 | CLAIMABLE 3, DONE 2, SUBMITTED 3
- PDF-LEGIBILITY v11 stars 0/5 | CLAIMABLE 3, DONE 2, SUBMITTED 3
  - PDF-LEGIBILITY-U10-noema-R1 CLAIMABLE
  - PDF-LEGIBILITY-U12-noema-R4 CLAIMABLE
  - PDF-LEGIBILITY-U12-ravi-R4 SUBMITTED
  - PDF-LEGIBILITY-U14-noema-R3 CLAIMABLE
  - PDF-LEGIBILITY-U14-ravi-R3 SUBMITTED
  - PDF-LEGIBILITY-U9-noema-R2 SUBMITTED

## GRADUATED (production instances minted for this video)

- PDF-PANEL-IMAGE v8 stars 5/5 | DONE 113, REJECTED 2
- PDF-SEG-CONTEXT v12 stars 5/5 | CLAIMED 1, DONE 46, INVALIDATED 2
  - PDF-SEG-CONTEXT-U7S4-pool-PROD CLAIMED
- PDF-SEG-DRAFT v15 stars 5/5 post-star versions [15] | CLAIMABLE 1, DONE 45, INVALIDATED 1
  - PDF-SEG-DRAFT-U7S2-ravi-PROD CLAIMABLE
- PDF-SEG-IMAGE v11 stars 5/5 | DONE 42, INVALIDATED 3
- PDF-SEGMENT v16 stars 5/5 | DONE 8, REJECTED 3

## NEXT-TO-TEST (91 catalog types, no instance yet; upstream group first, rank inside a group by instances graduation unlocks — set at mint planning)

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
- PDF-FRESH-CHECK (pdf/pdf-80-path)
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
- TLDR-NOEMA (tldr/tldr)
