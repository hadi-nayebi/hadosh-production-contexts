---
type_id: PDF-FINAL100
type_version: "11"
instance_id: PDF-FINAL100-U01-ravi-ADOPT
lifecycle: DONE
run_kind: adopted
objective: "Record Hadi's 100% approval of Unit 1 (v9), given in main chat before the job catalog existed, in the STAMPS.md shape PDF-FINAL100 seals, so downstream types (ASSET-PLAN v18, ASSET-PACK, the next unit's PDF-STAMP80/PDF-FINAL100 prev-stamps check) read a real record. Never rebuild these bytes."
source: ["plans/context/units/unit-01/unit-01-APPROVED-v9.pdf @3900601ba7b6d3c8253f286332244753ce9d2b51b32db0f2bba6cb902ee13d98", "plans/context/units/unit-01/APPROVED.md", "main-chat message 36eaae85-7d98-4ab9-984d-89d6496ee3a7 (2026-12-12 18:26 America/New_York)"]
scope: {video: "section-zero", unit: "unit-01", segment: "", scene: "", beat: ""}
target_files: ["plans/context/units/unit-01/STAMPS.md", "plans/context/units/unit-01/HADI_FEEDBACK_PDF-FINAL100-U01-ravi-ADOPT.md", "plans/job_instances/PDF-FINAL100-U01-ravi-ADOPT.md"]
target_paths: []
may_create_paths: []
depends_on_instances: []
hadi_ref: 36eaae85-7d98-4ab9-984d-89d6496ee3a7
unit_dir: plans/context/units/unit-01
unit_pdf: plans/context/units/unit-01/unit-01-APPROVED-v9.pdf
sha: 3900601ba7b6d3c8253f286332244753ce9d2b51b32db0f2bba6cb902ee13d98
pack_pdf: plans/shared/approved_units/unit-01.pdf
pack_sha: d50da3a8f77da27511ecab7c99c2b7feddf33f5b88d41fe7bc7e522146443fe7
claimed_by: ""
claimed_at: ""
maker_run: pipe10-W3
done_at: "2026-12-12 18:26"
own_minutes: ""
attempts: 0
---

# Adopted record — Unit 1 final 100 (pre-catalog approval)

- What this is: a record, not a run. Hadi approved Unit 1 at 100% in main chat (2026-12-12 18:26 EST, message `36eaae85-7d98-4ab9-984d-89d6496ee3a7`, verified in the chat store by event id/time and body) on the PDF `plans/context/units/unit-01/unit-01-APPROVED-v9.pdf` (16 pages, 14 panels, sha256 `3900601ba7b6d3c8253f286332244753ce9d2b51b32db0f2bba6cb902ee13d98`). The approval predates PDF-FINAL100, so no packet, voice note or seal commit exists; this instance writes only the STAMPS.md FINAL row and the feedback file in the shape `stamp_check.py` defines.
- run_kind `adopted`: never picked (lifecycle DONE), never a star, never a graduation input. lane_wake does not know `adopted`; DONE instances are never candidates.
- No stamp-80 row: the 80 checkpoints happened on earlier versions before STAMPS.md existed; their message ids were not recovered here. The FINAL row alone satisfies the next unit's `--prev-stamps` check (STAMP or FINAL) and ASSET-PLAN v18 readiness; this unit's own ready-pdf refuses any new stage-80/100 gate (unit already FINAL), which is correct.
- Pack edition: `plans/shared/approved_units/unit-01.pdf` sha256 `d50da3a8f77da27511ecab7c99c2b7feddf33f5b88d41fe7bc7e522146443fe7` is the public edition (pages/annotations stripped, panels identical per MANIFEST.md), not byte-identical to the approved file. A real PDF-FINAL100 seal copies the stamped bytes; this pre-catalog pack does not.
- Approved bytes in git: `plans/context/units/unit-01/unit-01-APPROVED-v9.pdf` is local only (not on muse/sz-jobs at the time of this record); a lane or Noema's side cannot read it until it is pushed.
- Note: Speech-to-text opens the message with "This is not approved 100%"; the same message says "this one itself being at 100% now starts a lot of build jobs", and the record of the day (memory 2026-12-12, UNIT 1 APPROVED 100% 18:26 EST, v9) reads it as the approval. Only the unambiguous sentence is quoted below.
