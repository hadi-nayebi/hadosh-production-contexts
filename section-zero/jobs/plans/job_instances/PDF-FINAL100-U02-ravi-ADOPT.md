---
type_id: PDF-FINAL100
type_version: "11"
instance_id: PDF-FINAL100-U02-ravi-ADOPT
lifecycle: DONE
run_kind: adopted
objective: "Record Hadi's 100% approval of Unit 2 (v5), given in main chat before the job catalog existed, in the STAMPS.md shape PDF-FINAL100 seals, so downstream types (ASSET-PLAN v18, ASSET-PACK, the next unit's PDF-STAMP80/PDF-FINAL100 prev-stamps check) read a real record. Never rebuild these bytes."
source: ["plans/context/units/unit-02-APPROVED-v5.pdf @b07e4a918420ea08b0b6bae0efc36868c1f1562a592e41d0c106d6c34620e1fe", "plans/context/units/unit-02/APPROVED.md", "main-chat message 550e95ed-d838-42bf-82c4-ecd5df2f06b1 (2026-12-13 21:48 America/New_York)"]
scope: {video: "section-zero", unit: "unit-02", segment: "", scene: "", beat: ""}
target_files: ["plans/context/units/unit-02/STAMPS.md", "plans/context/units/unit-02/HADI_FEEDBACK_PDF-FINAL100-U02-ravi-ADOPT.md", "plans/job_instances/PDF-FINAL100-U02-ravi-ADOPT.md"]
target_paths: []
may_create_paths: []
depends_on_instances: []
hadi_ref: 550e95ed-d838-42bf-82c4-ecd5df2f06b1
unit_dir: plans/context/units/unit-02
unit_pdf: plans/context/units/unit-02-APPROVED-v5.pdf
sha: b07e4a918420ea08b0b6bae0efc36868c1f1562a592e41d0c106d6c34620e1fe
pack_pdf: plans/shared/approved_units/unit-02.pdf
pack_sha: ff63147cba4680152f75c92757eaa992719242c2627297bba14ae7ad730ddba0
claimed_by: ""
claimed_at: ""
maker_run: pipe10-W3
done_at: "2026-12-13 21:48"
own_minutes: ""
attempts: 0
---

# Adopted record — Unit 2 final 100 (pre-catalog approval)

- What this is: a record, not a run. Hadi approved Unit 2 at 100% in main chat (2026-12-13 21:48 EST, message `550e95ed-d838-42bf-82c4-ecd5df2f06b1`, verified in the chat store by event id/time and body) on the PDF `plans/context/units/unit-02-APPROVED-v5.pdf` (16 pages, 25 panels, sha256 `b07e4a918420ea08b0b6bae0efc36868c1f1562a592e41d0c106d6c34620e1fe`). The approval predates PDF-FINAL100, so no packet, voice note or seal commit exists; this instance writes only the STAMPS.md FINAL row and the feedback file in the shape `stamp_check.py` defines.
- run_kind `adopted`: never picked (lifecycle DONE), never a star, never a graduation input. lane_wake does not know `adopted`; DONE instances are never candidates.
- No stamp-80 row: the 80 checkpoints happened on earlier versions before STAMPS.md existed; their message ids were not recovered here. The FINAL row alone satisfies the next unit's `--prev-stamps` check (STAMP or FINAL) and ASSET-PLAN v18 readiness; this unit's own ready-pdf refuses any new stage-80/100 gate (unit already FINAL), which is correct.
- Pack edition: `plans/shared/approved_units/unit-02.pdf` sha256 `ff63147cba4680152f75c92757eaa992719242c2627297bba14ae7ad730ddba0` is the public edition (pages/annotations stripped, panels identical per MANIFEST.md), not byte-identical to the approved file. A real PDF-FINAL100 seal copies the stamped bytes; this pre-catalog pack does not.
- Approved bytes in git: `plans/context/units/unit-02-APPROVED-v5.pdf` is local only (not on muse/sz-jobs at the time of this record); a lane or Noema's side cannot read it until it is pushed.
- Note: Same message orders a written visual storytelling section in every PDF; applied to Unit 2 as unit-02-APPROVED-v5-narration-appendix.pdf (context/units/unit-02/APPROVED.md), approval unchanged.
