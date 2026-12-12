---
id: N-155
row: REVIEW-B037
beat: B037
family: REVIEW
stage: review
status: done-unreviewed
owner: noema
updated: 2026-12-11 15:31 EST
attempts: 1
report: JOB-review-b037-n155.md
review: {reviewer: ravi, ok: 3, wrong: 4, effective: no, sourced_items: 7, minutes: 3}
start: 15:28
end: 15:31
branch: muse/sz-jobs
base: e1f2930
plan_ready: no
---
# REVIEW Ravi B037.md strict — FAIL plan-ready, effective=no
Read: plans/context/B037.md @sz-jobs blob e1f2930 (44,849 chars, 202 lines); final_script.json B037 locally.
## Verified OK (3)
1. Narration exact vs final_script: "Let this grid mark a reference speed. The speedboat points above it. The slower houseboat points below." dur6.87 same.
2. plan_ready:no honest — CONCEPTS ids, Reference-speed conflict, H2, plaque decision open.
3. Live parity gaps named with prims: grid prims28-48 flat, chip67 [6,2,0], no arrows, boats on tray.
## Wrong / contradictory (4 load-bearing)
1. CLOCK conflict inside file: CLOCK film258.122-264.205 offset14.33 vs PROPOSED range film259.5-~266 offset+10.43 (stale raw duplicate, PLAN could pick wrong).
2. Teal arrow identity: STORY teal=SPEED arrow down to houseboat vs CODE houseboat green(29,87,76) vector + spatial teal(36,97,96) alpha fades OUT as lift grows vs EVENTS teal grows 248.04-249.54. Unresolved, maturity checked anyway.
3. Grid-lift vs hadi_direction.table_slide_rise: cut ~245s is table/tray/grid slide down, houseboat stays, only speedboat lifts — contradicts VISUAL/ASSETS "grid lifts, houseboat floats/drops" PLAN z-track. Which is Hadi direction? Unresolved in file.
4. SPEED label timing already corrected by prior review (visible faint 245.54) yet VISUAL repeats appears 245.54-246.04 delta-0.23 checked — stale claim survives correction.
## Fake-job metrics
42 maturity:raw, 19 checked, 10 src:none, 81 src: mentions. Same events repeated STORY+VISUAL+EVENTS+PICTURE+ASSETS+PROPOSED (grid lift x10, Reference speed x29). Volume != progress; no dedupe, no consumer decision list.
## Fix to effective
Delete/merge PROPOSED raw section, resolve teal identity + table-slide vs grid-lift with frame evidence, single clock, then PLAN checklist: grid z-track or prop slide, chip retime, arrows spec, label ink decision. Until then effective=no.
STATS: N-155,B037,REVIEW,15:28,15:31,3,7,7,3,4,6,4,no,ravi,0,0,0,no,y
