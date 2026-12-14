# STRATEGY — 2026-12-14 11:28 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: ELEVATED** — flow in 61/h vs reviewed 51/h · backlog 10 (ALL done-unreviewed rows, one denominator; 9 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -10.0/h, projected 1 h 20, oldest 0.5 h
- flippable backlog 7 of 10 total (frozen B041-B048 3 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 0 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 6, 'learning': 6, 'reviews': 6, 'noema': 0, 'teamwork': 6, 'dispatcher': 0} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:6, learning:6, reviews:6, noema:0, teamwork:6, dispatcher:0
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions
- STARVE context: claimable 0 → main mints ≥6 atomic rows for context this run, or points context at reviews
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- STARVE dispatcher: claimable 0 → main mints ≥16 atomic rows for dispatcher this run, or points dispatcher at reviews
- FLOOD noema: claimable 93 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- ESC-UNCLAIMED 2 deadline rows due ≤30 min with no claim: 45051(main dl11:40), 34787-R(main dl11:40) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)
- ESC 2 escalation rows past deadline → dispatcher takes them first; main checks why same run
- REVIEW-ALLOC dispatcher eligible 0/10 (producer-lane backlog) → dispatcher review slots 0, overflow only; context/learning/reviews must take the producer-lane backlog oldest-first (claim-review)
- REVIEW-ALLOC dispatcher eligible 0 < slots 2 (producer-lane backlog, L-710) → dispatcher review alloc 0; reviews/context/learning/teamwork must take producer-lane backlog (eligible context:6, learning:6, reviews:6, noema:0, teamwork:6, dispatcher:0); dispatcher slots fill production, named not silent

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 3368 LAYER-B082-2 beat B082 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b076-080.json (muse/sz-next, B082 compartment) age 0.2h updated 2026-12-14 11:17 EST
- row 3369 LAYER-B082-3 beat B082 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b076-080.json (muse/sz-next, B082 compartment) age 0.2h updated 2026-12-14 11:18 EST
- row 3370 LAYER-B082-4 beat B082 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b076-080.json (muse/sz-next, B082 compartment) age 0.2h updated 2026-12-14 11:19 EST
- row 25182 FIX-B016-B020-CUE-DRIFT-V99 beat B016 status done-unreviewed lane noema producer noema,noema-execute exec0921-1214 target None age 0.0h updated 2026-12-14 11:26 EST
- row 48252-R ESC-U07-P15-POLISH-1000-R beat B067 status done-unreviewed lane noema producer dispatcher,noema,ravi target plans/context/units/unit-07/desc_v6.json P15 lettered render age 0.0h updated 2026-12-14 11:26 EST
- row 3437 LAYER-B086c-5 beat B086.3 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b086b-087.json (muse/sz-next) age 0.0h updated 2026-12-14 11:27 EST
- row 3443 LAYER-B086d-5 beat B086.4 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b086b-087.json (muse/sz-next) age 0.0h updated 2026-12-14 11:27 EST

## Changed this run
- review mode SURGE → ELEVATED

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Dashboard (b524f088) @10:42: summary: keep ELEVATED because backlog7@10:28 pending7 now slope-2.0 fin68 rev61 oldest0.2h (STRATEGY.json 10:28, snapshot799). evidence: finished_1h68 reviewed_1h61 (STRATEGY.json); pending_review7 plan_ready88/195 (snapshot799 quality); c
- Section Zero · Reviews (41c38fbc) @10:46: keep ELEVATED because backlog11@10:43 slope+4.5 fin63>rev52, shift capacity to ESC claiming
- Teamwork (18f176a8) @10:46: keep ELEVATED, shift capacity reviews->pusher/ESC-ear because backlog11@10:43 slope+4.5 but dry backlog8 slope-25.2, pusher queue94 blocks landing
- Section Zero · Reviews (41c38fbc) @11:14: keep SURGE because backlog20@11:13 slope+18 fin78>rev58
- Teamwork (18f176a8) @11:17: keep SURGE, shift capacity reviews->main ESC/ear because backlog20@11:13 slope+18 but claim-review EMPTY backlog4 at 11:15 and main claimable15

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
