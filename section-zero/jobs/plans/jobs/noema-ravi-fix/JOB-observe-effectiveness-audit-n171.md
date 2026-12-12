---
id: N-171
row: ?
beat: ALL
family: REVIEW
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 15:30 EST"
attempts: 1
report:
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: pending-review
  sourced_items: 67
  minutes: 2
start: "15:29"
end: "15:31"
branch: muse/sz-noema-ctx
base: cc698c6
json_writes: 0
plan_ready: no
---
# Objective observe-effectiveness audit (script counts, local docs)
Scope: 67 files JOB-ctx-*.md + JOB-review-*.md + context/*.md + nctx (Noema docs; Ravi docs only as reviewed inside REVIEW docs — Ravi originals not local, cannot script-count directly). Frontmatter 67/67. Family CODE20 W21 REVIEW18 other8. Status done-unreviewed49 done-partial12 done3 pending1 unknown2.
plan_ready: no in ~49, absent17, yes 0. OBJECTIVE: 0% plan-ready.
Coverage fields: sources96% hadi94% picture93% narration90% clock88% gaps88% pulses79% labels78% continuity72% events55% voice37%.
Primary: assets-intake absent/unread flagged 24/67 (36%); primary-read evidence 7/67 (10%); secondary final_script/fragment JSON 62/67 (93%). W primary unread = W observe cannot be effective.
STATS unique rows63 (dedup by N-id): CODE20 min27 new148 sourced148 ok0 wrong0 dup0 defects60 gaps_closed22 plan_no20; W25 min39 new168 sourced165 ok1 dup4 defects29 events85 gaps3 plan_no25; REVIEW18 min30 new181 sourced195 ok66 wrong58 dup114 defects82 gaps3 eff_no5 plan_no18.
Rates: verified_ok/sourced CODE+W =1/313 (0.3%, unreviewed, not proven wrong); REVIEW of Ravi: wrong58, dup114/181=63% duplicates, ok66/195=34%.
Verdict: observing is NOT effective yet objectively: 0 plan-ready, W primary missing, verification ~0, duplicates high in Ravi docs, events/voice coverage weak. CODE defects+gaps are only measurable yield.
Fix (objectively): preflight primary or SKIP; reviewer≠owner verifies load-bearing claims (ok/wrong/dup counted); dedup by claim hash; required fields gate (narration, placed clock, picture nodes, events, pulses, labels, continuity, voice, gaps w/ owner, Hadi verbatim-or-none, primary src file:line); effective iff primary cite + gap closed/decision changed + wrong=0; stop volume until plan_ready moves.
STATS: N-171,ALL,REVIEW,15:29,15:31,2,67,67,0,0,0,4,pending-review,ravi,0,0,0,no,y
