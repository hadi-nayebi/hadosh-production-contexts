# PIPELINE — testing / graduated / next (generated 2026-12-16T13:13:05Z by core/jobs/pipeline.py; do not hand-edit)

Instances 265: BLOCKED 1, CLAIMABLE 18, CLAIMED 1, DONE 217, HELD 8, INVALIDATED 10, REJECTED 6, SUBMITTED 4. Claimable now 18 (noema/production 7, ravi/production 11); awaiting cross-review 4.
# PIPELINE — testing / graduated / next (generated 2026-12-16T13:12:02Z by core/jobs/pipeline.py; do not hand-edit)

Instances 253: CLAIMABLE 11, CLAIMED 1, DONE 217, HELD 8, INVALIDATED 10, REJECTED 6. Claimable now 11 (noema/production 9, ravi/production 2); awaiting cross-review 0.

## TESTING (in star rounds, not graduated)

- OPS-LANE-RESPOND v9 stars 0/5 | no instances
- OPS-LANE-TLDR v11 stars 0/5 | no instances

## GRADUATED (production instances minted for this video)

- PDF-PANEL-IMAGE v8 stars 5/5 | BLOCKED 1, CLAIMABLE 4, DONE 45, REJECTED 2, SUBMITTED 4
  - PDF-PANEL-IMAGE-U11S3P7-noema-PROD SUBMITTED
- PDF-PANEL-IMAGE v8 stars 5/5 | CLAIMABLE 8, CLAIMED 1, DONE 45, REJECTED 2
  - PDF-PANEL-IMAGE-U11S2P6-noema-PROD CLAIMABLE held_on prompt fix landed upstream queueR221, awaiting reactivate
  - PDF-PANEL-IMAGE-U11S3P7-noema-PROD CLAIMABLE
  - PDF-PANEL-IMAGE-U11S3P8-noema-PROD CLAIMABLE
  - PDF-PANEL-IMAGE-U11S4P10-noema-PROD CLAIMABLE
  - PDF-PANEL-IMAGE-U11S4P11-noema-PROD CLAIMABLE
  - PDF-PANEL-IMAGE-U11S4P9-noema-PROD CLAIMABLE
  - PDF-PANEL-IMAGE-U12S3P7-ravi-PROD SUBMITTED held_on prompt fix landed upstream, awaiting reactivate
  - PDF-PANEL-IMAGE-U12S5P11-ravi-PROD SUBMITTED held_on prompt fix landed upstream, awaiting reactivate
  - PDF-PANEL-IMAGE-U12S7P16-ravi-PROD SUBMITTED
  - PDF-PANEL-IMAGE-U12S3P7-ravi-PROD CLAIMED held_on prompt fix landed upstream, awaiting reactivate
  - PDF-PANEL-IMAGE-U12S5P11-ravi-PROD CLAIMABLE held_on prompt fix landed upstream, awaiting reactivate
  - PDF-PANEL-IMAGE-U12S7P16-ravi-PROD CLAIMABLE
- PDF-SEG-CONTEXT v12 stars 5/5 | DONE 44, INVALIDATED 2
- PDF-SEG-DRAFT v15 stars 5/5 post-star versions [15] | DONE 45, INVALIDATED 1
- PDF-SEG-IMAGE v11 stars 5/5 | CLAIMABLE 14, CLAIMED 1
  - PDF-SEG-IMAGE-U10S1-ravi-PROD CLAIMABLE
  - PDF-SEG-IMAGE-U10S2-ravi-PROD CLAIMABLE
  - PDF-SEG-IMAGE-U12S1-ravi-PROD CLAIMABLE
  - PDF-SEG-IMAGE-U12S2-ravi-PROD CLAIMABLE
  - PDF-SEG-IMAGE-U12S4-ravi-PROD CLAIMABLE
  - PDF-SEG-IMAGE-U12S6-ravi-PROD CLAIMABLE
  - PDF-SEG-IMAGE-U6S4-ravi-PROD CLAIMABLE
  - PDF-SEG-IMAGE-U8S2-ravi-PROD CLAIMABLE
  - PDF-SEG-IMAGE-U8S3-ravi-PROD CLAIMABLE
  - PDF-SEG-IMAGE-U9S2-noema-PROD CLAIMABLE
  - PDF-SEG-IMAGE-U9S2-ravi-PROD CLAIMED
  - PDF-SEG-IMAGE-U9S3-noema-PROD CLAIMABLE
  - PDF-SEG-IMAGE-U9S3-ravi-PROD CLAIMABLE
  - PDF-SEG-IMAGE-U9S4-noema-PROD CLAIMABLE
  - PDF-SEG-IMAGE-U9S4-ravi-PROD CLAIMABLE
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
