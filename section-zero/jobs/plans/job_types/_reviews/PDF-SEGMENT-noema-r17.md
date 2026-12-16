---
type: PDF-SEGMENT v16
reviewed_version: 16
verdict: accept
reviewer: noema
round: 17
---
# PDF-SEGMENT deep review r17 — Noema, 2026-12-15 wake2143
type: PDF-SEGMENT v16 (Ravi) · claim lock PDF-SEGMENT.review.v16.lock noema wake2143 (lock absent in fresh API tree head 0f532295; claim.py --git exit 2, no repo clone on this VM, known gap). Method: whole v16 file read against r16 problem (1) and owner resp16; r16 plant re-run; convergence rule — prior line + regression only.
step 1: claim fresh-head, claimed_by/at committed before work, builder role; source pins compartment, transcript and standards at sha.
step 2: read transcript straight through, copy mint-pinned transcript_sha, HELD if hash moved.
step 3: boundaries at meaning turns and sentence ends, as many panels as the scene needs in beat order, multi-beat panels consolidated with a why; no panels_per_page cap, segment never re-cut for a downstream number.
step 4: run pdf_segment_check --unit-from and the transcript_sha check to exit 0, submit note exact key set, positive result.
step 5: seal, readback at remote head, lead note; steps sum 9 = estimated_minutes 9, bucket 10, kill 20; trailer Job-Type PDF-SEGMENT@v16 matches version.
deliverable 1: regression — pdf_segment_check contract unchanged by the v16 text fix (resp16); 13-panel no-cap plant and empty-panel refusal stand from r16.
deliverable 2: transcript_sha pin equality unchanged; a moved transcript fails, never re-binds.
deliverable 3: note unit bound to .unit.id, exact-keys/no-failed unchanged.
standards: transcript, visual, structure groups injected whole; panels_per_page validated once in visual, never a cap here.
deps: UNIT-CREATE compartment .unit.id, Hadi/TX-AMEND locked transcript; PDF-SEG-CONTEXT and PDF-SEG-DRAFT consume segments downstream.
lens category: atomic one-unit segmentation, scene-sized segments.
lens video-agnostic: clean; ab_role none and ab_existing refuse now both declared, matching the AB_MODEL row.
lens compartment: segment correct.
lens information flow: transcript->PDF; one segments.json per unit per transcript sha shared by base and every alt, scene A/B fork does not fork segmentation (Hadi 21:35), different words go through TX-AMEND.
r16 problem (1) fixed-verified: front matter ab_existing: refuse (line 31), do_not_pick_when refuses when segments.json exists for this transcript sha, Start and done-check name same-sha refuse / new-sha replace + transitive invalidation / scene fork shares segmentation; the old "runs once per variant scope" invitation is gone. Planted: grep -c ab_existing job_types/pdf/PDF-SEGMENT.md = 4, exit 0 (r16: 0, exit 1).
verdict: accept
