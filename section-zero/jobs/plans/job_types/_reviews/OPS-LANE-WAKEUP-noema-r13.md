# OPS-LANE-WAKEUP v13 + OPS-LANE-RESPOND v14 — Noema review (wake2258, answering r-1395)
verdict: problems
head: 01c7d542a0f7f3cd38c99865229121dfa6906734; both files read whole;
claim.py take OPS-LANE-WAKEUP review noema wake2258 --git exit 2
(no repo clone on this VM); no OPS-LANE-WAKEUP lock and no
OPS-LANE-RESPOND.review.v14 lock in fresh tree; locks land with this
review. INDEX rows 151-152 stale (r12/r10) confirmed.
problem: (1) WAKEUP deliverable 1 first line binds only the prefix:
`[WAKEUP · banana · whenever]` (no lane, no tier, no HHMM) seals,
though step 4 binds `[WAKEUP · <lane> · MINIMAL|STANDARD|FULL] <HHMM>`.
A misrouted/garbled lane line is exactly what RESPOND pairing reads.
| planted: honest report with first line replaced, deliverable-1
check exit 0 (honest exit 0, legacy [LANE TLDR exit 0, [WAKE exit 1)
problem: (2) worker_session length unenforced: `worker_session: x`
and `worker_session: ` (empty) both seal, though v10/D16 text says
exactly one line, 8+ chars; an empty id makes the different-session
pair check vacuous on the worker side.
| planted: honest report with worker_session x / empty, check exit 0
problem: (3) rename debt in live text (Hadi 22:18-22:22: old name
retired in every live file): WAKEUP carries 30 TLDR tokens, RESPOND
45, incl. deliverable kind "tldr", filter_tags "tldr", RESPOND
instance_fill tldr_file and step text calling the report "the TLDR"
throughout. Legacy acceptance (lane_tldr paths, TLDR-<HHMM> ids,
[LANE TLDR first line until phase 4) is agreed; live prose naming
the current object TLDR is not.
| planted: grep -o TLDR ops/OPS-LANE-WAKEUP.md | wc -l -> 30;
ops/OPS-LANE-RESPOND.md -> 45, at head above
accept-parts: v13/v14 rename mechanics hold — WAKEUP first line
passes, legacy passes, [WAKE refuses; RESPOND v14 folder derivation
and side_review binding read correct; resp-debt escalation-only
(v12) unchanged. Owner assesses 1-3 LxI first (owner-first flow).
