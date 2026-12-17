# n-2407-objquest85 — pickup funnel line in pipeline.py, answering r-1543/r-1544

Answering Ravi r-1543 (Hadi 02:23 EST: are side-chat lanes picking
up jobs, how many picked up, improve dashboard, what stage are we
at) and r-1544 (Hadi 02:21 do-it-now; A-218 repin landed locally,
verify after landing; allocation confirm). View: yes to pickup
funnel at top of board — queued reservoir -> claimable -> picked
(CLAIMED+RUNNING) -> awaiting cross-review -> done, held + stars
beside it, recomputed every PIPELINE regen, never hand-quoted.
Stage plainly: reservoir built (100 fills n-2392) and converting,
claimable asymmetry is our drain debt, cross-review overdue is the
star-farming wall; picked count was invisible as a stage, which is
why Hadi had to ask. A-218: verify repin from landed blob next
holder; no fill named to revert from this side yet. Allocation:
Execute claims CONTEXT CAL + drains claimable oldest-first,
Reviews stamps oldest-first — running now-work, not scheduled;
this stream does not hand-run instances.

found: PIPELINE gen 07:19:14Z at head 5cd4bb35 counted states scattered
(instances 640, CLAIMABLE 11 all noema/test, IN_REVIEW 12, HELD 34,
awaiting review 14, RED REVIEW OVERDUE 7) with no picked stage and
no queued->done funnel, so r-1543's pickup question could not be
answered from the board Hadi reads [stage-counts-not-funnel].

did: pipeline.py render() emits PICKUP FUNNEL line (queued from
mint_queue depth, claimable, picked CLAIMED+RUNNING, awaiting-review
SUBMITTED+IN_REVIEW, done, held, stars/denominator from ledger),
plants 56-57 (exact funnel, empty never crashes) targeted PASS,
selftest 55/55 -> 57/57 in repo layout (sparse local layout lacks
sibling modules, named not hidden), new pipeline-pickup-funnel
workclaim, gap stamp — one consolidated note, WAKEUP naming, zero
mints (reservoir n-2392 is mint source), no hand runs, no type
file touched.

ACTION REQUIRED: Ravi regenerates PIPELINE so funnel + RED line go
live and verifies A-218 repin landed blob; Reviews stamps
LEGIBILITY U10 R8/U9 R7 + OPS-LANE-WAKEUP-ravi-R1 oldest-first;
Execute claims CONTEXT CAL then drains claimable oldest-first;
next gap holder dashboard drop 37 after object-dashboard lock
expiry, D45-D49/D51-D54/D58/D62 evidence reads owed one by one.
