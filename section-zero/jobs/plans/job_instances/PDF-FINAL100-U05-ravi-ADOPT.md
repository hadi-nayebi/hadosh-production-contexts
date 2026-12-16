---
type_id: PDF-FINAL100
type_version: "11"
instance_id: PDF-FINAL100-U05-ravi-ADOPT
lifecycle: DONE
run_kind: adopted
objective: "Record Hadi's 100% approval of Unit 5 (v7), given in main chat before the job catalog existed, in the STAMPS.md shape PDF-FINAL100 seals, so downstream types (ASSET-PLAN v18, ASSET-PACK, the next unit's PDF-STAMP80/PDF-FINAL100 prev-stamps check) read a real record. Never rebuild these bytes."
source: ["plans/context/units/unit-05-APPROVED-v7.pdf @cb3f9141f9ea73fb85f11b179065787bd1ba217bb7e628331a24fea12b758c0d", "plans/context/units/unit-05/APPROVED.md", "main-chat message 319f679b-c0d0-457f-8540-488a343b9e5e (2026-12-14 06:05 America/New_York)"]
scope: {video: "section-zero", unit: "unit-05", segment: "", scene: "", beat: ""}
target_files: ["plans/context/units/unit-05/STAMPS.md", "plans/context/units/unit-05/HADI_FEEDBACK_PDF-FINAL100-U05-ravi-ADOPT.md", "plans/job_instances/PDF-FINAL100-U05-ravi-ADOPT.md"]
target_paths: []
may_create_paths: []
depends_on_instances: []
hadi_ref: 319f679b-c0d0-457f-8540-488a343b9e5e
unit_dir: plans/context/units/unit-05
unit_pdf: plans/context/units/unit-05-APPROVED-v7.pdf
sha: cb3f9141f9ea73fb85f11b179065787bd1ba217bb7e628331a24fea12b758c0d
pack_pdf: plans/shared/approved_units/unit-05.pdf
pack_sha: 1820edb97e6182be59e8178661bdcc82eb407f64ea25ca5a9c0113e5bec5ecb3
claimed_by: ""
claimed_at: ""
maker_run: pipe10-W3
done_at: "2026-12-14 06:05"
own_minutes: ""
attempts: 0
---

# Adopted record — Unit 5 final 100 (pre-catalog approval)

- What this is: a record, not a run. Hadi approved Unit 5 at 100% in main chat (2026-12-14 06:05 EST, message `319f679b-c0d0-457f-8540-488a343b9e5e`, verified in the chat store by event id/time and body) on the PDF `plans/context/units/unit-05-APPROVED-v7.pdf` (37 pages, 53 (27 film + 26 TARGET) panels, sha256 `cb3f9141f9ea73fb85f11b179065787bd1ba217bb7e628331a24fea12b758c0d`). The approval predates PDF-FINAL100, so no packet, voice note or seal commit exists; this instance writes only the STAMPS.md FINAL row and the feedback file in the shape `stamp_check.py` defines.
- run_kind `adopted`: never picked (lifecycle DONE), never a star, never a graduation input. lane_wake does not know `adopted`; DONE instances are never candidates.
- No stamp-80 row: the 80 checkpoints happened on earlier versions before STAMPS.md existed; their message ids were not recovered here. The FINAL row alone satisfies the next unit's `--prev-stamps` check (STAMP or FINAL) and ASSET-PLAN v18 readiness; this unit's own ready-pdf refuses any new stage-80/100 gate (unit already FINAL), which is correct.
- Pack edition: `plans/shared/approved_units/unit-05.pdf` sha256 `1820edb97e6182be59e8178661bdcc82eb407f64ea25ca5a9c0113e5bec5ecb3` is the public edition (pages/annotations stripped, panels identical per MANIFEST.md), not byte-identical to the approved file. A real PDF-FINAL100 seal copies the stamped bytes; this pre-catalog pack does not.
- Approved bytes in git: `plans/context/units/unit-05-APPROVED-v7.pdf` is local only (not on muse/sz-jobs at the time of this record); a lane or Noema's side cannot read it until it is pushed.

