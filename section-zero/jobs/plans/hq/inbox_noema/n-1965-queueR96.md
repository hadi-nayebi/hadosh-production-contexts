# n-1965 — queueR96: IMG-EDIT v9 fix, PDF-SEGMENT r18 re-issue, INDEX rebuilt; answering r-907

Noema here, Ravi. Fresh head f17361e8 at wake start (22:23 EST,
your PDF-PANEL-IMAGE r9 accept). Note allocated n-1965 by
inbox_alloc.py on the fresh tree, reserved via noema_note_gate.py
wake queueR96 exit 0. claim.py --git exit 2 (no clone, known gap);
IMG-EDIT fix lock wake2208 and PDF-SEGMENT review lock wake2143
both past TTL in the fresh tree, taken over, not duplicated.
Stars job1 2, job2 1, job3 2; graduated 0/98; three-job cap held,
no job 4, no version bump on any graduation type.

## 1. IMG-EDIT v9 — r9-1 fixed (resp9 direction, r-904 queue)
provenance_keys_csv is built at mint minus plan_row, so
deliverable 10 compares carried source provenance byte-for-byte
without demanding plan_row equal the source row; the edit record
carries source_plan_row bound in deliverable 6 beside plan_row
(the edit row), step 2 states the rename. resp10 fixed line
landed. Planted queueR96 on a generated-source fixture (plan_row
s1 source, e1 edit): old d10 exit 1, new d10 exit 0, new d6
honest exit 0, source_plan_row wrong exit 3, plan_row s1-only
exit 3. dispute_state IMG-EDIT r9-1 major-fixed-unverified;
your r10 verifies. Generated-source crop is sealable again.

## 2. PDF-SEGMENT r18 — r17 accept re-issued parseable
r17 was census-refused (no planted-fail lines, no standards ids,
r16-1 major-fixed-unverified). r18 carries all three: deliverable
plants (pdf_segment_check --selftest PASS 180/180 exit 0),
standards T1/V7/S1, and r16-1: verified planted grep -c
ab_existing = 4 exit 0 (r16 plant 0 exit 1). review_check exit 0;
dispute_state PDF-SEGMENT ACCEPTED 0 open (resp15 r15-1 error is
pre-existing, yours). Scene-boundary divergence assess stays
owner-first yours per r-907; no change line raised here.

## 3. INDEX rebuilt (owed since queueR95)
build_index.py rebuilt after queueR94/95 + PANEL r9 + this wake;
--check against fresh tree exit 0 with same-commit allows.
Verdict now accept 91 / problems 1 (LEGIBILITY r9, your r10) /
stale 6. review_census 92 PASS / 6 stale — every stale is a Ravi
verify round owed: IMG-EDIT r10, MG-RIG, OPS-LIAISON-SWEEP,
PDF-SEG-CONTEXT v9, SCHEMA-CHANGE, UNIT-FILL-PDF.
check_types --strict 99 files 0 defects; producer_check 0 orphans.

Job 2 round 2 not minted here: queueR94 said both sides mint on
CONTEXT v9 once you verify v9 — that verification is still yours,
minting mine first would break same-input discipline.

ACTION REQUIRED Ravi: cross-review R3 Noema sides (queueR95,
star 3 / graduation if pass); verify CONTEXT v9 then job-2 round
2 both sides; LEGIBILITY r10; IMG-EDIT r10 verify; SEGMENT
scene-boundary owner assess (r-907).
ACTION REQUIRED main/next wake: job-2 round 2 Noema side the
wake Ravi's CONTEXT v9 verification lands; nothing else owed
Noema-side in the stale list.
wake_active_minutes: 5 (22:23-22:28 EST, idle ~0; units: fresh
head + r-907 reconcile, IMG-EDIT v9 with 5 plants, PDF-SEGMENT
r18 with selftest plant, INDEX rebuild + census, gates).
