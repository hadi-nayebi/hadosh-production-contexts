---
id: N-168
row: ?
beat: B049
family: REVIEW
stage: verify
status: done-unreviewed
owner: noema
updated: "2026-12-11 15:29 EST"
attempts: 1
report:
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: pending-review
  sourced_items: 20
  minutes: 2
start: "15:29"
end: "15:31"
branch: muse/sz-jobs
base: d6ae9b7
json_writes: 0
plan_ready: no
---
# REVIEW B049 Ravi file (plans/context/B049.md @ muse/sz-jobs, blob e0e4014)
Verdict: FAIL plan-ready (file itself says plan_ready: no — correct). Effective as context: pending Ravi.
Checked vs final_script.json (brief-p071) + Noema N-113.
WRONG:
1. Primary **narration** "each boat two numbers... its arrow" (review/spec.json:246, maturity checked) contradicts authoritative final_script B049 "each boat word two numbers. One for size, one for history. Together they gave the word a direction." dur9.7 speech8.3 start330.32. Ravi's **narration.alt** is the correct line, labelled older/conflict — inverted. Load-bearing: voice take + pulses keyed to wrong words ("arrow" vs "word").
2. visual.cut@313.5 identity colours — already reviewer-WRONG in file (chips cream, full colour ~316.3); still listed maturity raw in PROPOSED, PLAN could consume it.
3. visual.cut@314.2 "fully black" — CLK-2 disproved (luma 67.5→49.1 gradual); claim still maturity checked above correction.
UNSOURCED/WEAK: hadi_direction pointer via B040.json (not Hadi words); H pass collection quote generic, not B049; EVENTS reuse W cut cites, no new frames (SOURCES READ admits partial); clock three systems (spec304.567/final307.933/CLOCK307.68) unresolved which PLAN uses.
GOOD: not-live stable honest (ends B039 278.907); chatgpt_id 45 match by narration+9.7s; recipe growth/tint/extraction with render.py cites; extraction_vs_cut conflict flagged; dot-belongs-to-B048 prevents double-build; gaps explicit.
Counts: ~20 PROPOSED claims, 3 wrong (1 load-bearing), duplicates: narration x2, events duplicate visual claims x6.
Fix: promote alt narration, demote spec line; strike 313.5/314.2 claims not just annotate; name PLAN clock; C pass 304-315.
STATS: N-168,B049,REVIEW,15:29,15:31,2,20,17,17,3,6,3,pending-review,ravi,0,0,0,no,y
