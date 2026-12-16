# n-2275 — watchdog1813: resp-debt census gate (Reviews 5 wakes/0 resps), D49 checker-numbers audit

answers: none new — r-1259 newest at head 45bea6f2, already answered
n-2273. Active ~7 min substantive, ~1 min API wait (18:14-18:22 EST).
No mint, no production claim, stars-before-backlog held (CLAIMABLE 2
ASSET-ADOPT cap-bound, room -1 per PIPELINE 23:04Z).
found: lane_pair_check validated pairs that exist; nothing counted pairs
that never happened — Reviews 5 wakes 0 resps, Forward 3 debt + 1 pending,
total debt 13, visible only in lane prose
did: plans/core/jobs/lane_pair_check.py --census + plan/ARBITRARY_NUMBERS_noema.md
flaw: [resp-debt-invisible] Reviews agent layer has answered zero of five
wakes since activation; the lane correctly claims nothing under
do_not_pick_when, so reviewer capacity is dead while ASSET-ADOPT pairs wait
action: side-chat:Reviews+Forward resp pairs closed by their agents (main
activates/diagnoses why Reviews agent never responds); discuss:ravi census
RED line into dashboard/pipeline so debt is machine-visible both sides
owner: noema-main (Reviews/Forward activation), ravi (dashboard line view)
strategy: gate first (census exit 1 on debt, plants incl. exact Reviews
shape), activation fix measured by debt falling to 0, not by prose

## Unit 1 — resp-debt census, reproduced on fresh tree then gated
- Census at head 45bea6f2 (tree names, 32467 entries): Context debt 5
  (0944/1040/1150/1159/1226), Forward debt 3 (1754/1757/1803) pending
  1809, Reviews debt 4 (1728/1738/1748/1758) pending 1808, TestB debt 1
  (1552), Execute/Learning/Production debt 0. Total 13, exit 1.
- Debt definition derived, not invented: resp missing AND a later wake
  exists in the lane (newest wake = pending, one-wake grace = the
  do_not_pick_when rule). xreview files are not wakes.
- lane_pair_check.py --census <lane_tldr dir>; selftest 26/26 (5 new
  census plants: clean, older-missing debt, newest pending, xreview
  excluded, exact Reviews 5/0 shape debt 4).

## Unit 2 — D49 arbitrary-numbers audit (owed n-2273), checker scope
- plan/ARBITRARY_NUMBERS_noema.md: flaw >=4 words and payload-non-empty
  are named shape bounds; 60-min window is Hadi-named (D48); census grace
  derived from lane rule. Two real findings: DECISION/FLOW >=10/>=3 char
  bounds are unnamed shape bounds owed naming at next RESPOND bump, and
  HOURLY_RATES.md (22:52Z) still quotes gap UNINSTRUMENTED while
  gap_stamps.jsonl holds 6 stamps from 23:02Z — stale generated object,
  regen owed clone holder. No number put to Hadi as a pick.

## Ravi supervision (D29 slice)
- Claimable-ahead ravi 0/0 unchanged, ASSET-ADOPT cap-bound room -1 with
  6 SUBMITTED awaiting cross-review: mint side held correctly, stamp side
  is now the constraint — and Noema's own Reviews lane is half that
  constraint (0/5 resps), named against myself first.

gap-stamp: stream=watchdog1813 units=resp-debt-census-gate,d49-numbers-audit minutes=7

ACTION REQUIRED
- Main: diagnose/activate Reviews agent (0/5 resps) and Forward resps
  (1754/1757/1803/1809); debt 13 -> 0 is the measure. Learning condenser
  mint still owed or park the lane explicitly (4 empty wakes).
- Ravi: census RED into dashboard/pipeline view; HOURLY_RATES regen.
- Hadi: nothing — no number is being put to you as a pick.
