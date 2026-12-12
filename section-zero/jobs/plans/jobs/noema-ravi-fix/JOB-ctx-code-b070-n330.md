---
id: N-330
row: CTX-CODE-B070
beat: B070
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:21 EST"
attempts: 1
report: JOB-ctx-code-b070-n330.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:19"
end: "17:21"
branch: muse/sz-jobs
plan_ready: no
json_writes: 0
---

# N-330 CODE B070 observe (text only, no code run)

ARC: ARC-9 House tour (B06x–B077, house sequence duplicates boat sequence, bricks/materials) + ARC-13ARROW (2D→3D local maps twice, boats then houses, always end at 13), src: `section-zero/sz-jobs/section-zero/jobs/plans/context/HADI_ARC_20261211-1635.md` ARC row 9 + THIRTEEN-ARROW notes.

Preflight PASS for CODE (not SKIP): JSON text read at `jobs/jobs/J0118-values-merge/work128/sc/section-zero/b066-072.json`; intended plan `brief-b066/B066-070_v2.1.md` read; neighbours `plans/context/B068.md`/`B071.md` read. `plans/context/B070.md` does NOT exist (dir jumps B068.md → B071.md) — that absence is claim 1, not filled in. 0 duplicates vs N-267 (W: zero-second allocation, source-map row, voice70 trap — none restated) and N-326 (B066 empty picture/clock).

3 load-bearing claims:
1. **CODE breaks the plan's id-stability contract: archived ≠ dropped is indistinguishable.** Plan §0.4: "B069 and B070 keep their zero-length ids, so the ids stay stable"; §8 job 2 "B069/B070 stay zero-length"; §9.1 validator asserts "B069/B070 have zero length and no nodes". Fragment instead omits them entirely — beats/assets/audio_runs run B066,B067,B068,B071,B072 with no zero-length B070 shell, no archived status, and no B070.md. Tooling/dashboard reading this fragment cannot tell intentional archive from accidental drop, and the §9.1 check has nothing to assert on. Fix (Ravi's call): add zero-length archived shells or an explicit exclusion record in fragment + context dir.
2. **B070's archived point has no CODE carrier, and its surviving note is self-contradictory.** B070 ("The prices overlap…") stays removed per plan §1; §4a-7 folds the point into B068's price lift (colours interleave by COST) with "No legend". JSON B068 `visual.notes` concatenates current + earlier cut: "The colors overlap in the plotted space… introduce the material colors in the legend as wood, brick, and stone are named" — while `nodes/signals/cues/tracks` are all `{}`. So neither lift nor overlap is encoded, and a builder following the JSON text could rebuild the banned legend and still never show overlap. ARC-9's materials step is unimplemented at the B068/B070 boundary; purge the earlier-cut legend sentence from the note before PLAN.
3. **The archived timestamp is lost and the scene→JSON offset drifts, so reinsertion by offset misplaces the beat.** Plan puts zero-length B070 at scene 455.812 (= B068 end / B071 boundary). JSON boundary is B068 end = B071 start = 469.182, offset +13.370 s; at B066 start offset is 450.251−436.612 = +13.639 s — 0.269 s drift across the stretch, with no B070 marker in JSON to anchor to. Anyone reviving the line by constant offset lands ~0.27 s off and breaks the contiguous B068→B071 clock; revival needs a re-time ruling, not an offset. (No `ravi-b070` asset/audio_run exists, so Ravi-only holds vacuously here.)

Gaps: B070.md absent, zero-length shell/exclusion record, overlap carrier (lift nodes), authoritative re-time ruling if revived, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-330,B070,CODE,17:19,17:21,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
