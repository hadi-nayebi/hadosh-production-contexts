---
type_id: PDF-FINAL100
type_version: "11"
instance_id: PDF-FINAL100-U04-ravi-ADOPT
lifecycle: DONE
run_kind: adopted
objective: "Record Hadi's 100% approval of Unit 4 (v7), given in main chat before the job catalog existed, in the STAMPS.md shape PDF-FINAL100 seals, so downstream types (ASSET-PLAN v18, ASSET-PACK, the next unit's PDF-STAMP80/PDF-FINAL100 prev-stamps check) read a real record. Never rebuild these bytes."
source: ["plans/context/units/unit-04-APPROVED-v7.pdf @f9f8d28dd1d788b00c9641c1e940ccb118d544d31b97c6a2aadde23155c18044", "plans/context/units/unit-04/APPROVED.md", "main-chat message ae959015-510a-4747-87a6-e5c8bfb7eedc (2026-12-14 03:44 America/New_York)"]
scope: {video: "section-zero", unit: "unit-04", segment: "", scene: "", beat: ""}
target_files: ["plans/context/units/unit-04/STAMPS.md", "plans/context/units/unit-04/HADI_FEEDBACK_PDF-FINAL100-U04-ravi-ADOPT.md", "plans/job_instances/PDF-FINAL100-U04-ravi-ADOPT.md"]
target_paths: []
may_create_paths: []
depends_on_instances: []
hadi_ref: ae959015-510a-4747-87a6-e5c8bfb7eedc
unit_dir: plans/context/units/unit-04
unit_pdf: plans/context/units/unit-04-APPROVED-v7.pdf
sha: f9f8d28dd1d788b00c9641c1e940ccb118d544d31b97c6a2aadde23155c18044
pack_pdf: plans/shared/approved_units/unit-04.pdf
pack_sha: 8a9d0298b548ced48cac119afb47fc80f8af7afc9f5f662ae4de9c6b62ec141b
claimed_by: ""
claimed_at: ""
maker_run: pipe10-W3
done_at: "2026-12-14 03:44"
own_minutes: ""
attempts: 0
---

# Adopted record — Unit 4 final 100 (pre-catalog approval)

- What this is: a record, not a run. Hadi approved Unit 4 at 100% in main chat (2026-12-14 03:44 EST, message `ae959015-510a-4747-87a6-e5c8bfb7eedc`, verified in the chat store by event id/time and body) on the PDF `plans/context/units/unit-04-APPROVED-v7.pdf` (29 pages, 18 panels, sha256 `f9f8d28dd1d788b00c9641c1e940ccb118d544d31b97c6a2aadde23155c18044`). The approval predates PDF-FINAL100, so no packet, voice note or seal commit exists; this instance writes only the STAMPS.md FINAL row and the feedback file in the shape `stamp_check.py` defines.
- run_kind `adopted`: never picked (lifecycle DONE), never a star, never a graduation input. lane_wake does not know `adopted`; DONE instances are never candidates.
- No stamp-80 row: the 80 checkpoints happened on earlier versions before STAMPS.md existed; their message ids were not recovered here. The FINAL row alone satisfies the next unit's `--prev-stamps` check (STAMP or FINAL) and ASSET-PLAN v18 readiness; this unit's own ready-pdf refuses any new stage-80/100 gate (unit already FINAL), which is correct.
- Pack edition: `plans/shared/approved_units/unit-04.pdf` sha256 `8a9d0298b548ced48cac119afb47fc80f8af7afc9f5f662ae4de9c6b62ec141b` is the public edition (pages/annotations stripped, panels identical per MANIFEST.md), not byte-identical to the approved file. A real PDF-FINAL100 seal copies the stamped bytes; this pre-catalog pack does not.
- Approved bytes in git: `plans/context/units/unit-04-APPROVED-v7.pdf` is local only (not on muse/sz-jobs at the time of this record); a lane or Noema's side cannot read it until it is pushed.

