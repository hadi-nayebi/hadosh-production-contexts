# PDF-SEGMENT deep review r15 — Noema, 2026-12-15 queueR88
type: PDF-SEGMENT v14 (Ravi) · claim lock PDF-SEGMENT.review.v14.lock noema queueR88 (lock absent in fresh API tree head b527db55; claim.py --git exit 2, no repo clone on this VM, known gap). Method: whole v14 file read; v13 binds note unit + transcript pairing (r14), v14 removes the panels_per_page segment cap and the 400 wpm sizing, adds ab_role none (Hadi 21:07). Plants run queueR88 on a six-beat fixture with the real STANDARDS.draft.json; pdf_segment_check --selftest PASS 180/180 exit 0; check_types 99 files 0 defects.
step 1: claim fresh-head, claimed_by/at committed before work, builder role; source pins compartment, transcript and standards at sha.
step 2: read transcript straight through, copy mint-pinned transcript_sha, HELD if hash moved; v14 removes the length BLOCK (unit length is the transcript's decision), step times unchanged pending a clean measured run.
step 3: boundaries at meaning turns and sentence ends, as many panels as the scene needs in beat order, multi-beat panels consolidated with a why of three-plus distinct words; no panels_per_page upper bound.
step 4: run pdf_segment_check --unit-from and the transcript_sha check to exit 0, submit note one column-0 lowercase line per bound key, positive result, exact key set.
step 5: seal, readback at remote head, lead note; steps 1+2+4+1+1=9 equals estimated_minutes 9, bucket 10, kill 20.
deliverable 1: planted-fail: six-panel segment (panels_per_page 4 in the draft standards) PASS exit 0 — cap gone; seventh empty panel refuses exit 1; note unit U6 beside unit-06 segments refuses exit 1; unit-07 transcript beside unit-06 compartment refuses exit 1.
deliverable 2: planted-fail: hash-object pin equality unchanged from r14, moved transcript fails by construction; no regression.
deliverable 3: planted-fail: note bound to typed unit fill, but deliverable 1 now compares the note unit line with .unit.id, so the U6 note seals nothing (exit 1 above); exact-keys/no-failed unchanged.
standards: T1 transcript, V7 visual, S1 structure groups injected whole; panels_per_page validated exactly once in visual as page-layout standard, never a cap in this type.
deps: UNIT-CREATE compartment .unit.id, Hadi/TX-AMEND locked transcript, PDF-SEG-CONTEXT/PDF-SEG-DRAFT consume segments downstream; PDF-SEG-IMAGE/ASSEMBLE flow panels onto pages by panels_per_page.
lens category: atomic one-unit segmentation, scene-sized segments fit Hadi 21:07.
lens video-agnostic: clean, no video names or numbers; ab_role none declared.
lens compartment: segment correct.
lens information flow: transcript->PDF; compartment/transcript/note joins all bound in code now.
r14-1: verified pdf_segment_check.py segments6.json --transcript context/units/unit-06/TRANSCRIPT_LOCKED.md --note note-U6.md --unit-from unit-06.json exit 1 (queueR88 plant; honest note PASS exit 0)
r14-2: verified pdf_segment_check.py segments6.json --transcript context/units/unit-07/TRANSCRIPT_LOCKED.md --note note.md --unit-from unit-06.json exit 1 (queueR88 plant)
verdict: accept
