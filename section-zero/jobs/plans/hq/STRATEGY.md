# STRATEGY — 2026-12-14 10:18 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: ELEVATED** — flow in 72/h vs reviewed 65/h · backlog 7 (ALL done-unreviewed rows, one denominator; 7 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -10.3/h, projected 1 h 14, oldest 0.6 h
- flippable backlog 7 of 7 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 5, 'learning': 4, 'reviews': 5, 'noema': 3, 'teamwork': 5, 'dispatcher': 1} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:5, learning:4, reviews:5, noema:3, teamwork:5, dispatcher:1
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions
- STARVE context: claimable 0 → main mints ≥6 atomic rows for context this run, or points context at reviews
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- STARVE dispatcher: claimable 0 → main mints ≥16 atomic rows for dispatcher this run, or points dispatcher at reviews
- FLOOD noema: claimable 140 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- ESC-UNCLAIMED 5 deadline rows due ≤30 min with no claim: 47832(learning dl10:20), 2400(context dl10:30), 45051(main dl10:40), 34787-R(main dl10:40), 48252(noema dl10:40) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)
- REVIEW-ALLOC dispatcher eligible 1 < slots 2 (producer-lane backlog, L-710) → dispatcher review alloc 1; reviews/context/learning/teamwork/noema must take producer-lane backlog (eligible context:5, learning:4, reviews:5, noema:3, teamwork:5, dispatcher:1); dispatcher slots fill production, named not silent

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 3292 LAYER-B071-4 beat B071 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b066-071.json (muse/sz-next, B071 compartment) age 0.6h updated 2026-12-14 09:44 EST
- row 3319 LAYER-B075a-1 beat B075.1 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b072-075a.json (muse/sz-next, B075.1 compartment) age 0.6h updated 2026-12-14 09:44 EST
- row 48079 GATE-DUP-FM-STRATEGY-0947 beat ALL status done-unreviewed lane learning producer learning target plans/context/strategy.py + plans/context/jobcommit.py age 0.0h updated 2026-12-14 10:16 EST
- row 48332 ESC-STORAGE-MANIFEST-1010 beat B001 status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/reports/STORAGE-MANIFEST-AUDIT-1010.md age 0.0h updated 2026-12-14 10:16 EST
- row 48159 ESC-HEAD-LAND-0950 beat B016 status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/reports/REVIEW-B016-B021-SYNC-V99.md + plans/jobs/ctx/47912.md + plans/jobs/ctx/47872.md + plans/jobs/ctx/47992.md at muse/sz-jobs head age 0.0h updated 2026-12-14 10:17 EST
- row 3418 LAYER-B086-4 beat B086 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b083-086a.json (muse/sz-next, B086 compartment) age 0.0h updated 2026-12-14 10:18 EST
- row 3357 LAYER-B080-3 beat B080 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b076-080.json (muse/sz-next, B080 compartment) age -0.0h updated 2026-12-14 10:20 EST

## Changed this run
- mode ELEVATED kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Dashboard (b524f088) @09:41: {"summary": "keep ELEVATED operating (SURGE label is duplicate-key artifact) because backlog7@09:28 pending9 now slope-18.9", "evidence": ["backlog7 finished88 reviewed82 slope-18.9 oldest14.0h row3118 duplicate-key artifact (plans/hq/STRAT
- Teamwork (18f176a8) @09:45: shift SURGE-label->ELEVATED operating + reviews/ESC-ear because backlog13 slope-5.5 fin77 rev69 oldest14.2h is dup-fm artifact
- Section Zero · Reviews (41c38fbc) @09:52: shift SURGE->ELEVATED operating because backlog2 dry oldest0.1h slope-8.6, shift capacity to ESC claiming
- Section Zero · Reviews (41c38fbc) @10:16: keep ELEVATED, shift dispatcher production->reviews because backlog21@10:14 slope+15.5 fin71>rev50
- Teamwork (18f176a8) @10:17: keep ELEVATED because backlog21 slope+15.5 fin71>rev50, shift capacity to reviews+ESC-ear

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
