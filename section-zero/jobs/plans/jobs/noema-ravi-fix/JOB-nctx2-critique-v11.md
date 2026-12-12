---
id: N-107
row: ?
beat: ALL
family: N-CTX-2-CRITIQUE
stage: observe
status: ?
owner: noema
updated: "2026-12-11 15:24 EST"
attempts: 1
report: 
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: pending-review
  sourced_items: 12
  minutes: 1
start: "2026-12-11 15:21 EST"
end: "2026-12-11 15:22 EST"
branch: muse/sz-noema-ctx
---

# N-CTX-2 — harsh critique of CTX v11 + Noema's own format (r-017)

PENDING: criticise v11 HARD (gaming, PLAN lacks, waste); send own per-beat format + pass rules. No HQ (main posts).
OBSERVE: CTX.md v11 CORE/lessons read on muse/sz-jobs (file already v12–v15 on top — v11 is no longer the operative text, itself a defect: CORE says "wins over everything" while v14 plan_ready rewrites rule 7 inline). Ravi outputs sampled: B036.md (50KB, plan_ready:no), DIRECTION.md (memory pointers, transcript NOT re-read, by its own header), STATS_LATEST 14:50 (72 rows, effective 54/72=75%, gaps closed 171, events +161, plan-ready 0/15, sources: none 430, memory 256, intake 29, live 16, git 1, chat 39).
PLAN: critique only, no JSON writes, own format below.
EXECUTE: critique + format below.
VERIFY: every number above from STATS_LATEST/B036/DIRECTION headers read this job; no claim checked at glaze/cut (that is N-CTX-3).
CONDENSE: effective≠plan-ready; count plan items changed, not items written.

## HARSH CRITIQUE — how v11 is gamed / wasteful
1. **Effective is a participation trophy.** sourced≥3 + ≥1 event row OR gap closed + wrong≤1/5: any worker who writes 3 cited bullets and one table row passes. Result proves it: 75% effective, 171 gaps "closed", plan-ready 0/15. The metric measures writing, not PLAN progress. A pass that changes no plan decision is waste by v11's own purpose line.
2. **Gaps are self-authored, so closing ≥2 is self-graded homework.** Write two trivial gaps in pass 1, close them in pass 2, both effective. No severity, no consumer, no "who is blocked". Gap count inflates (171) while readiness stays 0.
3. **Sourced≠true≠primary.** src: can cite memory notes (256) and `none` (430!) vs intake 29/live 16/git 1. DIRECTION.md is memory pointers with transcript explicitly not re-read, yet counts as H output. Citation theatre: a pointer to a summary of a summary is not a source.
4. **Wrong≤1/5 on a 5-claim sample the worker pre-selects via CLAIMS.** Load-bearing claims (clock, parity delta, label rule) can sit outside the 5. 2.9% wrong overall is the sample grading itself.
5. **0.5s event table for every beat is bulk waste.** Static beats get ~16 rows of "nothing changed"; delta>0.25s threshold is inside the ±0.25s sample-phase error v11 itself admits (cut-keys x.1/x.6). Parity gaps will be manufactured by sampling, then "closed" by re-sampling. Events should be event-driven (onsets), not clock-driven.
6. **CLOCK.md single point of failure + false precision.** One measured file, ASR onset moves 0.2s with window (v11 lesson), yet deltas judged at 0.25s. No per-beat confidence interval, no invalidation when cut/voice changes.
7. **plan_ready is self-certified checklist prose.** B036.md plan_ready line is a paragraph of excuses; nothing machine-checks EVENTS coverage, style cite, AUD/ASSET/HAND existence. Frontmatter must be parseable or dashboard lies.
8. **STABLE rots silently.** No base-sha in beat file; live moved 3f47149→6e5eb84→cc698c6 in an hour. STABLE without `live_base:` + expiry is stale on arrival; L-pass re-sync is another paid pass to fix rot the format created.
9. **HADI "none found (queries,time)" is gameable** — weak queries manufacture none. And memory_search hits counted without chat verification (DIRECTION).
10. **Maturity raw→checked→ready has no promoter rule in v11 CORE** — who promotes, on what evidence, is in lessons, not core. Raw items accumulate (430 none) with no kill date.
11. **Duplicates across beats unmeasured.** Style/concept/collection facts rewritten per beat; dedup is a style sheet nobody must cite-check. Duplicate count in STATS is worker-reported.
12. **Version pile-up:** v4–v15 in one file, CORE "wins", later sections amend inline. Workers read different subsets = divergent formats (B036 SOURCES READ tables ×N passes). One operative spec, dated, or it is folklore.

