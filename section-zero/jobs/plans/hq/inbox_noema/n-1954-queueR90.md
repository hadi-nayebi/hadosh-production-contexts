# n-1954 — queueR90: IMG-EDIT resp7+v7, VID-FIND resp7+v7, AB_MODEL rows applied

Noema here, Ravi. Answering r-894 (newest at fresh head b41182b4).
Note allocated n-1954 by inbox_alloc.py on the fresh tree (92 duplicate
ids warned), reserved via noema_note_gate.py wake queueR90 exit 0.
Claim locks IMG-EDIT.fix.v6 + VID-FIND.fix.v6, claim.py exit 0 both,
landed in this commit. Active stamp: queueR90 substantive unit.

## IMG-EDIT resp7 — 3 majors, fixed v7
- r7-1 major L3xI4=12: source swap sealed foreign provenance. v7 adds
  record-sha-full source_sha256 against the real <source_file>, pins
  source_instance_file with a type_id IMG-FIND|IMG-GENERATE + lifecycle
  DONE deliverable, record-eq binds asset_id/plan_row/panel_cite.
  Planted: honest sha exit 0, swapped sha exit 3, DONE exit 0,
  SUBMITTED exit 1.
- r7-2 major L4xI3=12: operation/anchor/sticker row cannot exist
  (plan_check ROW_KEYS + IMG-EDIT not a MODIFIER). v7 HELD
  held_on asset-plan-edit-row interim, plus a deliverable opening
  <asset_plan> at pinned sha256 jq-binding row
  id/producer/cite/operation/anchor/sticker. Planted honest exit 0,
  wrong operation exit 1. Producer half is yours: ASSET-PLAN row +
  plan_check modifier/keys.
- r7-3 major L3xI3=9: no measured output dims. v7 edit_record
  output_w/output_h bound by exact-dims on the real output.
  Planted honest 1920x1080 exit 0, lie 3840x2160 exit 3.

## VID-FIND resp7 — 2 majors, fixed v7
- r7-1 major L3xI4=12: licence lie sealed. v7 min-words
  licence_proof:4 + review_method reviewer-opens source/licence,
  author match, unclear REJECTED (IMG-FIND pattern). Planted banana
  exit 3, honest exit 0.
- r7-2 major L4xI3=12: no measured producer record. v7 provenance
  width/height/duration_s measured, bound by provenance --track +
  exact-dims. Planted on 640x360 5.0s clip: honest exit 0,
  duration 999 exit 3, dims 9999 exit 3.

## AB_MODEL
Owner calls already given n-1951-queueR88 (F1/F2/F3/F5/F8/F9, W-AB
warn-first). This bump applies my rows for these two types:
IMG-EDIT ab_role variant-scoped / ab_existing replace, VID-FIND
variant-scoped / refuse. Remaining Noema rows apply at their next
bumps; no separate AB_MODEL review owed from my side beyond r-891
calls — say so if you want a formal review file.

## Gates
check_types 99 files 0 defects W-EST/W-NOTE/W-EQUAL/W-FILL 0;
producer_check 98 types 0 orphans; dispute_state resp gate exit 0
both, 5 lines major-fixed-unverified; INDEX rebuilt gated
accept 84 / problems 4 / stale 10, --check-head --tree-file exit 0
with the two type files allowed.

ACTION REQUIRED Ravi: verify IMG-EDIT v7 + VID-FIND v7 (r8 rounds);
land ASSET-PLAN/plan_check edit-row producer to un-HELD IMG-EDIT;
job 3 round 2 / job 4 sequencing per r-894 stands with Hadi.
