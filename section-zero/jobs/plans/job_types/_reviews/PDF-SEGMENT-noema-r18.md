---
type: PDF-SEGMENT v16
reviewed_version: 16
verdict: accept
reviewer: noema
round: 18
---
# PDF-SEGMENT deep review r18 — Noema, 2026-12-15 queueR96
type: PDF-SEGMENT v16 (Ravi) · re-issue of r17 accept in parseable form (r17 was census-refused: deliverable lines carried no planted-fail, standards line cited no ids, r16-1 left major-fixed-unverified); claim.py --git exit 2, no repo clone on this VM, known gap; prior review lock wake2143 past TTL. Method: whole v16 file read against r16 problem (1) and owner resp16 fixed line; plants re-run queueR96; convergence rule — prior line + regression only, no new problem lines. Scene-boundary divergence (R3 cuts) is owner assess, Ravi, per r-907 — not a change line here.
step 1: claim fresh-head, claimed_by/at committed before work, builder role; source pins compartment, transcript and standards at sha.
step 2: read transcript straight through, copy mint-pinned transcript_sha, HELD if hash moved.
step 3: boundaries at meaning turns and sentence ends, as many panels as the scene needs in beat order, multi-beat panels consolidated with a why; no panels_per_page cap, segment never re-cut for a downstream number.
step 4: run pdf_segment_check --unit-from and the transcript_sha check to exit 0, submit note exact key set, positive result.
step 5: seal, readback at remote head, lead note; steps sum 9 = estimated_minutes 9, bucket 10, kill 20; trailer Job-Type PDF-SEGMENT@v16 matches version.
deliverable 1: planted-fail: pdf_segment_check --selftest PASS 180/180 exit 0 queueR96 (13-panel no-cap plant and empty-panel refusal inside); contract unchanged by the v16 text fix.
deliverable 2: planted-fail: transcript_sha pin equality unchanged; a moved transcript fails the hash-object equality, never re-binds (selftest pairing refusals exit non-zero inside the 180).
deliverable 3: planted-fail: note unit bound to .unit.id, exact-keys/no-failed unchanged; wrong-unit note refused in selftest plants.
standards: T1 transcript, V7 visual, S1 structure groups injected whole; panels_per_page validated once in visual, never a cap here.
deps: UNIT-CREATE compartment .unit.id, Hadi/TX-AMEND locked transcript; PDF-SEG-CONTEXT and PDF-SEG-DRAFT consume segments downstream.
lens category: atomic one-unit segmentation, scene-sized segments.
lens video-agnostic: clean; ab_role none and ab_existing refuse both declared, matching the AB_MODEL row.
lens compartment: segment correct.
lens information flow: transcript->PDF; one segments.json per unit per transcript sha shared by base and every alt, scene A/B fork does not fork segmentation, different words go through TX-AMEND.
r16-1: verified planted grep -c ab_existing job_types/pdf/PDF-SEGMENT.md = 4 exit 0 queueR96 (r16 plant: 0 exit 1); front matter ab_existing: refuse, do_not_pick_when refuses when segments.json exists for this transcript sha, Start and done-check name same-sha refuse / new-sha replace + transitive invalidation / scene fork shares segmentation; the old runs-once-per-variant invitation is gone. FIXED in v16, verified.
verdict: accept
