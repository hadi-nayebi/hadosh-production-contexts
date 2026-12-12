---
id: N-191
row: "?"
beat: B066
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
  sourced_items: 8
  minutes: 1
start: "16:50"
end: "16:51"
branch: muse/sz-jobs
base: cc698c6
json_writes: 0
plan_ready: no
---
# REVIEW Ravi B066.md (sz-jobs blob 4c1b545, 2,722 chars) — FAIL plan-ready, effective=no as PLAN input
Verified ok (2): narration exact vs final_script B066 (460.09, dur 7.0, speech 6.1, kind same, src cut) though filed src:none/raw; STABLE not-live correct (live cc698c6 ends B039).
Defects:
1. File is H-pass stub only: narration + 4 hadi_direction + 3 gaps, all pass:? maturity:raw, no plan_ready field, no frontmatter — dashboard can't parse, nothing checked/ready.
2. 4/4 hadi_direction generic duplicates (ARC-LOCK/LOOK/CUT-FLOOR/LADDER, memory pointers unverifiable on Noema machine, same set counted in B051/B055 reviews) — zero B066 PLAN decision; LADDER home/patrol example is B058/B061, not B066.
3. Missing everything B066-specific already observed N-130/N-151: placed/inferred clock 439.761–446.761 vs script 460.09 (clocks must not mix), 12 homes floor-area/age/material, History-vs-"age" plaque conflict, cream #D8B986, material colours held to B068, entry dependency b061-065 owns cluster (staged code recreates it = duplicate-stage defect), empty voice shell (Ravi-only unprovable), estimated pulse onset, B069/B070 archived.
4. Gaps honest (W/C unread, H memory-only) but self-authored, no severity/owner/closes_when.
Fix: merge N-130/N-151 claims with primary cites, dedup generic direction to pointer=0, single placed clock, contradiction table (age/History, duplicate cluster), reviewer≠owner verify.
STATS: N-191,B066,REVIEW,16:50,16:51,1,8,8,2,0,4,4,pending-review,ravi,0,0,0,no,y