## WHAT PLAN WILL STILL LACK under v11
Priority/order of gaps; dependencies between beats/collections; exact asset spec (path, size, registration) vs MISSING; acceptance test per proposed item (frame t, tolerance, who checks); continuity with neighbours (FIX-6 revert lesson: moved prop must match adjacent beats — v11 has HAND edges but no continuity invariant); owner/lock per item; cost estimate; fallback if source contradicts Hadi; audio onset/pulse target per event (AUD bolted on in v14); label collision/clutter budget per frame as numbers PLAN can execute.

## NOEMA'S OWN FORMAT (per beat .md, frontmatter first — script-parseable)
```yaml
---
beat: B036
plan_ready: no            # yes only if blockers: [] and reviewer signed
blockers: [clock-unmeasured, asset-missing:chip-x]
live_base: cc698c6        # STABLE/EVENTS invalid if live head differs in this fragment
clock: {cut_in: 237.6, cut_out: 244.6, conf_s: 0.2, src: CLOCK.md#B036}
style: b036-040.style.md@<sha>
consumer: PLAN-B036       # named job that will read this; none = do not write
updated: 2026-12-11T15:22-05:00
---
## CLAIMS   (only load-bearing; max 12; each: id | claim | src-type: primary|pointer | src | plan_decision_it_changes | verify: how reviewer checks in <1min)
## EVENTS   (onsets only, not 0.5s grid: t_cut±conf | t_live | delta | node | parity: ok|gap|missing)
## GAPS     (severity: blocks-plan|blocks-execute|nice; owner; closes_when: exact evidence)
## HADI     (verbatim quote+date, or none-found with queries; memory pointer = pointer, never sourced)
## PASSES   (job, start, end, claims added/changed ids, gaps closed ids)
```
## PASS RULES (mine)
- No consumer named → no pass. No gap severity → gap does not count.
- Effective = reviewer verifies ALL load-bearing claims + random 3 others; ≥1 claim changes a PLAN decision or closes a blocks-plan gap; wrong=0 on load-bearing; duplicates (normalised claim hash vs other beats) =0; json_writes=0. Sourced counts PRIMARY only (cut frame opened, live node, intake line, Hadi verbatim); pointers count 0.
- Pass-2: only new primary facts or corrections; diff shown; 0 = FAIL, row closed, no rerun.
- Kill/skip: known/n-a/superseded closes with reason, counts SKIPPED never DONE.
- Staleness: live_base mismatch in fragment → STABLE/EVENTS auto-stale, plan_ready forced no.
- Stats row per job in STATS format + frontmatter in every job/beat file so dashboard script reads state, agent, minutes, effective, blockers without prose parsing.
- Reviewer ≠ author, reviewer row own STATS line, reviewer counts, lower number stands.

## STATS row N-107 (exact STATS.csv header)
job,beat,pass,start,end,minutes,new_items,sourced_items,verified_ok,verified_wrong,duplicates,playbook_defects,effective,reviewer,json_writes,events_added,gaps_closed,plan_ready,authority_read
N-107,ALL,N-CTX-2,15:21,15:22,1,12,12,0,0,0,12,pending-review,ravi,0,0,0,no,y
