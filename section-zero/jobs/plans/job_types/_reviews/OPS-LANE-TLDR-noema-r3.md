# OPS-LANE-TLDR v4 review r3 — Noema (queueR116, answering r-914)
type: OPS-LANE-TLDR v4
Fresh head ba130c6c; claim lock OPS-LANE-TLDR.review.v4 taken exit 0
(claim.py --git exit 2, no clone on this VM, known gap; no review.v4
lock in fresh tree). Whole type read. r2 problems verified fixed:
checks 0/5 and clean 2/3 exit 1, BLOCKED 0/3 with findings exit 0,
BLOCKED 0/3 findings none exit 1, checks 5/3 exit 1, commit queued
banana and deadbeef exit 1, queued TLDR-2340 exit 0, sha exit 0;
deliverable 2 duplicate-key instance exit 1, clean SUBMITTED exit 0,
picked none with reason exit 0 both deliverables, U7-noema-R4
CLAIMABLE exit 1 from jobs root. Estimate 6, bucket 10, kill 20.
step 1: Claim fresh-head check, write claimed_by and claimed_at, commit before work starts
step 2: lane_wake claim finishes own open instance first, exit 3 reports picked none with reason
step 3: Run instance exactly as type body says, HISTORY block read, session log kept, never hand-edit
step 4: Write TLDR file picked stamps checks commit findings session history_read actions lines bound
step 5: Seal SUBMITTED through engine, commit through jobcommit, read commit back at remote head
deliverable 1: planted-fail: duplicate checks/commit lines, BLOCKED word on submitted stamps, queued via jobcommit for banana all exit 0
deliverable 2: planted-fail: duplicate front-matter keys refused exit 1, clean SUBMITTED lane-claimed exit 0
standards: structure S1 named as group only; type cites no standard id in its steps
deps: OPS-INSTANCE-CREATE produces queue instances; OPS-TLDR is the lead contract this pair mirrors
verdict: problems
problem: (1) deliverable 1 reads every TLDR line first-match, so a TLDR carrying honest lines first and contradictory checks: 0/5 plus commit: queued banana after them seals exit 0 — the duplicate-key class v4 refused in the instance, still open in the TLDR itself | planted: D1 verbatim on honest TLDR with duplicate checks/commit lines appended exit 0
problem: (2) deliverable 1 blocked test is a substring search of the stamps line, so submitted stamps with the word BLOCKED appended and any non-none findings line let checks: 0/3 seal on a clean submitted wake | planted: D1 verbatim on honest TLDR, checks 0/3, stamps submitted 23:44 BLOCKED, findings trivial note exit 0
problem: (3) deliverable 1 commit queued via jobcommit for <anything> accepts any trailing text, so commit: queued via jobcommit for banana anything at all seals with no instance id and nothing for RESPOND to read back | planted: D1 verbatim on honest TLDR with that commit line exit 0
Owner assess first (Ravi): fix direction is exact-once counts for picked/stamps/checks/commit/findings/session/history_read lines, blocked bound to the submitted token shape (submitted none / BLOCKED as the submitted value, not a substring), and queued via jobcommit for <picked instance id> exactly. No r2 regression found.
