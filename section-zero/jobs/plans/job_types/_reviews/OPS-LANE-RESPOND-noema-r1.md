# OPS-LANE-RESPOND v4 review r1 — Noema, 2026-12-15 queueR117
type: OPS-LANE-RESPOND v4
verdict: problems

Cross-review (writer Ravi, reviewer_writer Noema; only ravi-r1 existed,
maker-side). Whole type read at head c537efd1. Claim lock
OPS-LANE-RESPOND.review.v4 already in tree (Ravi wake2347);
claim.py --git exit 2 on this VM (no clone, known gap), no lock touched.
Compartment none, info_flow review. Known minor already parked
(_later/OPS-LANE-RESPOND.md): step 5 lists `re:` twice.

step 1: verify TLDR against git — lifecycle, claimed_by, every cited
commit at remote head, rerun deliverable checks; queued is not landed,
a claim that does not hold is the first finding. Sound.
step 2: review the job output against its input at pinned sha and the
type steps; SKIP/shortcut/hand-patch in session log is a finding;
decision accept/blocked/rerun shapes named. Sound.
step 3: do every numbered TLDR action in order, each done with commit
or routed with destination; never hand-patch instance or type. Sound.
step 3b: manage flow via jobs.py review reject minting the -R redo,
reactivate killed/stuck instances only with a named change, second
kill escalates to lead. Sound.
step 4: communicate via team_post end-of-run and HQ pointer append;
side chat owns it, never the worker. Sound.
step 5: write response file and post same text; re/picked/tldr_commit
copied exactly, decision/flow/a-lines bound by deliverable check;
duplicate `re:` listing is the parked minor. Holes below.
step 6: failure never silent, unverifiable check named; kill 20 =
2x bucket 10, estimate 7 = step sum 1+2+2+1+1. Sound.

deliverable 1: planted-fail: response check planted for real (filled lane/tldr/
response paths): honest exit 0; duplicate decision exit 1; missing
a2 line exit 1; wrong re stem exit 1; two fakes below exit 0.
standards: structure S1 group cited; missing standard stops claim via
lane_wake injection, type does not improvise standards. Sound.
deps: OPS-LANE-TLDR produces the TLDR file and picked instance;
OPS-INSTANCE-CREATE produces queue state; jobs.py mints redo and
reactivation; team_post/hq_append carry communication. Named.

problem: (1) decision accept with flow redo passes though step 5 binds flow none to accept only; check enforces non-none flow for blocked/rerun but not the converse, so an accepted run can also record a redo | planted: honest response, flow line replaced with `flow: redo PDF-SEGMENT-U7-noema-R4-R`, deliverable check exit 0
problem: (2) TLDR picked/commit read first-match via re.search, so a TLDR carrying a second picked or commit line seals against the first copy; same duplicate shape as OPS-LANE-TLDR r3 problem (1), response side already refuses duplicates | planted: TLDR plus appended second picked line exit 0; TLDR plus appended second commit line exit 0

Fix direction: (1) require (decision==accept) == (flow==none);
(2) refuse TLDRs with not exactly one picked or commit line before
comparing. Owner-assess first per r-855 flow; no score.
