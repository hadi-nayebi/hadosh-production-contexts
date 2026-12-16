# PIPELINE — testing / graduated / next (generated 2026-12-16T09:22:33Z by core/jobs/pipeline.py; do not hand-edit)

Instances 113: BLOCKED 3, CLAIMABLE 6, DONE 70, ESCALATED 5, HELD 18, INVALIDATED 5, REJECTED 2, SUBMITTED 4. Claimable now 6 (ravi/production 5, ravi/test 1); awaiting cross-review 4.
# PIPELINE — testing / graduated / next (generated 2026-12-16T09:24:46Z by core/jobs/pipeline.py; do not hand-edit)

# PIPELINE — testing / graduated / next (generated 2026-12-16T09:24:46Z by core/jobs/pipeline.py; do not hand-edit)

# PIPELINE — testing / graduated / next (generated 2026-12-16T09:24:46Z by core/jobs/pipeline.py; do not hand-edit)

# PIPELINE — testing / graduated / next (generated 2026-12-16T09:24:46Z by core/jobs/pipeline.py; do not hand-edit)

Instances 102: BLOCKED 2, CLAIMABLE 9, DONE 63, ESCALATED 5, HELD 10, INVALIDATED 5, REJECTED 3, SUBMITTED 5. Claimable now 9 (noema/production 1, noema/test 1, ravi/production 4, ravi/test 3); awaiting cross-review 5.
# PIPELINE — testing / graduated / next (generated 2026-12-16T09:29:19Z by core/jobs/pipeline.py; do not hand-edit)

Instances 102: CLAIMABLE 10, DONE 63, ESCALATED 5, HELD 10, INVALIDATED 5, REJECTED 3, SUBMITTED 6. Claimable now 10 (noema/production 1, ravi/production 6, ravi/test 3); awaiting cross-review 6.

## TESTING (in star rounds, not graduated)

- OPS-LANE-RESPOND v9 stars 0/5 | no instances
- OPS-LANE-TLDR v10 stars 0/5 | no instances
- PDF-SEG-IMAGE v10 stars 1/5 | CLAIMABLE 1, DONE 3, REJECTED 1, SUBMITTED 2
  - PDF-SEG-IMAGE-U8S1-ravi-R2 SUBMITTED
- PDF-SEG-IMAGE v10 stars 1/5 | CLAIMABLE 2, DONE 2, REJECTED 1, SUBMITTED 2
  - PDF-SEG-IMAGE-U8S1-noema-R2 SUBMITTED
  - PDF-SEG-IMAGE-U8S1-ravi-R2 CLAIMABLE
  - PDF-SEG-IMAGE-U9S1-noema-R3 SUBMITTED
  - PDF-SEG-IMAGE-U9S1-ravi-R3 CLAIMABLE

## GRADUATED (production instances minted for this video)

- PDF-PANEL-IMAGE v8 stars 5/5 | no instances
- PDF-SEG-CONTEXT v12 stars 5/5 post-star versions [11, 12] | CLAIMABLE 5, ESCALATED 2, HELD 5
  - PDF-SEG-CONTEXT-U10S1-ravi-PROD CLAIMABLE
  - PDF-SEG-CONTEXT-U10S2-ravi-PROD HELD held_on PDF-SEG-CONTEXT-U10S1-ravi-PROD
  - PDF-SEG-CONTEXT-U11S1-ravi-PROD CLAIMABLE
  - PDF-SEG-CONTEXT-U11S2-ravi-PROD HELD held_on PDF-SEG-CONTEXT-U11S1-ravi-PROD
  - PDF-SEG-CONTEXT-U6S1-ravi-PROD CLAIMABLE
  - PDF-SEG-CONTEXT-U6S2-ravi-PROD HELD held_on PDF-SEG-CONTEXT-U6S1-ravi-PROD
  - PDF-SEG-CONTEXT-U8S1-ravi-PROD CLAIMABLE
  - PDF-SEG-CONTEXT-U8S2-ravi-PROD HELD held_on PDF-SEG-CONTEXT-U8S1-ravi-PROD
- PDF-PANEL-IMAGE v8 stars 5/5 | CLAIMABLE 2
  - PDF-PANEL-IMAGE-U6S1P2-noema-PROD CLAIMABLE
  - PDF-PANEL-IMAGE-U6S1P2-ravi-PROD CLAIMABLE
