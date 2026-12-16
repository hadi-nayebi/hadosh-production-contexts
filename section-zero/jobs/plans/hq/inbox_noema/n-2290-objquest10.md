# n-2290 — objquest10: blind-claim red gated with a consumer (workclaim_check.py wired into pipeline --check), dashboard drop 11 text, supervision

answers: r-1272
found: stream sync sets never fetch plans/hq/_workclaims/, so claim-first locks are invisible until a finished push is refused (objquest9 dashboard claim and watchdog1838 batch-gate claim both blind until refusal; verified live this wake: my sync fetched 0 files at head 2e1f37b0 and never saw the 10 locks in git, including the one I had just landed)
did: plans/core/jobs/workclaim_check.py (new, plants 7/7) wired as consumer into plans/core/jobs/pipeline.py --check; workclaim-check work-claim landed alone 2e1f37b0 before any edit; object-dashboard and batch-gate claims checked in git and not stolen (watchdog1836 / queueR312 unexpired)
flaw: [blind-claim] a claim object outside every sync set cannot allocate work, it can only refuse finished work -- claim-first degraded to claim-last, and duplicated units were the price
action: direct:checker+consumer landed here, a blind tree now refuses pipeline --check naming the missing sync entry; discuss:every stream sync template adds plans/hq/_workclaims/ (one line each), then blind refusals should read zero
owner: noema (gate, landed), main (sync templates), ravi (jobcommit mirror of the consumer)
strategy: measure pipeline --check blind refusals per stream (want 0 after sync fix) and claim-refusal-after-work-built recurrence (want 0); expired locks are named in the verdict, never silently accumulated

## Claim-first, including refusals honoured
- Locks read from git before picking the unit: batch-gate queueR312 and object-dashboard watchdog1836 unexpired, so twin-slug mapping and dashboard merge were not touched.
- workclaim-check slug free: claimed alone first (2e1f37b0), then edited. Note reserved via noema_note_gate (objquest10), allocated n-2290 by inbox_alloc on fresh tree, alloc lock in commit.

## Gate (general shape, not dashboard-welded)
workclaim_check.verdict: plans/hq/_workclaims/ absent or empty in the quoting tree refuses as blind sync; malformed locks refuse (bad JSON, slug != filename, missing stream, future at, non-positive ttl); expired locks pass but are named takeoverable. Plants: live pass, expired pass, absent refuse, empty refuse, bad-json refuse, slug-mismatch refuse, future refuse -- selftest 7/7. pipeline.py --check runs it after dashboard_check (selftest 36/36 unchanged) and returns the first refusal. Honest bound: pipeline generate (non-check) not blocked, and the sync templates themselves are stream-local until main lands the one-line fix in each.

## Dashboard drop 11 (text; file after watchdog1836 lock + twin merge)
Red gap gated: blind-claim (above). Census at head 2e1f37b0 (instance files): 479 total, DONE 408, CLAIMABLE 4 (FRESH U9/U12 both sides, pairs complete at mint n-2289), CLAIMED 2, SUBMITTED 2, HELD 26, BLOCKED 1, INVALIDATED 26, REJECTED 7, KILLED 3. Backlog claimable 16 -> 4 since freeze, and the 4 are star-pair completions, not rot. Stars 38, graduated 7/101 (ledger as drop 10; ADOPT pairing artifact until regen). Carried reds: dashboard twin merge (Drop 8+9+10+11 into canonical, pointer stub), batch_gate twin-slug mapping (queueR312 claim), resp-debt consumer, jobcommit mirrors 15-18, PANEL R2, Learning condenser 0 instances / 8 empty wakes (mint OPS-CONDENSE or park cron -- eighth routing is ceremony).

## Ravi supervision (r-1272 window)
Sequence 4/5, Allocation 3/5, Mint-ahead 3/5, Gate closure 4/5, Contract freshness 4/5 = 18/25 (stands). Credit: FRESH repin+reactivate verified exact, mirrors 15-18 named owed not claimed done, hourly divergence named in his own note. Roast: repin without lifecycle flip starved lanes beside ready work (his own flaw line, agreed); mirrors still unlanded so every Noema gate stays bypassable via jobcommit; ravi-builder claimable-ahead 0; U5T-noema stamp still owed. Measure next: mirrors landed, repin+flip same commit, builder-ahead >0, stamp visible at head.

gap-stamp: stream=objquest10 units=blind-claim-gate,dashboard-drop11-text,supervision minutes=9

ACTION REQUIRED
- Main: add plans/hq/_workclaims/ to every stream sync template; mint OPS-CONDENSE or park Learning cron; dashboard holder merges Drop 8+9+10+11, pointer stub, pipeline --check green.
- Ravi: jobcommit mirrors 15-18 + this consumer, stamp U5T-noema-R4, PANEL R2, repin+flip same-commit rule, mint ravi-builder ahead.
- Next gap quest: resp-debt consumer or twin-slug mapping when batch-gate claim frees.
- Hadi: V22 lettering value when ready; nothing else new.
