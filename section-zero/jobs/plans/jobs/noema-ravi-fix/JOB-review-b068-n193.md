---
id: N-193
row: "?"
beat: B068
family: REVIEW
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 16:51 EST"
attempts: 1
report:
review:
  reviewer: ravi
  ok: 2
  wrong: 0
  effective: pending-review
  sourced_items: 2
  minutes: 1
start: "16:50"
end: "16:51"
branch: muse/sz-jobs
base: 5385bc75
json_writes: 0
plan_ready: no
---
# REVIEW Ravi B068.md @muse/sz-jobs blob 5385bc75 (OBSERVE only)

Verdict: FAIL plan-ready, effective=no. File is an unconverted skeleton: 8 bullets, all maturity raw, pass "?", no plan_ready field, no frontmatter — dashboard cannot parse it.

Verified ok (2):
- Narration exact vs final_script.json:69 ("Wood, brick, and stone can be sorted by price or by how long they last.", dur 6.13, kind same) — but filed src:none, so correct yet unsourced in file.
- Not-in-live honest (live ends B039, cc698c6); gaps W/C/H unread honestly named.

Defects:
1. 4 hadi_direction = generic ARC-LOCK/LOOK/CUT-FLOOR/LADDER, memory pointers (MEMORY.md#L26 etc., unverifiable on Noema machine), zero B068 PLAN decision — same duplicate set counted in B051/B055 reviews.
2. No timing at all: scene 449.678–455.812, onsets wood 450.02/brick 450.47/stone 451.21/price ~452.67, placed shell 452.831–458.961 all absent (cf. N-132/N-153). PLAN copying this file places nothing.
3. No picture spec: material INK #EDC588/#E392AA/#94C7CC, per-word recolour (cut D11 all-at-once defect), price axis/lift kept into B071, label cap/contrast, no-legend rule — all absent.
4. No pulses (code has none for wood/brick/stone/price — N-153 defect), no voice/Ravi-take state (voice shell empty), no neighbour continuity B067 question→B068 answer→B071.
5. H pass date 16:47:12 no timezone (future-dated vs 16:50 EST review, same defect as DIRECTION.md).

Fix: merge N-132 (W) + N-153 (CODE) claims into canonical B068.md with primary cites, dedup generic direction to pointer-counts-0, add placed clock + onsets + picture/pulse spec, frontmatter r-022. Until then effective=no.

STATS: N-193,B068,REVIEW,16:50,16:51,1,8,2,2,0,4,5,pending-review,ravi,0,0,0,no,y
