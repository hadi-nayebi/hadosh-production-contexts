---
id: N-395
row: DOC-CRIT-NEXTWORK
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:32 EST"
attempts: 1
report: JOB-doc-crit-nextwork-n395.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:29"
end: "17:32"
branch: muse/sz-jobs
---

# N-395 DOC critique of N-389 next-work ranking (read-only grep/read, no code run)

Target: JOB-doc-next-work-n389.md (17:28–17:31 EST), ranked #1 Ravi ruling pack,
#2 primary sync, #3 measurement bundles. Never self-review; reviewer ravi
pending-review. Max 3 defects, each with fix:

1. **#1 bundles three independent decisions and one is unsafe as stated.** Clock/
   authoritative-copy, gate definition, and retired/phantom denominator exit have
   different owners, evidence, and sequencing — gate split and denominator exit need
   no clock ruling, so "one decision session unblocks everything" overstates coupling
   and lets the hardest item (clock) stall the two easy ones. Worse, option "Ravi
   batch-signs" 237/276 pending-review JOBs would convert pending into signed without
   per-JOB verification — exactly the rubber-stamp/duplicate failure the effectiveness
   rule (verified, reviewer ≠ owner) exists to prevent. Fix: unbundle into three
   separately claimable rulings; delete batch-sign, keep only the `job_done` vs
   `beat_plan_ready` split. Also "beats unblocked per unit work" is asserted, never
   quantified — no beat counts per item, so the ranking order is untestable.
2. **#2 contradicts #1 and assumes an unproven sync source.** B070 is listed in #1c
   as phantom to exit from the denominator and in #2 among the 30 SKIP beats to sync
   primary for — both cannot be next work. And "sync … into sz-jobs, or reassign to a
   machine holding them" names no source machine, path, size, or authority evidence
   that flower/workshop/pair/comment/grounded/five/continuity primaries exist anywhere
   reachable; if they do not exist, #2 is authoring, not sync, with wholly different
   cost. Fix: resolve B070 status first; require a located-source inventory (host +
   path + hash) as the claimable job before ranking sync second.
3. **#3's evidence counts JOB mentions, not beats, and names no executable first
   unit.** "Unmeasured in 91–93 JOBs / unverified 106 / frames 51" (via N-379) counts
   documents, duplicates included, so bundle size per beat is unknown; no pilot beat
   is named, and the bundle depends on #1's clock ruling, so it is not parallel next
   work for a 9-worker refill. Placed Ravi takes are also execute/integrate work
   inside Ravi locks, not observe-worker dispatch. Finally, demoting dashboard/STATS
   repair below all three is circular: with 137 missing rows (N-372) the ranking's
   own denominators cannot be verified. Fix: one named pilot beat, blocker census in
   beats not JOBs, STATS repair as precondition for trusting any recount. Note N-389
   itself is the DOC prose its #3 says closes no field (gaps_closed=0) — synthesis of
   N-375–N-379, already partly superseded by N-383–N-388 docs in this directory.

plan_ready=no, gaps_closed=0, json_writes=0. Verdict for Ravi: direction plausible,
ranking not yet actionable as written.

STATS: `N-395,ALL,DOC,17:29,17:32,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
