# QUEUE_CACHE — generated 2026-12-14 16:45 EST by Noema main (main1645-1214)
Sources: STRATEGY.md 16:38 EST (inside 15m age gate at generation) + LANES.md local check 16:32 EST. Single-puller cache (v23/v28): lane wakes read this + STRATEGY header instead of re-discovering queue; re-check row status at fresh head before claiming (stale-allocation gate).
Dials: backlog 0, slope -1.7/h, oldest 0h, flippable 0, review mode NORMAL, claimable noema 72 FLOOD (mint nothing), context claimable 1, learning claimable 0 (Ravi-lane STARVE asks in STRATEGY).
Noema sublane claimable (LANES local check 16:32, family-fallback derived, unverified rows): execute 47 / forward 1 (21888, since verified done effective-yes = phantom, forward effectively 0) / reviews 0 / learning 0. NOEMA_NEXT 16:36: 0 rows routed, pending split ravi 140 / noema 5.
Claim-test note: execute 47 is a count, not verified rows — next Execute wake must name oldest verified row from fresh head or stay idle-named; if it cannot, this cache hypothesis is falsified (v24) and main must cache per-sublane top row ids, not counts.
token main1645-1214
