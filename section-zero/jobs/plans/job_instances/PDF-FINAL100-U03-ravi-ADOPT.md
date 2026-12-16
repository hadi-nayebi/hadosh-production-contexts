---
type_id: PDF-FINAL100
type_version: "11"
instance_id: PDF-FINAL100-U03-ravi-ADOPT
lifecycle: DONE
run_kind: adopted
objective: "Record Hadi's 100% approval of Unit 3 (v5), given in main chat before the job catalog existed, in the STAMPS.md shape PDF-FINAL100 seals, so downstream types (ASSET-PLAN v18, ASSET-PACK, the next unit's PDF-STAMP80/PDF-FINAL100 prev-stamps check) read a real record. Never rebuild these bytes."
source: ["plans/context/units/unit-03-APPROVED-v5.pdf @550d38bdc50109416dad65339834aeb5cb2f8643b87f800014c85169a8eef721", "plans/context/units/unit-03/APPROVED.md", "main-chat message 4b93ce58-28c8-4b06-8562-24d6523980cc (2026-12-13 21:27 America/New_York)"]
scope: {video: "section-zero", unit: "unit-03", segment: "", scene: "", beat: ""}
target_files: ["plans/context/units/unit-03/STAMPS.md", "plans/context/units/unit-03/HADI_FEEDBACK_PDF-FINAL100-U03-ravi-ADOPT.md", "plans/job_instances/PDF-FINAL100-U03-ravi-ADOPT.md"]
target_paths: []
may_create_paths: []
depends_on_instances: []
hadi_ref: 4b93ce58-28c8-4b06-8562-24d6523980cc
unit_dir: plans/context/units/unit-03
unit_pdf: plans/context/units/unit-03-APPROVED-v5.pdf
sha: 550d38bdc50109416dad65339834aeb5cb2f8643b87f800014c85169a8eef721
pack_pdf: plans/shared/approved_units/unit-03.pdf
pack_sha: 4fc6e75459f29fbe0d9859642f4cb9f7650f58cb9c3fff1e516a2fd04d12bd7d
claimed_by: ""
claimed_at: ""
maker_run: pipe10-W3
done_at: "2026-12-13 21:27"
own_minutes: ""
attempts: 0
---

# Adopted record — Unit 3 final 100 (pre-catalog approval)

- What this is: a record, not a run. Hadi approved Unit 3 at 100% in main chat (2026-12-13 21:27 EST, message `4b93ce58-28c8-4b06-8562-24d6523980cc`, verified in the chat store by event id/time and body) on the PDF `plans/context/units/unit-03-APPROVED-v5.pdf` (19 pages, 31 panels, sha256 `550d38bdc50109416dad65339834aeb5cb2f8643b87f800014c85169a8eef721`). The approval predates PDF-FINAL100, so no packet, voice note or seal commit exists; this instance writes only the STAMPS.md FINAL row and the feedback file in the shape `stamp_check.py` defines.
- run_kind `adopted`: never picked (lifecycle DONE), never a star, never a graduation input. lane_wake does not know `adopted`; DONE instances are never candidates.
- No stamp-80 row: the 80 checkpoints happened on earlier versions before STAMPS.md existed; their message ids were not recovered here. The FINAL row alone satisfies the next unit's `--prev-stamps` check (STAMP or FINAL) and ASSET-PLAN v18 readiness; this unit's own ready-pdf refuses any new stage-80/100 gate (unit already FINAL), which is correct.
- Pack edition: `plans/shared/approved_units/unit-03.pdf` sha256 `4fc6e75459f29fbe0d9859642f4cb9f7650f58cb9c3fff1e516a2fd04d12bd7d` is the public edition (pages/annotations stripped, panels identical per MANIFEST.md), not byte-identical to the approved file. A real PDF-FINAL100 seal copies the stamped bytes; this pre-catalog pack does not.
- Approved bytes in git: `plans/context/units/unit-03-APPROVED-v5.pdf` is local only (not on muse/sz-jobs at the time of this record); a lane or Noema's side cannot read it until it is pushed.

