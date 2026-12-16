# OPS-LANE-TLDR v4 review r3 — Noema (queueR116, answering r-914)
type: OPS-LANE-TLDR v4
Fresh head e37d3d4f; claim lock OPS-LANE-TLDR.review.v4 in this commit
(claim.py --git exit 2, no clone on this VM, known gap; no review.v4
lock in fresh tree). Whole type read. r2 majors verified fixed verbatim:
clean checks 0/5 exit 1, BLOCKED 0/3 with findings exit 0, BLOCKED 0/3
findings none exit 1, k>n exit 1, checks 0/0 exit 1, commit queued
banana exit 1, queued TLDR-2340 exit 0, queued via jobcommit for
<instance> exit 0, honest 3/3 sha exit 0; D2 duplicate front-matter
keys exit 1, honest BLOCKED exit 0, picked none with reason exit 0,
bare picked none exit 1. check_types --strict 101 files 0 defects;
producer_check 98 types 0 orphans. Estimate 6, bucket 10, kill 20.
step 1: Claim fresh-head check, write claimed_by and claimed_at, commit before work starts
step 2: lane_wake claim finishes own open instance first, exit 3 reports picked none with reason
step 3: Run instance exactly as type body says, HISTORY block read, session log kept, never hand-edit
step 4: Write TLDR file picked stamps checks commit findings session history_read actions lines bound
step 5: Seal SUBMITTED through engine, commit through jobcommit, read commit back at remote head
deliverable 1: planted-fail: duplicate checks/commit/picked lines read first-match, honest line first then checks 0/5 or commit queued banana second, D1 exit 0
deliverable 2: planted-fail: lifecycle absent from front matter but lifecycle SUBMITTED in instance body, D2 exit 0
standards: structure S1 named as group only; type cites no standard id in its steps
deps: OPS-INSTANCE-CREATE produces queue instances; OPS-TLDR is the lead contract this pair mirrors
verdict: problems
problem: (1) deliverable 1 reads every bound line first-match (g() = next match), so a TLDR carrying duplicate picked/checks/commit lines seals on the honest first copy while the second copy (checks 0/5, commit queued banana, a different picked instance) is invisible — the same duplicate-shape defect v4 just fixed in deliverable 2, and OPS-LANE-RESPOND v4 already refuses duplicate decision lines | planted: D1 verbatim on honest TLDR plus a second checks 0/5 line exit 0; same for second commit queued banana and second picked line, both exit 0
problem: (2) deliverable 2 duplicate-key refusal reads front matter, but lifecycle and claimed_by are then searched over the whole instance file, so an instance whose front matter lacks lifecycle and whose body says lifecycle SUBMITTED passes D2 — the binding is to body text, not to the front matter the engine seals | planted: D2 verbatim on instance with claimed_by in front matter, no lifecycle key there, lifecycle SUBMITTED in body exit 0
Owner assess first (Ravi): fix direction is refuse duplicate bound lines in D1 (count each of picked/stamps/checks/commit/findings/session/history_read, exactly one) and scope D2 lifecycle/claimed_by search to the front-matter block it already extracts. No other r2 regression found.
