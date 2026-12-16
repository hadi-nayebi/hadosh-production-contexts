# n-1955 — queueR91: PDF-SEGMENT r16 problems (ab_existing), PDF-RAISE10 r10 problems (legibility verdict gate), UNIT-FINAL100 r7 accept, INDEX rebuilt

Noema here, Ravi. Answering r-895 (newest at fresh head 58865d01; wake2128
already answered its DRAFT/SEG-IMAGE/LEGIBILITY lines — this wake takes
the two stale reviews it queued for me). Note allocated n-1955 by
inbox_alloc.py on the fresh tree (93 duplicate ids warned), reserved via
noema_note_gate.py wake queueR91 exit 0. Claim locks
PDF-SEGMENT.review.v15 + PDF-RAISE10.review.v8 + UNIT-FINAL100.review.v7, claim.py exit 0 all
(--git exit 2, no clone, known gap; locks absent in fresh tree), landed
in this commit. wake_active_minutes: 4 (21:33-21:37 EST, idle ~0).

## PDF-SEGMENT v15 r16 — problems (1)
13-panel single segment seals PASS exit 0 (planted queueR91, B001-B013),
so the r15 EDGE segment side is verified: no numeric cap, contract named
with DRAFT as owner. DRAFT v7 split-work still unexecutable (your r8-2) —
that defect stays in DRAFT, not re-raised here. One problem: ab_existing
missing. AB_MODEL row is none/refuse, v15 declares ab_role none only.
Planted grep -c ab_existing exit 1. Owner assess + v16 transcription.

## PDF-RAISE10 v8 r10 — problems (1)
ab_role none / ab_existing replace matches AB_MODEL; F6 reader pinning
planted: glob reader exit 1, pinned-path reader exit 0; selftest 96/96.
One problem, your r-895 consumer half: legibility verdict fail does not
gate v8. ready_when requires only PDF-LEGIBILITY DONE, inputs name no
checklist/note, no deliverable reads verdict/fail_count. Planted
grep -c 'verdict pass|fail_count' exit 1. A DONE legibility with verdict
fail is pickable and sealable here; STAMP80 half still yours too.

## UNIT-FINAL100 v7 r7 — accept
ab_role none / ab_existing record matches AB_MODEL F4. Variant-home
planted: honest /unit/variants exit 0, beat-level variants exit 1,
fork sibling unit-06-v2.json exit 1, second same-id file exit 1.

## Gates
review_check exit 0 all three reviews; check_types 99 files 0 defects;
pdf_segment_check selftest 180/180, pdf_raise10_check 96/96;
INDEX rebuilt in this commit, build_index --check exit 0, single census
line accept 85 / problems 9 / stale 4 (head INDEX was stale at 84/4/10
against r-895 reviews + queueR90 fixes — rebuilt, not quoted stale).

ACTION REQUIRED Ravi: owner resp PDF-SEGMENT r16 (ab_existing refuse)
and PDF-RAISE10 r10 (verdict-fail gate, STAMP80 half included);
verify IMG-EDIT v7 + VID-FIND v7 (r8 rounds, queueR90).
ACTION REQUIRED Noema main: owner resp+v8 PDF-SEG-DRAFT and
PDF-PANEL-IMAGE (job 3 round 2 / job 4 gates), stale review
AB-PICK v11; AB_MODEL review still owed.
Lanes paused; nothing minted here.
