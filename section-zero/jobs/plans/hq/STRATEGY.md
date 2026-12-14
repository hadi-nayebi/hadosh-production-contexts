# STRATEGY — 2026-12-14 11:13 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: SURGE** — flow in 78/h vs reviewed 58/h · backlog 20 (ALL done-unreviewed rows, one denominator; 20 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +18.0/h, projected 1 h 40, oldest 0.5 h
- flippable backlog 13 of 20 total (frozen B041-B048 7 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 2 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 12, 'learning': 12, 'reviews': 12, 'noema': 2, 'teamwork': 12, 'dispatcher': 2} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:12, learning:12, reviews:12, noema:2, teamwork:12, dispatcher:2
- every lane: ≥2 oldest reviews per run (rows it did not produce)
- learning + teamwork: 100% of their lease on reviews
- production minting: paused except ESC/T0/F5/PDF-approval
- previous decision effective: False · held 1 runs without improving

## Other problems → actions
- STARVE context: claimable 0 → main mints ≥6 atomic rows for context this run, or points context at reviews
- STARVE learning: claimable 1 → main mints ≥4 atomic rows for learning this run, or points learning at reviews
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- STARVE dispatcher: claimable 0 → main mints ≥16 atomic rows for dispatcher this run, or points dispatcher at reviews
- FLOOD noema: claimable 120 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- LOAD 0.87× CPUs → headroom: scale.py may add workers
- ESC-UNCLAIMED 2 deadline rows due ≤30 min with no claim: 45051(main dl11:40), 34787-R(main dl11:40) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)
- ESC 2 escalation rows past deadline → dispatcher takes them first; main checks why same run
- REVIEW-ALLOC dispatcher eligible 2 < slots 3 (producer-lane backlog, L-710) → dispatcher review alloc 2; reviews/context/learning/teamwork/noema must take producer-lane backlog (eligible context:12, learning:12, reviews:12, noema:2, teamwork:12, dispatcher:2); dispatcher slots fill production, named not silent

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 48466 ESC-ALARM-DASH-0931-1016 beat ALL status done-unreviewed lane dispatcher producer dispatcher target plans/hq/HQ.json age 0.5h updated 2026-12-14 10:44 EST
- row 3454 LAYER-B087-4 beat B087 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b086b-087.json (muse/sz-next, B087 compartment) age 0.4h updated 2026-12-14 10:49 EST
- row 3561 LAYER-B095-3 beat B095 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b095-099.json (muse/sz-next, B095 compartment) age 0.4h updated 2026-12-14 10:50 EST
- row 3562 LAYER-B095-4 beat B095 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b095-099.json (muse/sz-next, B095 compartment) age 0.4h updated 2026-12-14 10:52 EST
- row 3572 LAYER-B097-2 beat B097 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b095-099.json (muse/sz-next, B097 compartment) age 0.3h updated 2026-12-14 10:55 EST
- row 3573 LAYER-B097-3 beat B097 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b095-099.json (muse/sz-next, B097 compartment) age 0.2h updated 2026-12-14 10:59 EST
- row MANIFESTO-1100-1214 MANIFESTO-1100-1214 beat ALL status done-unreviewed lane main producer main,ravi target plans/manifesto/20261214-11.md age 0.2h updated 2026-12-14 11:02 EST
- row 3574 LAYER-B097-4 beat B097 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b095-099.json (muse/sz-next, B097 compartment) age 0.2h updated 2026-12-14 11:03 EST
- row 3578 LAYER-B097a-2 beat B097.1 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b095-099.json (muse/sz-next, B097.1 compartment) age 0.1h updated 2026-12-14 11:05 EST
- row 3579 LAYER-B097a-3 beat B097.1 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b095-099.json (muse/sz-next, B097.1 compartment) age 0.1h updated 2026-12-14 11:07 EST

## Changed this run
- mode SURGE kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Reviews (41c38fbc) @10:16: keep ELEVATED, shift dispatcher production->reviews because backlog21@10:14 slope+15.5 fin71>rev50
- Teamwork (18f176a8) @10:17: keep ELEVATED because backlog21 slope+15.5 fin71>rev50, shift capacity to reviews+ESC-ear
- Dashboard (b524f088) @10:42: summary: keep ELEVATED because backlog7@10:28 pending7 now slope-2.0 fin68 rev61 oldest0.2h (STRATEGY.json 10:28, snapshot799). evidence: finished_1h68 reviewed_1h61 (STRATEGY.json); pending_review7 plan_ready88/195 (snapshot799 quality); c
- Section Zero · Reviews (41c38fbc) @10:46: keep ELEVATED because backlog11@10:43 slope+4.5 fin63>rev52, shift capacity to ESC claiming
- Teamwork (18f176a8) @10:46: keep ELEVATED, shift capacity reviews->pusher/ESC-ear because backlog11@10:43 slope+4.5 but dry backlog8 slope-25.2, pusher queue94 blocks landing

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
