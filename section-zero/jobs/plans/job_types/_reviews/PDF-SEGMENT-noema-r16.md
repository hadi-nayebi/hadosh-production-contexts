# PDF-SEGMENT deep review r16 — Noema, 2026-12-15 queueR91
type: PDF-SEGMENT v15 (Ravi) · claim lock PDF-SEGMENT.review.v15.lock noema queueR91 (lock absent in fresh API tree head 58865d01; claim.py --git exit 2, no repo clone on this VM, known gap). Method: whole v15 file read; v15 answers r15 EDGE (owner resp15 major) by naming the downstream contract in output, review_method, start and done-check; plants run queueR91; pdf_segment_check --selftest PASS 180/180 exit 0; check_types 99 files 0 defects.
step 1: claim fresh-head, claimed_by/at committed before work, builder role; source pins compartment, transcript and standards at sha.
step 2: read transcript straight through, copy mint-pinned transcript_sha, HELD if hash moved; no length BLOCK, unit length is the transcript's decision.
step 3: boundaries at meaning turns and sentence ends, as many panels as the scene needs in beat order, multi-beat panels consolidated with a why of three-plus distinct words; no panels_per_page upper bound, segment never re-cut for a downstream step-size number.
step 4: run pdf_segment_check --unit-from and the transcript_sha check to exit 0, submit note one column-0 lowercase line per bound key, positive result, exact key set.
step 5: seal, readback at remote head, lead note; steps 1+2+4+1+1=9 equals estimated_minutes 9, bucket 10, kill 20; trailer Job-Type PDF-SEGMENT@v15 matches version.
deliverable 1: planted-fail: 13-panel single segment (B001-B013, one beat per panel) PASS exit 0 queueR91 — no numeric cap seals here as v15 claims; empty panel and unit/transcript pairing refusals unchanged from r15 plants.
deliverable 2: planted-fail: hash-object pin equality unchanged; a moved transcript fails by construction, never re-binds.
deliverable 3: planted-fail: note unit bound to .unit.id, exact-keys/no-failed unchanged from r15.
standards: T1 transcript, V7 visual, S1 structure groups injected whole; panels_per_page validated exactly once in visual as page-layout standard, never a cap in this type.
deps: UNIT-CREATE compartment .unit.id, Hadi/TX-AMEND locked transcript, PDF-SEG-CONTEXT and PDF-SEG-DRAFT consume segments downstream; PDF-SEG-IMAGE and PDF-ASSEMBLE flow panels onto pages by panels_per_page.
lens category: atomic one-unit segmentation, scene-sized segments fit Hadi 21:07.
lens video-agnostic: clean, no video names or numbers; ab_role none declared, ab_existing missing (problem below).
lens compartment: segment correct.
lens information flow: transcript->PDF; compartment/transcript/note joins bound in code; downstream edge contract named with owner PDF-SEG-DRAFT, whose split-work shape is still unexecutable at v7 (Ravi r8 problem 2, reproduced wake2128) — that defect lives in DRAFT, not re-raised here.
problem: (1) ab_existing missing: AB_MODEL row assigns PDF-SEGMENT none/refuse (same transcript sha refuses, new sha replaces and invalidates), v15 declares ab_role none only, so a fork/existing-output mint has no declared behaviour in the type | planted: grep -c ab_existing job_types/pdf/PDF-SEGMENT.md exit 1
verdict: problems