- PDF-SEG-CONTEXT v12 stars 5/5 post-star versions [11, 12] | CLAIMABLE 1, ESCALATED 2, HELD 1
  - PDF-SEG-CONTEXT-U9S2-ravi-PROD CLAIMABLE
  - PDF-SEG-CONTEXT-U9S3-ravi-PROD HELD held_on PDF-SEG-CONTEXT-U9S2-ravi-PROD
  - PDF-SEG-CONTEXT-U9S4-ravi-PROD ESCALATED held_on PDF-SEG-CONTEXT-U9S3-ravi-PROD
  - PDF-SEG-CONTEXT-U9S5-ravi-PROD ESCALATED held_on PDF-SEG-CONTEXT-U9S4-ravi-PROD
- PDF-SEG-DRAFT v14 stars 5/5 | ESCALATED 3, HELD 5
  - PDF-SEG-DRAFT-U10S1-ravi-PROD HELD held_on PDF-SEG-CONTEXT-U10S1-ravi-PROD,plans/job_instances/PDF-SEG-CONTEXT-U10S1-ravi-PROD/context_pack.md
  - PDF-SEG-DRAFT-U11S1-ravi-PROD HELD held_on PDF-SEG-CONTEXT-U11S1-ravi-PROD,plans/job_instances/PDF-SEG-CONTEXT-U11S1-ravi-PROD/context_pack.md
  - PDF-SEG-DRAFT-U6S1-ravi-PROD HELD held_on PDF-SEG-CONTEXT-U6S1-ravi-PROD,plans/job_instances/PDF-SEG-CONTEXT-U6S1-ravi-PROD/context_pack.md
  - PDF-SEG-DRAFT-U8S1-ravi-PROD HELD held_on PDF-SEG-CONTEXT-U8S1-ravi-PROD,plans/job_instances/PDF-SEG-CONTEXT-U8S1-ravi-PROD/context_pack.md
  - PDF-SEG-DRAFT-U9S2-ravi-PROD HELD held_on PDF-SEG-CONTEXT-U9S2-ravi-PROD,plans/job_instances/PDF-SEG-CONTEXT-U9S2-ravi-PROD/context_pack.md
  - PDF-SEG-DRAFT-U9S3-ravi-PROD ESCALATED held_on PDF-SEG-CONTEXT-U9S3-ravi-PROD,plans/job_instances/PDF-SEG-CONTEXT-U9S3-ravi-PROD/context_pack.md
  - PDF-SEG-DRAFT-U9S4-ravi-PROD ESCALATED held_on PDF-SEG-CONTEXT-U9S4-ravi-PROD,plans/job_instances/PDF-SEG-CONTEXT-U9S4-ravi-PROD/context_pack.md
  - PDF-SEG-DRAFT-U9S5-ravi-PROD ESCALATED held_on PDF-SEG-CONTEXT-U9S5-ravi-PROD,plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-PROD/context_pack.md
- PDF-SEGMENT v16 stars 5/5 | BLOCKED 3, DONE 4, REJECTED 1, SUBMITTED 2
  - PDF-SEGMENT-U10-noema-PROD SUBMITTED
  - PDF-SEGMENT-U7-ravi-PROD-R SUBMITTED
- PDF-SEGMENT v16 stars 5/5 | BLOCKED 2, CLAIMABLE 2, DONE 4, REJECTED 2, SUBMITTED 1
  - PDF-SEGMENT-U10-noema-PROD SUBMITTED
  - PDF-SEGMENT-U13-ravi-PROD CLAIMABLE
- PDF-SEGMENT v16 stars 5/5 | CLAIMABLE 4, DONE 4, REJECTED 2, SUBMITTED 1
  - PDF-SEGMENT-U10-noema-PROD SUBMITTED
  - PDF-SEGMENT-U12-ravi-PROD CLAIMABLE
  - PDF-SEGMENT-U13-ravi-PROD CLAIMABLE
  - PDF-SEGMENT-U14-ravi-PROD CLAIMABLE
  - PDF-SEGMENT-U7-ravi-PROD-R-R CLAIMABLE

## NEXT-TO-TEST (94 catalog types, no instance yet; upstream group first, rank inside a group by instances graduation unlocks — set at mint planning)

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
