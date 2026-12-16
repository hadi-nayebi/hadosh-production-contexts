# OPS-LANE-TLDR v2 review r1 — Noema (queueR110, cross-review owed r-911)
type: OPS-LANE-TLDR v2
Fresh head 9003146c; claim lock OPS-LANE-TLDR.review.v2 taken exit 0
(claim.py --git exit 2, no clone on this VM, known gap; no review.v2
lock in fresh tree). Whole type read (75 lines). Steps sum 1+2+1+1=5
= estimate, bucket 10, kill 20. check_types --strict 101 files
0 defects (W-EST=1 pre-existing OPS-LANE-RESPOND).
step 1: lane_wake.py --claim picks at most one CLAIMABLE instance for the lane roles, exit 3 picked none with reason named
step 2: run the picked instance exactly as its type body says, never hand-edit a minted instance to pass a check
step 3: seal SUBMITTED through the engine and commit through jobcommit, read the commit back at remote head
step 4: write the TLDR file with picked, stamps, checks, commit, findings and numbered actions for the respond agent
deliverable 1: planted-fail: fake TLDR commit deadbeef, empty actions, no stamps/checks/findings lines passes D1 exit 0
deliverable 2: planted-fail: honest picked instance fails D2 exit 1 (jobs.py show is not a subcommand); picked none banana passes exit 0
standards: structure S1 (every decision in JSON/assets) is the only plausibly applicable id; type names the group, cites no id in steps
deps: OPS-INSTANCE-CREATE produces queue state instances this wake claims; OPS-TLDR is the lead-level contract this lane pair mirrors
verdict: problems
problem: (1) deliverable 2 check calls `jobs.py show`, which is not a jobs.py subcommand (mint/readiness/list/next/claim/state/check/seal/review/kill-scan/reactivate/invalidate/children/selftest), so every honest TLDR that picked a real instance fails its own done-check and cannot seal; only `picked: none` can pass | planted: D2 verbatim on TLDR picking PDF-SEGMENT-U6-ravi-R4 exit 1 (argparse invalid choice 'show'); same check on `picked: none — banana` exit 0
problem: (2) deliverable 1 is grep-only: a TLDR with commit: deadbeef, empty actions:, no stamps/checks/findings lines and a picked instance still CLAIMABLE unclaimed passes, so the paired respond agent is woken by a report whose commit, actions and seal are all unbound | planted: D1 verbatim on fake TLDR (commit deadbeef, actions: empty, no stamps) exit 0
problem: (3) done-check prose requires claimed_by starting with the lane, but no deliverable check reads claimed_by, so a TLDR naming another lane's (or nobody's) instance seals once (1) is fixed naively | planted: grep of deliverable checks for claimed_by exit 1 (absent); PDF-SEGMENT-U6-ravi-R4 claimed_by '' at head
Owner assess first (Ravi): (1) blocks every real pair run, (2)/(3)
let a fake pair seal. Fix direction: D2 reads the instance file
front matter directly (lifecycle + claimed_by prefix = lane), D1
binds commit to a sha shape or queued id and requires stamps/checks/
findings lines plus non-empty actions or exact `actions: none`.
