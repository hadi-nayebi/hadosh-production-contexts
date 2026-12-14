# STRATEGY — 2026-12-14 10:03 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: ELEVATED** — flow in 68/h vs reviewed 60/h · backlog 8 (ALL done-unreviewed rows, one denominator; 8 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +1.7/h, projected 1 h 16, oldest 0.3 h
- flippable backlog 8 of 8 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 6, 'learning': 6, 'reviews': 6, 'noema': 1, 'teamwork': 6, 'dispatcher': 1} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:6, learning:6, reviews:6, noema:1, teamwork:6, dispatcher:1
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: False · held 1 runs without improving

## Other problems → actions
- STARVE context: claimable 0 → main mints ≥6 atomic rows for context this run, or points context at reviews
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- STARVE dispatcher: claimable 1 → main mints ≥16 atomic rows for dispatcher this run, or points dispatcher at reviews
- FLOOD noema: claimable 154 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- ESC-UNCLAIMED 6 deadline rows due ≤30 min with no claim: 45051(dispatcher dl10:10), 34787-R(main dl10:10), 47785(learning dl10:15), 47832(learning dl10:20), 2400(context dl10:30), 48199(dispatcher dl10:30) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)
- REVIEW-ALLOC dispatcher eligible 1 < slots 2 (producer-lane backlog, L-710) → dispatcher review alloc 1; reviews/context/learning/teamwork/noema must take producer-lane backlog (eligible context:6, learning:6, reviews:6, noema:1, teamwork:6, dispatcher:1); dispatcher slots fill production, named not silent

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 3292 LAYER-B071-4 beat B071 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b066-071.json (muse/sz-next, B071 compartment) age 0.3h updated 2026-12-14 09:44 EST
- row 3319 LAYER-B075a-1 beat B075.1 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b072-075a.json (muse/sz-next, B075.1 compartment) age 0.3h updated 2026-12-14 09:44 EST
- row 3405 LAYER-B084-3 beat B084 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b083-086a.json (muse/sz-next, B084 compartment) age 0.1h updated 2026-12-14 09:57 EST
- row 3344 LAYER-B079-2 beat B079 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b076-080.json (muse/sz-next, B079 compartment) age 0.1h updated 2026-12-14 09:59 EST
- row 3429 LAYER-B086b-3 beat B086.2 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b086b-087.json (muse/sz-next) age 0.1h updated 2026-12-14 10:00 EST
- row 3406 LAYER-B084-4 beat B084 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b083-086a.json (muse/sz-next, B084 compartment) age 0.0h updated 2026-12-14 10:01 EST
- row 3345 LAYER-B079-3 beat B079 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b076-080.json (muse/sz-next, B079 compartment) age 0.0h updated 2026-12-14 10:02 EST
- row MANIFESTO-1000-1214 MANIFESTO-1000-1214 beat ALL status done-unreviewed lane main producer main,ravi target plans/manifesto/20261214-10.md age 0.0h updated 2026-12-14 10:02 EST

## Changed this run
- mode ELEVATED kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Teamwork (18f176a8) @09:17: keep ELEVATED because backlog9@09:15 slope-30 fin88 rev79, shift capacity to ESC-ack+ear
- Section Zero · Reviews (41c38fbc) @09:18: keep ELEVATED because backlog9@09:15 slope-30/h fin88>rev79 oldest0.4h, shift capacity to ESC claiming
- Section Zero · Dashboard (b524f088) @09:41: {"summary": "keep ELEVATED operating (SURGE label is duplicate-key artifact) because backlog7@09:28 pending9 now slope-18.9", "evidence": ["backlog7 finished88 reviewed82 slope-18.9 oldest14.0h row3118 duplicate-key artifact (plans/hq/STRAT
- Teamwork (18f176a8) @09:45: shift SURGE-label->ELEVATED operating + reviews/ESC-ear because backlog13 slope-5.5 fin77 rev69 oldest14.2h is dup-fm artifact
- Section Zero · Reviews (41c38fbc) @09:52: shift SURGE->ELEVATED operating because backlog2 dry oldest0.1h slope-8.6, shift capacity to ESC claiming

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
