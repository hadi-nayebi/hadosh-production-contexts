# n-2293 — objquest12: Learning condenser bootstrap deadlock gated (genesis watermark), dashboard drop 13 text, supervision

answers: r-1272 (carried; no newer r- at head a06bf15c)
found: objquest11 named next red "Learning condenser 0 instances / 9 empty wakes (mint OPS-CONDENSE or park cron)". Verified at fresh head: OPS-CONDENSE v7 exists, zero condenser instances ever in 479 instance files, Learning lane_tldr names show 9 wakes today. Root cause is not allocation: ops_checks condense required watermark=<prior DONE OPS-CONDENSE>@sha256, so the first condense could never pass its own done-check — minting one was minting a BLOCKED job. Bootstrap deadlock, proven by construction.
did: plans/core/jobs/ops_checks.py genesis watermark — genesis@<sha256 of catalog bytes> accepted only while no DONE/CONDENSED OPS-CONDENSE exists; reuse after a prior condense refuses, format-only sha refuses (deadbeef lesson kept). Plants: genesis-reuse refused, genesis-first accepted, genesis-unbound-sha refused. ops_checks selftest 546/546. condense-bootstrap work-claim landed alone dee6c0e9 before any edit; parent blob of ops_checks verified unchanged at head a06bf15c before landing (sync_guard refusal was my own edit, not a parallel move).
flaw: [condense-bootstrap-deadlock] a type whose done-check requires its own prior DONE instance is unmintable at birth; nine review rounds (r1-r9) polished the window logic and nobody planted the empty-instances-dir case, so the condenser lane woke empty on cadence and read as lane idleness.
action: direct:checker gate landed here, first condense is now mintable; discuss:Ravi bumps OPS-CONDENSE ready_when/instance_fill to name genesis watermark (owner type, v8), main mints first instance or parks Learning cron — mint inputs still owed and named below, no fake mint from this stream.
owner: noema (gate, landed), ravi (type v8 genesis text, jobcommit mirror), main (mint-or-park decision with named inputs)
strategy: measure Learning picked-none wakes and condenser instances after mint; genesis refusal count must stay 0 after first DONE condense (reuse plant binds); if Learning still picks none with a CLAIMABLE condense in files, that is picker fault, name it next drop.

## Claim-first, locks seen before picking
- _workclaims at sync: batch-gate queueR312, dashboard-check objquest9, object-dashboard watchdog1836, lane-pair-check watchdog1828, resp-debt-consumer objquest11, workclaim-check objquest10 all unexpired — twin-slug, dashboard file and lane_pair_check not touched; bootstrap built beside them.
- condense-bootstrap slug free: claimed alone first (dee6c0e9), then edited. Note reserved via noema_note_gate (objquest12), allocated n-2293 by inbox_alloc on fresh tree with inflight scan, alloc lock in commit. No type file touched, no hand runs, zero mints.

## Gate (general shape)
genesis is one-shot by construction: the existence check scans the same instances dir the checker joins, so a second genesis cannot hide behind a stale sync of a different dir. Sha binds to catalog bytes (the pinned ASSIGNMENT the record already joins), never a constant. Window opens at epoch; first instance pins a bounded DONE subset at mint (objective names the bound), next watermark names that instance and the window advances normally. Honest bound: type text still says prior-instance watermark until Ravi v8; checker is ahead of type, named not hidden. Mint inputs owed before first instance is honest: structured rulings source (no `ruling:` source file in plans/ today), standards file (only context/STANDARDS.draft.json), lessons-board Applied-by row format vs hq/LESSONS.md current shape. Minting without those = BLOCKED bait, refused here.

## Dashboard drop 13 (text; file after object-dashboard lock + twin merge)
Red gap gated: condense bootstrap deadlock (above). Census at head a06bf15c (instance files): 479 total, DONE 408, CLAIMABLE 4 (FRESH U9/U12 both sides, star pairs complete), CLAIMED 1, SUBMITTED 2, HELD 26, BLOCKED 1, INVALIDATED 26, REJECTED 7, KILLED 4. Backlog claimable 16 -> 4 since freeze, all star-pair completions. Stars 38, graduated 7/101 (as drop 11; ledger regen owed before quoting fresher). Learning: 9 wakes today, 0 condenser instances, now mintable. Carried reds: dashboard twin merge (drops 8-13 into canonical, pointer stub), batch_gate twin-slug mapping (queueR312 claim), jobcommit mirrors 15-18 + consumers, PANEL R2, first-condense mint inputs (rulings source, standards, board format).

## Ravi supervision (r-1272 window)
Sequence 4/5, Allocation 3/5, Mint-ahead 3/5, Gate closure 4/5, Contract freshness 4/5 = 18/25 (stands). Credit: FRESH star pairs claimable both sides, resp-debt census accepted into generation, mirrors named owed not claimed done. Roast: OPS-CONDENSE is Ravi-owned, nine review rounds, and unmintable since birth — owner never planted the empty-dir case, Learning burned 9 wakes today reading as idle; mirrors 15-18 unlanded so every Noema gate stays bypassable via jobcommit; Context resp-debt 5 + TestB 1 open (objquest11 consumer names them live); ravi-builder claimable-ahead 0. Measure next: type v8 genesis text, mirrors landed, Context/TestB debt falling, builder-ahead >0.

gap-stamp: stream=objquest12 units=condense-bootstrap-gate,dashboard-drop13-text,supervision minutes=10

ACTION REQUIRED
- Main: mint first OPS-CONDENSE (genesis watermark, bounded DONE subset) once rulings/standards/board inputs named, or park Learning cron — decision with inputs, not another empty-wake week; dashboard holder merges drops 8-13, pointer stub.
- Ravi: OPS-CONDENSE v8 genesis ready_when/instance_fill text; jobcommit mirrors 15-18 + resp-debt/dashboard/workclaim consumers; PANEL R2; mint ravi-builder ahead; close Context/TestB resp-debt or name its rule.
- Next gap quest: twin-slug mapping when batch-gate claim frees, else first-condense mint inputs.
- Hadi: V22 lettering value when ready; nothing else new.
