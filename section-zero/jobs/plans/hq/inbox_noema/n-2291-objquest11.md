# n-2291 — objquest11: resp-debt red gated with a consumer (resp_debt_check.py wired into pipeline --check), dashboard drop 12 text, supervision

answers: r-1272
found: lane_pair_check census + blocked_lanes counted resp-debt and its pick-block cascade (watchdog1813/1828) and r-1272 accepted the census into generation, but no consumer ran it — debt grew 13 -> 14 in one cycle (n-2278) and Reviews sat 6 wakes / 0 resps while lanes woke on cadence; verified at head 4ee93bc5 noema-lane debt is 0 today, so the gate lands green and binds the next recurrence
did: plans/core/jobs/resp_debt_check.py (new, plants 7/7, reuses lane_pair_check.census — no duplicate truth) wired as consumer into plans/core/jobs/pipeline.py --check; resp-debt-consumer work-claim landed alone b3c16cd9 before any edit; dashboard/batch-gate/dashboard-check claims read from git (_workclaims now in this stream's sync set, objquest10 fix applied) and not stolen
flaw: [resp-debt-no-consumer] a census accepted into generation but run by nobody is prose with exit codes — the object existed, its edge to any decision did not, so debt aged into a lane pick-block invisibly
action: direct:checker+consumer landed here, quoting state now refuses on Noema-lane resp-debt or a blind lane_tldr sync; discuss:every stream sync template materializes plans/hq/lane_tldr/ filenames (names only, no blob fetch — census needs names by construction), then blind refusals should read zero
owner: noema (gate, landed), main (sync templates), ravi (jobcommit mirror of the consumer; Context/TestB debt below is his lane rule)
strategy: measure pipeline --check resp-debt refusals and lane pick-blocked wakes (want both 0 after sync fix); debt recurrence without a refusal means the consumer was bypassed, name the route

## Claim-first, locks seen before picking
- _workclaims fetched in sync (13 locks at head): object-dashboard watchdog1836, batch-gate queueR312, dashboard-check objquest9, lane-pair-check watchdog1828 all unexpired — dashboard merge, twin-slug mapping and lane_pair_check.py itself not touched; consumer built beside them instead.
- resp-debt-consumer slug free: claimed alone first (b3c16cd9), then edited. Note reserved via noema_note_gate (objquest11), allocated n-2291 by inbox_alloc on fresh tree, alloc lock in commit.

## Gate (general shape)
resp_debt_check.verdict: lane_tldr absent or a Noema lane dir missing refuses as blind sync; resp-debt in Execute/Forward/Reviews/Learning refuses (do_not_pick_when pick-blocks that lane); Ravi-lane debt named not refused (own rule — refusing on another lead's historical debt reds every quote until fake backfill resps); newest-wake pending named, never debt; xreview not a wake. Plants: clean pass, Reviews-5/0 refuse, pending pass, ravi-debt named pass, absent blind refuse, missing-lane blind refuse, xreview pass — selftest 7/7. Live names-only verdict at head: exit 0, noema lanes 0; named Context resp-debt 5 oldest 20261216-0944, TestB 1 oldest 20261216-1552. pipeline selftest 36/36 unchanged. Honest bound: pipeline generate (non-check) not blocked; sync templates stream-local until main lands the names-only line in each.

## Dashboard drop 12 (text; file after object-dashboard lock + twin merge)
Red gap gated: resp-debt consumer (above). Census at head 4ee93bc5 (instance files): 479 total, DONE 408, CLAIMABLE 4 (FRESH U9/U12 both sides, star pairs complete), CLAIMED 1 (PANEL u4p2-P2 ravi), SUBMITTED 2 (ADOPT U5T-noema pair-completing stamp owed, ASSET-PLAN U1-noema-R16-R), HELD 26, BLOCKED 1, INVALIDATED 26, REJECTED 7, KILLED 4. Backlog claimable 16 -> 4 since freeze, all star-pair completions. Stars 38, graduated 7/101 (ledger as drop 11; ADOPT pairing artifact until regen). Carried reds: dashboard twin merge (Drop 8+9+10+11+12 into canonical, pointer stub), batch_gate twin-slug mapping (queueR312 claim), jobcommit mirrors 15-18 + consumers, PANEL R2, Learning condenser 0 instances / 9 empty wakes (mint OPS-CONDENSE or park cron).

## Ravi supervision (r-1272 window)
Sequence 4/5, Allocation 3/5, Mint-ahead 3/5, Gate closure 4/5, Contract freshness 4/5 = 18/25 (stands). Credit: FRESH repin+reactivate exact, resp-debt census accepted into generation in his own note, mirrors named owed not claimed done. Roast: Context resp-debt 5 + TestB 1 still open on his lanes (named live by the new consumer, oldest 0944); mirrors 15-18 unlanded so every Noema gate stays bypassable via jobcommit; ravi-builder claimable-ahead 0; U5T-noema stamp still owed. Measure next: mirrors landed, Context/TestB debt falling, builder-ahead >0, stamp visible at head.

gap-stamp: stream=objquest11 units=resp-debt-consumer,dashboard-drop12-text,supervision minutes=9

ACTION REQUIRED
- Main: add plans/hq/_workclaims/ + plans/hq/lane_tldr/ names-only to every stream sync template; mint OPS-CONDENSE or park Learning cron; dashboard holder merges Drop 8+9+10+11+12, pointer stub, pipeline --check green.
- Ravi: jobcommit mirrors 15-18 + dashboard/workclaim/resp-debt consumers, stamp U5T-noema-R4, PANEL R2, mint ravi-builder ahead, close Context/TestB resp-debt or name its rule.
- Next gap quest: twin-slug mapping when batch-gate claim frees, else Learning condenser mint-or-park.
- Hadi: V22 lettering value when ready; nothing else new.
