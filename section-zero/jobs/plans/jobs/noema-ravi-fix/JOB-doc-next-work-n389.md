---
id: N-389
row: DOC-NEXT-WORK
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:31 EST"
attempts: 1
report: JOB-doc-next-work-n389.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:28"
end: "17:31"
branch: muse/sz-jobs
---

# N-389 DOC next-effective-work ranking — what unblocks plan_ready fastest (read-only grep/read, no code run)

ARC: ALL — ranking only, no beat/ARC step claimed. Sources: audits N-372–N-380 in this
directory (esp. N-375 skip, N-376 retired, N-377 clocks, N-378 Ravi-only, N-379 plan_ready).
Never self-review; reviewer ravi pending-review. Max 3, ranked by beats unblocked per unit work:

1. **FIRST: one Ravi ruling pack — no worker can substitute.** (a) Name ONE authoritative
   copy/clock: B083–B109 frag_new = J0118 −6.547s, B059–B064 staged→J0118 +10.490s, all
   other offsets heterogeneous, no global rebase (N-377); same ruling must carry strict
   Ravi-only construction (`voices.hadi=null`, order=[ravi]) since the non-authoritative
   copies advertise Hadi variants across B050–B107 (N-378). (b) Fix the gate: plan_ready
   requires "blockers: [] and reviewer signed" yet 237/276 JOBs are pending-review and
   workers may not self-review, so 0 yes is structural (N-379) — Ravi batch-signs, or split
   `job_done` (worker) vs `beat_plan_ready` (reviewer), with frontmatter `plan_ready` +
   enumerated `blockers: []` required. (c) Exit retired B090/B091/B098/B100/B101/B103/B104
   and phantom B069/B070 from the denominator (N-376, N-379). One decision session unblocks
   every downstream PLAN/integrate and makes plan_ready measurable at all.
2. **SECOND: one primary sync, then stop re-observing SKIP beats.** Sync flower/+workshop/+
   pair/+comment/+grounded/+five/+continuity/ (30 titled W SKIP, non-retired incl.
   B039/B042/B044–B048/B070/B088/B089/B092–B097/B099/B102/B105–B107) plus fragment JSON
   text b051-055 and B055/B056 context (CODE SKIP B053–B056) into sz-jobs, or reassign rows
   to a machine holding them (N-375). B108–B111 have no primary to sync — authoring/
   ratification or deletion only, never observe dispatch (N-375 claim 2). Until this lands,
   every refill worker on these rows is duplicate restatement (primary absent in 123 JOBs, N-379).
3. **THIRD: measurement bundles on primary-reachable beats only — evidence, not prose.**
   Per beat, close its enumerated blockers in one pass: placed Ravi take + measured onsets
   (unmeasured in 91–93 JOBs), 13-arrow count/labels (unverified 106), C-cut frames keyed
   (36) and player frames verified (51), empty picture nodes (27) (N-379 claim 2) — anchored
   relatively to placed voice per the clock ruling in #1, reviewer ≠ owner. This is the only
   work that can empty a beat's `blockers: []`; more observe/DOC prose closes none of these
   fields and should not be dispatched as plan_ready progress. Dashboard/STATS repair
   (N-372/N-373/N-374/N-380: 137 missing rows, `?` placeholders, loop-1658 scan) ranks below
   all three — it fixes counting, not a single beat's readiness.

Gaps: ranking inherits audit snapshots (~17:26–17:29 EST); no beat-level blocker census
exists until #1b frontmatter lands, so "first beat to yes" cannot be named from audits.
plan_ready=no, gaps_closed=0, json_writes=0.

STATS: `N-389,ALL,DOC,17:28,17:31,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
