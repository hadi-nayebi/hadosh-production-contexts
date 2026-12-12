---
id: N-404
row: DOC-NEXTWORK-V2
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:33 EST"
attempts: 1
report: JOB-doc-nextwork-v2-n404.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:30"
end: "17:33"
branch: muse/sz-jobs
plan_ready: no
---

# N-404 DOC amended next-work v2 fixing N-395 critique of N-389 (read-only grep/read, no code run)

ARC: ALL — ranking only, no beat/ARC step claimed. Supersedes N-389 ranking where
below differs. Never self-review; reviewer ravi pending-review. Max 3 items, quantified
in beats/JOBs unblocked per 1 claimable unit; estimates are audit counts, not verified.

1. **UNBUNDLED rulings — 3 separately claimable, batch-sign DELETED (fixes N-395.1).**
   (a) Gate split only (`job_done` worker-set vs `beat_plan_ready` reviewer-set, N-387):
   1 Ravi ruling makes 237/276 pending-review JOBs measurable and kills 89 STATS `?`
   (only ~80/276 carry frontmatter `plan_ready:`, N-379) — unblocks 0 beats to ready by
   itself, and must NOT batch-sign: signing 237 unverified JOBs = rubber-stamp, banned.
   (b) Denominator exit: 1 ruling removes 9/111 ids — 7 retired B090/B091/B098/B100/
   B101/B103/B104 + 2 phantom zero-length B069/B070 (N-376) — leaving 102 ids scored.
   (c) Clock/authoritative-copy + Ravi-only lock (`voices.hadi=null`, order=[ravi]):
   1 ruling anchors 27 beats B083–B109 (frag_new=J0118−6.547s) + 6 beats B059–B064
   (+10.490s), heterogeneous elsewhere, Hadi variants advertised across B050–B107
   (58-beat range, N-377/N-378). (a)+(b) need no clock ruling and go first/in parallel;
   (c) stalls nothing else. Ranking test: (a) 276 JOBs/1 ruling > (c) 33 beats/1 ruling
   > (b) 9 ids/1 ruling, by measurability, not readiness.
2. **Located-source inventory BEFORE any sync; B070 removed (fixes N-395.2).** B070 is
   phantom (0s, no context/SOURCE_MAP row, N-375/N-376): exit per 1(b), never sync.
   N-389's named non-retired SKIP list counts 21 beats (B039/B042/B044–B048/B070/B088/
   B089/B092–B097/B099/B102/B105–B107); minus B070 = 20 sync candidates, not 30.
   First claimable job: 7-row inventory (flower/workshop/pair/comment/grounded/five/
   continuity) with host+path+hash+size per package, PASS=located / FAIL=not found.
   Sync ranked only for located packages (≤20 beats); any FAIL package is reclassified
   authoring/ratification with separate cost, never dispatched as observe/sync.
   B108–B111 (4 ids, no primary) stay author/delete only. Until inventory passes,
   refill on these 20 rows = duplicate restatement (primary absent in 123 JOBs, N-379).
3. **STATS precondition + beat census + 1 named pilot (fixes N-395.3).** Precondition,
   not last: recompute missing STATS set at execution — "137" is 137/156 (N-374) and
   137/163 (N-380) over different scopes (N-386), so no denominator is trusted until
   recomputed and deduped by id. Then 1 census job counts blockers in distinct beats
   (denominator 102 after 1b), replacing JOB-mention upper bounds: unmeasured onsets
   91–93 JOBs, 13-arrow unverified 106, player frames 51, C-cut 36, empty nodes 27
   (N-379) — none of these is a beat count. Pilot: B051 (primary-verified B051–B068
   range), conditional on preflight PASS (primary present, not retired/locked, clock
   ruling 1c covering it); if B051 fails preflight, pilot = next passing beat in
   B052–B068, named in census before dispatch. Bundle = placed Ravi take + onsets +
   13-arrow labels + keyed frames for that 1 beat, reviewer≠owner; placed-take work
   inside Ravi locks is Ravi execute/integrate, not observe refill. Parallel 9-worker
   refill until then: 1a/1b rulings, 7-row inventory, STATS recompute, beat census —
   measurement bundles are NOT parallel next work before 1c.

plan_ready=no, gaps_closed=0, json_writes=0. Falsifier: if census shows <20 of 102
beats blocked only by measurement, item 3 drops below authoring B108–B109.

STATS: `N-404,ALL,DOC,17:30,17:33,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
