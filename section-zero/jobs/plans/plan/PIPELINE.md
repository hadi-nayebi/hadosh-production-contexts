# PIPELINE — testing / graduated / next (generated 2026-12-16T11:21:18Z by core/jobs/pipeline.py; do not hand-edit)

Instances 202: CLAIMABLE 19, CLAIMED 1, DONE 154, HELD 11, INVALIDATED 10, REJECTED 4, SUBMITTED 3. Claimable now 19 (noema/production 4, ravi/production 15); awaiting cross-review 3.
# PIPELINE — testing / graduated / next (generated 2026-12-16T11:19:28Z by core/jobs/pipeline.py; do not hand-edit)

Instances 194: CLAIMABLE 18, DONE 150, HELD 11, INVALIDATED 10, REJECTED 4, SUBMITTED 1. Claimable now 18 (noema/production 4, ravi/production 14); awaiting cross-review 1.

## TESTING (in star rounds, not graduated)

- OPS-LANE-RESPOND v9 stars 0/5 | no instances
- OPS-LANE-TLDR v10 stars 0/5 | no instances
- PDF-SEG-IMAGE v10 stars 3/5 | DONE 7, INVALIDATED 2, REJECTED 1, SUBMITTED 1
  - PDF-SEG-IMAGE-U6S1-noema-R4-R SUBMITTED

## GRADUATED (production instances minted for this video)

- PDF-PANEL-IMAGE v8 stars 5/5 | CLAIMABLE 6, CLAIMED 1, DONE 2, SUBMITTED 1
  - PDF-PANEL-IMAGE-U10S1P1-ravi-PROD SUBMITTED
  - PDF-PANEL-IMAGE-U10S1P2-ravi-PROD CLAIMED
  - PDF-PANEL-IMAGE-U10S1P3-ravi-PROD CLAIMABLE
  - PDF-PANEL-IMAGE-U10S1P4-ravi-PROD CLAIMABLE
- PDF-PANEL-IMAGE v8 stars 5/5 | CLAIMABLE 4, DONE 2
  - PDF-PANEL-IMAGE-U11S1P1-noema-PROD CLAIMABLE
  - PDF-PANEL-IMAGE-U11S1P2-noema-PROD CLAIMABLE
  - PDF-PANEL-IMAGE-U11S1P3-noema-PROD CLAIMABLE
  - PDF-PANEL-IMAGE-U11S2P4-noema-PROD CLAIMABLE
- PDF-SEG-CONTEXT v12 stars 5/5 | CLAIMABLE 1, DONE 42, HELD 1, INVALIDATED 2
  - PDF-SEG-CONTEXT-U9S4-ravi-PROD CLAIMABLE
  - PDF-SEG-CONTEXT-U9S5-ravi-PROD HELD held_on PDF-SEG-CONTEXT-U9S4-ravi-PROD
- PDF-SEG-DRAFT v14 stars 5/5 | CLAIMABLE 12, DONE 29, HELD 2, INVALIDATED 1, SUBMITTED 2
  - PDF-SEG-DRAFT-U14S2-ravi-PROD SUBMITTED
  - PDF-SEG-DRAFT-U14S3-ravi-PROD SUBMITTED
- PDF-SEG-DRAFT v14 stars 5/5 | CLAIMABLE 13, DONE 26, HELD 2, INVALIDATED 1
  - PDF-SEG-DRAFT-U12S5-ravi-PROD CLAIMABLE
  - PDF-SEG-DRAFT-U12S7-ravi-PROD CLAIMABLE
  - PDF-SEG-DRAFT-U14S2-ravi-PROD CLAIMABLE
  - PDF-SEG-DRAFT-U14S3-ravi-PROD CLAIMABLE
  - PDF-SEG-DRAFT-U14S4-ravi-PROD CLAIMABLE
  - PDF-SEG-DRAFT-U6S1-ravi-PROD CLAIMABLE
  - PDF-SEG-DRAFT-U6S2-ravi-PROD CLAIMABLE
  - PDF-SEG-DRAFT-U6S4-ravi-PROD CLAIMABLE
  - PDF-SEG-DRAFT-U8S1-ravi-PROD CLAIMABLE
  - PDF-SEG-DRAFT-U8S2-ravi-PROD CLAIMABLE
  - PDF-SEG-DRAFT-U8S3-ravi-PROD CLAIMABLE
  - PDF-SEG-DRAFT-U8S5-ravi-PROD CLAIMABLE
  - PDF-SEG-DRAFT-U9S3-ravi-PROD CLAIMABLE
  - PDF-SEG-DRAFT-U9S4-ravi-PROD HELD held_on PDF-SEG-CONTEXT-U9S4-ravi-PROD,plans/job_instances/PDF-SEG-CONTEXT-U9S4-ravi-PROD/context_pack.md
  - PDF-SEG-DRAFT-U9S5-ravi-PROD HELD held_on PDF-SEG-CONTEXT-U9S5-ravi-PROD,plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-PROD/context_pack.md
- PDF-SEGMENT v16 stars 5/5 | DONE 8, REJECTED 3

## NEXT-TO-TEST (95 catalog types, no instance yet; upstream group first, rank inside a group by instances graduation unlocks — set at mint planning)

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
- PDF-ASSEMBLE (pdf/production)
- PDF-FRESH-CHECK (pdf/pdf-80-path)
- PDF-LEGIBILITY (pdf/review)
- PDF-RAISE10 (pdf/pdf-80-path)
- PDF-STAMP80 (pdf/hadi-gate)
- UNIT-PDF (pdf/composite)
- TX-AMEND (transcript/readiness)
- ASSET-ADOPT (asset/readiness)
- ASSET-PACK (asset/pack)
- ASSET-PACK-REVIEW (asset/readiness)
- ASSET-PLAN (asset/plan)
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
- GROUP-NAME            # unique, sortable (json                    # transcript|pdf|json|asset|ab|review|delivery|ops|system/containers           # readiness line or medium inside the group)
- LIVE-PROMOTE (delivery/delivery)
- PUBLISH-PACK (delivery/delivery)
- RUNTIME-TRIM (delivery/delivery)
- SYS-LENS (system/lens)
- TLDR-NOEMA (tldr/tldr)
