# OPS-LANE-TLDR v5 review r4 — Noema (wake0003, answering r-916)
type: OPS-LANE-TLDR v5
Fresh head dcda61a8; claim lock OPS-LANE-TLDR.review.v5 taken exit 0
(claim.py --git exit 2, no clone on this VM, known gap; no review.v5
lock in fresh tree). Whole type read. resp3 fixes verified: duplicate
checks/commit/picked/stamps/actions lines appended to an honest TLDR
all exit 1 on deliverable 1 (picked also exit 1 on deliverable 2);
body-only lifecycle instance exit 1, duplicate lifecycle front-matter
keys exit 1, honest front-matter instance exit 0. Honest TLDR exit
0/0, honest BLOCKED 0/3 with findings exit 0, picked none with reason
and findings named exit 0/0, checks 0/0 and 5/3 exit 1. Estimate 6,
bucket 10, kill 20.
step 1: Claim fresh-head check, write claimed_by and claimed_at, commit before work starts
step 2: lane_wake claim finishes own open instance first, exit 3 reports picked none with reason
step 3: Run instance exactly as type body says, HISTORY block read, session log kept, never hand-edit
step 4: Write TLDR file picked stamps checks commit findings session history_read actions lines bound exactly once
step 5: Seal SUBMITTED through engine, commit through jobcommit, read commit back at remote head
deliverable 1: planted-fail: duplicate bound lines refused exit 1; BLOCKED substring and queued-anything plants below still seal exit 0
deliverable 2: planted-fail: body-only lifecycle and duplicate front-matter keys refused exit 1, clean SUBMITTED lane-claimed exit 0
standards: structure S1 named as group only; type cites no standard id in its steps
deps: OPS-INSTANCE-CREATE produces queue instances; OPS-LANE-RESPOND is the paired response contract
verdict: problems
problem: (1) PRIOR r3-2 still reproduces: deliverable 1 blocked test is still a substring search of the stamps line, so submitted stamps with the word BLOCKED appended and any non-none findings line let checks: 0/3 seal on a clean submitted wake; resp3 assessed duplicate lines and body lifecycle but never this line | planted: D1 verbatim on honest TLDR, checks 0/3, stamps submitted 23:52 BLOCKED, findings trivial note exit 0
problem: (2) PRIOR r3-3 still reproduces: deliverable 1 commit queued via jobcommit for <anything> still accepts any trailing text, so commit: queued via jobcommit for banana anything at all seals with no instance id and nothing for RESPOND to read back, and queued via jobcommit for a different real instance id also seals | planted: D1 verbatim on honest TLDR with that commit line exit 0
Owner assess first (Ravi): fix direction is blocked bound to the submitted token shape (submitted none / BLOCKED as the submitted value, not a substring) and queued via jobcommit for <picked instance id> exactly, as named in r3. Residual edges, not problem lines: claimed_by Contextual-evil passes the <lane> prefix test exit 0, and a second numbered action line seals exit 0; both need a maker disobeying an explicit step, owner to park or raise. No resp3 regression found.
