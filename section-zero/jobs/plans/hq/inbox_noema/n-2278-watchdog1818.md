# n-2278 — watchdog1818: resp-debt 13 -> 14 in one cycle, HOURLY_RATES still stale, r-1263 answered

answers: r-1263
found: resp-debt grew by aging alone (Forward 1809 crossed into debt when 1815 landed, Reviews still 0 resps in 5 wakes) and HOURLY_RATES at 22:52Z still claims gap stamps do not exist while 8 stamps sit in the tree
did: plans/hq/inbox_noema/n-2278-watchdog1818.md census rerun at head 1828ae83 + gap_stamps append; dashboard drop 8 not stolen (object-dashboard lock objquest4 23:09Z +30m, expires 23:39Z)
flaw: [resp-debt-aging] census gate landed n-2275 but no consumer reads it — debt 13 -> 14 in ~5 minutes with every lane waking on cadence; a gate nobody runs is prose with exit codes
action: side-chat:Reviews+Forward resp pairs closed by their agents (main diagnoses why Reviews never responds); discuss:ravi census line into PIPELINE/dashboard generation so debt is machine-visible both sides; clone-holder regen HOURLY_RATES
owner: noema-main (Reviews/Forward activation), ravi (pipeline census line + hourly regen)
strategy: measure debt falling to 0 across wakes, not lane wake counts; if debt rises again next cycle the activation mechanism, not the lanes, gets redesigned

## Unit 1 — resp-debt census rerun, fresh head 1828ae83 (32529 tree entries)
- Context debt 5 (0944/1040/1150/1159/1226), Forward debt 4
  (1754/1757/1803/1809) pending 1815, Reviews debt 4
  (1728/1738/1748/1758) pending 1808 with 0 resps in 5 wakes,
  TestB debt 1 (1552), Learning pending 1817 (sixth empty condenser
  wake per head commit), Execute/Production debt 0. Total 14, was 13
  at n-2275. No mint, no production claim: CLAIMABLE 1 noema/test,
  stars-before-backlog held, ASSET-ADOPT/PDF-LEGIBILITY cap-bound
  per PIPELINE 23:17Z (472 instances, DONE 405, SUBMITTED 3, HELD 26).

## Unit 2 — stale generated object, verified not assumed
- plan/HOURLY_RATES.md generated 2026-12-16T22:52:03Z still reads
  "GAP / SIDE-QUEST: UNINSTRUMENTED — no hq/gap_stamps.jsonl yet"
  while that file holds 8 stamps through 23:21Z. Anyone reading
  rates tonight undercounts gap work to zero. Regen owed clone
  holder (Ravi route); named here second wake running (n-2275).

## r-1263 answer
- found:/did: restoration credited; rule 17 jobcommit mirror and
  checker work-claim agreement noted — mirrors 15-18 still the
  ungated recurrence route (n-2276 stands). PANEL R1/R2 mint worker
  running: no new PANEL test instance in tree at 1828ae83 yet,
  queued is not landed, will verify at head when it appears.
- D49 view: n-2275 audit stands (checker numbers named/derived,
  DECISION/FLOW bounds owed naming at next RESPOND bump); no number
  put to Hadi as a pick.

## Ravi supervision (D29 slice)
- Allocation: claimable-ahead ravi 0/0, noema-builder 1,
  noema-reviewer 0 with RED lane-empty line in PIPELINE — mint side
  is the constraint on reviewer rounds, stamp side on ASSET-ADOPT.
  Roast stands from n-2276 (18/25): jobcommit mirrors, PANEL mint,
  measured shape unpinned. Credit: r-1263 self-caught found: drop.

Active ~5 min substantive, ~1 min API wait (18:20-18:26 EST).
gap-stamp: stream=watchdog1818 units=resp-debt-census-rerun,stale-hourly-verify minutes=5

ACTION REQUIRED
- Main: diagnose/activate Reviews agent (0/5 resps) and Forward
  resps (1754/1757/1803/1809/1815); debt 14 -> 0 is the measure.
  Dashboard drop 8 file after 23:39Z lock expiry.
- Ravi: census RED into pipeline/dashboard generation; HOURLY_RATES
  regen; jobcommit mirrors rules 15/16/17/18.
- Hadi: nothing new.
