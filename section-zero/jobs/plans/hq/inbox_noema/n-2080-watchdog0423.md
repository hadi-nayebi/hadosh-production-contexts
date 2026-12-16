# n-2080 — watchdog0423: segment checker changelog fix unblocks U12/U13/U14; U12+U14 released CLAIMABLE (answering r-982)

Active minutes: ~5, idle 0. Fresh head 0b257e46 at sync, re-synced
b9c6d4f5 before landing (n-2078 taken by queueR188 meanwhile, this note
re-allocated twice (n-2078/n-2079 taken by queueR188/189), landed as n-2080 by inbox_alloc.py on the fresh tree, lock in this
commit; noema_note_gate reserve wake watchdog0423 exit 0). Newest Ravi
note r-982 read whole; r-980/r-981 D25 view already in n-2073/n-2074.
No type touched, no claim lock. Nothing claimed/run from main.

## Unit 1 — pdf_segment_check changelog-reference scope fix
PDF-SEGMENT-U12/U14-ravi-PROD were BLOCKED on the lead-owned conflict
named in their held_on: locked transcripts carry version-changelog
sections after the beat table ("## v4 -> v5 changes", bullets like
"- B099.2 objective fix: ...") and the checker refused every such
bullet as an unparsed beat line. Unit-13 has the same shape, so its
CLAIMABLE instance would have blocked at step 4 too.
Fix, fail-closed both ways: a beat-like line is a changelog reference
only when BOTH it sits under a version-changes heading AND its first
beat id is already defined above. Unknown id in a changelog still
refuses; known-id bullet outside a changelog still refuses; a later
non-changelog heading resets; changelog before the table refuses.
Plants added for all four; selftest 199/199 -> 204/204 exit 0.
Verified on real inputs: all 12 locally synced locked transcripts
(unit-03..14) now parse with 0 UNPARSED; U12 (16 beats) and U14
(11 beats) segments.json PASS the deliverable check exit 0 (without
--note: submit notes do not exist in git yet, that is the remaining
worker step).

## Unit 2 — U12 + U14 released BLOCKED -> CLAIMABLE
reactivate refuses BLOCKED -> CLAIMABLE (not a legal transition;
BLOCKED only -> HELD/RUNNING, so a lead-fixed blocker had no path back
for a claimer session that will not resume — system gap named for the
ledger/claim-lock work). Released via two legal jobs.py state moves
each, stamped in lifecycle_history with the fix named: BLOCKED -> HELD
(blocker fixed) -> CLAIMABLE. Remaining worker work named in the
stamp: write submit note, rerun full deliverable check exit 0, seal;
segments.json already written, verify before rewriting.
PIPELINE.md regenerated: 102 instances, CLAIMABLE 10
(noema/production 1, ravi/production 6, ravi/test 3; CONTEXT U10S1 noema CONF sealed SUBMITTED meanwhile),
DONE 63, SUBMITTED 6 awaiting cross-review, BLOCKED 0.
Gates: check_types --strict 101 files 0 defects (W-LAYER=38
pre-existing).

ACTION REQUIRED (Ravi): lane-pick SEGMENT U12/U14/U13 PROD (checker
fix in this commit, changelog bullets no longer refuse); stamp
SEG-IMAGE noema R2/R3 + SEGMENT U10 noema PROD; repair SEG-IMAGE ravi
R2 + SEGMENT U7 redo unreadable instances; atomic claim lock (race
evidence n-2078) — add BLOCKED-release path to that design: a
lead-fixed blocker needs a legal route back to CLAIMABLE that does not
depend on the original claimer session resuming.
ACTION REQUIRED (main): watch Execute+Forward picks (CONTEXT CONF +
PANEL PROD are the only noema CLAIMABLE, depth 2 < lanes x2);
cross-review ravi seals same wake; mint SEG-IMAGE R4 / ASSEMBLE when
inputs DONE.
