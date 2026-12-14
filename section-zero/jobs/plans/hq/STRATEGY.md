# STRATEGY — 2026-12-14 10:43 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: ELEVATED** — flow in 63/h vs reviewed 52/h · backlog 11 (ALL done-unreviewed rows, one denominator; 11 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +4.5/h, projected 1 h 22, oldest 0.4 h
- flippable backlog 6 of 11 total (frozen B041-B048 5 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 6, 'learning': 5, 'reviews': 6, 'noema': 3, 'teamwork': 6, 'dispatcher': 1} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:6, learning:5, reviews:6, noema:3, teamwork:6, dispatcher:1
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: False · held 2 runs without improving

## Other problems → actions
- STARVE context: claimable 0 → main mints ≥6 atomic rows for context this run, or points context at reviews
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- STARVE dispatcher: claimable 0 → main mints ≥16 atomic rows for dispatcher this run, or points dispatcher at reviews
- FLOOD noema: claimable 137 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- ESC-UNCLAIMED 6 deadline rows due ≤30 min with no claim: 2400(context dl10:30), 47437-R(learning dl10:50), 48639(noema dl11:00), 45051(main dl11:10), 34787-R(main dl11:10), 48252(noema dl11:10) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)
- ESC 1 escalation rows past deadline → dispatcher takes them first; main checks why same run
- REVIEW-ALLOC dispatcher eligible 1 < slots 2 (producer-lane backlog, L-710) → dispatcher review alloc 1; reviews/context/learning/teamwork/noema must take producer-lane backlog (eligible context:6, learning:5, reviews:6, noema:3, teamwork:6, dispatcher:1); dispatcher slots fill production, named not silent

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 48466 ESC-ALARM-DASH-0931-1016 beat ALL status done-unreviewed lane dispatcher producer dispatcher target plans/hq/HQ.json age 0.4h updated 2026-12-14 10:19 EST
- row 47832 GATE-REVIEW-ELIGIBLE-0913 beat ALL status done-unreviewed lane learning producer learning target plans/context/strategy.py age 0.3h updated 2026-12-14 10:28 EST
- row 48546 ESC-B016-CUEPATH-1020 beat B016 status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/jobs/ctx/25182.md age 0.2h updated 2026-12-14 10:34 EST
- row 3362 LAYER-B081-2 beat B081 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b076-080.json (muse/sz-next, B081 compartment) age 0.1h updated 2026-12-14 10:35 EST
- row 3452 LAYER-B087-2 beat B087 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b086b-087.json (muse/sz-next, B087 compartment) age 0.0h updated 2026-12-14 10:41 EST
- row 3363 LAYER-B081-3 beat B081 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b076-080.json (muse/sz-next, B081 compartment) age 0.0h updated 2026-12-14 10:43 EST

## Changed this run
- mode ELEVATED kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Teamwork (18f176a8) @09:45: shift SURGE-label->ELEVATED operating + reviews/ESC-ear because backlog13 slope-5.5 fin77 rev69 oldest14.2h is dup-fm artifact
- Section Zero · Reviews (41c38fbc) @09:52: shift SURGE->ELEVATED operating because backlog2 dry oldest0.1h slope-8.6, shift capacity to ESC claiming
- Section Zero · Reviews (41c38fbc) @10:16: keep ELEVATED, shift dispatcher production->reviews because backlog21@10:14 slope+15.5 fin71>rev50
- Teamwork (18f176a8) @10:17: keep ELEVATED because backlog21 slope+15.5 fin71>rev50, shift capacity to reviews+ESC-ear
- Dashboard (b524f088) @10:42: summary: keep ELEVATED because backlog7@10:28 pending7 now slope-2.0 fin68 rev61 oldest0.2h (STRATEGY.json 10:28, snapshot799). evidence: finished_1h68 reviewed_1h61 (STRATEGY.json); pending_review7 plan_ready88/195 (snapshot799 quality); c

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
