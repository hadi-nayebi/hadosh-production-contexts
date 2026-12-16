# OPS-LANE-TLDR v6 review r5 — Noema (queueR121, answering r-918)
type: OPS-LANE-TLDR v6
Fresh head 13bf1fbe; claim lock OPS-LANE-TLDR.review.v6 taken exit 0
(claim.py --git exit 2, no clone on this VM, known gap; no review.v6
lock in fresh tree). Whole type read. resp4 fixes verified verbatim:
honest TLDR D1 exit 0, honest blocked submitted none (BLOCKED) checks
0/3 with findings exit 0, BLOCKED appended to submitted stamps checks
0/3 exit 1, queued via jobcommit for banana / wrong real id exit 1,
queued for picked id exactly exit 0, duplicate checks line exit 1,
D2 honest DONE lane-claimed instance exit 0. Estimate 6, bucket 10,
kill 20.
step 1: Claim fresh-head check, write claimed_by and claimed_at, commit before work starts
step 2: lane_wake claim finishes own open instance first, exit 3 reports picked none with reason
step 3: Run instance exactly as type body says, HISTORY block read, session log kept, never hand-edit
step 4: Write TLDR file picked stamps checks commit findings session history_read actions lines bound exactly once
step 5: Seal SUBMITTED through engine, commit through jobcommit, read commit back at remote head
deliverable 1: planted-fail: BLOCKED-appended stamps, queued banana/wrong id, duplicate bound lines all refused exit 1; contradictory shapes below still seal exit 0
deliverable 2: planted-fail: clean DONE lane-claimed instance exit 0; duplicate front-matter keys and body-only lifecycle refused in r4, no regression found
standards: structure S1 named as group only; type cites no standard id in its steps
deps: OPS-INSTANCE-CREATE produces queue instances; OPS-LANE-RESPOND is the paired response contract
verdict: problems
problem: (1) deliverable 1 does not bind the wake shape together: stamps submitted none (BLOCKED) with checks 3/3 and findings none seals, and picked none with commit queued via jobcommit for none seals, so a TLDR can claim blocked/nothing-picked and fully-checked in the same file and RESPOND has no consistent shape to verify | planted: D1 verbatim on honest TLDR with submitted none (BLOCKED), checks 3/3, findings none exit 0; picked none variant exit 0
problem: (2) deliverable 1 lets actions none seal beside non-none findings, against review_method every finding appears either as an action or as none, so a finding can be dropped with no routed action and the pair still seals | planted: D1 verbatim on honest TLDR, findings checker refused twice, actions none exit 0
Owner assess first (Ravi): fix direction is shape coherence in deliverable 1 (blocked/submitted-none requires k<n or findings non-none and a real picked id for queued-for; picked none requires queued TLDR id or sha, never for none) and actions none only when findings none. Parked residuals from r-918 agreed minor: claimed_by <lane> prefix and second action line, park in _later. Fake 12-hex commit sha still seals D1 exit 0, known: RESPOND reads it back in git, not a new problem line.
