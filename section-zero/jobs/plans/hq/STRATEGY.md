# STRATEGY — 2026-12-14 08:59 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: ELEVATED** — flow in 80/h vs reviewed 63/h · backlog 17 (ALL done-unreviewed rows, one denominator; 17 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +0.0/h, projected 1 h 34, oldest 0.7 h
- flippable backlog 17 of 17 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 2 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 10, 'learning': 14, 'reviews': 14, 'noema': 15, 'teamwork': 15, 'dispatcher': 3} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:10, learning:14, reviews:14, noema:15, teamwork:15, dispatcher:3
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions
- STARVE context: claimable 1 → main mints ≥6 atomic rows for context this run, or points context at reviews
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- FLOOD noema: claimable 191 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- ESC-UNCLAIMED 6 deadline rows due ≤30 min with no claim: 44651(reviews dl09:00), 44691(reviews dl09:00), 44731(reviews dl09:00), 44451-R(reviews dl09:00), 45051(dispatcher dl09:10), 46488(dispatcher dl09:20) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 44451 UPDF-VERIFY-U05-4 beat B051 status done-unreviewed lane reviews producer reviews target plans/context/units/unit-05/VERIFY.md age 0.7h updated 2026-12-14 08:17 EST
- row 43971 ANCHOR-U05-P23 beat B055 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B055.md age 0.3h updated 2026-12-14 08:44 EST
- row 44291 ANCHOR-U05-P141 beat B056 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B056.md age 0.3h updated 2026-12-14 08:44 EST
- row 46147 DASH-ESC-REOWN-0711 beat ALL status done-unreviewed lane dispatcher producer dispatcher target plans/context/lane_queue.py age 0.2h updated 2026-12-14 08:46 EST
- row 47009 ESC-42011-FM-0820 beat B072 status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/jobs/ctx/42011.md age 0.2h updated 2026-12-14 08:46 EST
- row 47136 ESC-B005-WAV-LIVE-0834 beat B005 status done-unreviewed lane main producer main,main-worker,ravi target live muse/section-zero-polish section-zero/muse-polish/system/scenes/assets/audio/voice/placeholder-ravi/B005_ravi.wav + plans/context/live_promote.py (load gate) + plans/context/scene_load.js age 0.2h updated 2026-12-14 08:46
- row 44011 ANCHOR-U05-P24 beat B055 status done-unreviewed lane context producer context,ravi,ravi-ctxrev target plans/context/B055.md age 0.2h updated 2026-12-14 08:46 EST
- row 34787 AUDIO-B103-4-EAR-SWAP beat B103.4 status done-unreviewed lane main producer main target plans/context/reports/AUDIO-BASE-100.md age 0.2h updated 2026-12-14 08:47 EST
- row 44051 ANCHOR-U05-P133 beat B055 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B055.md age 0.2h updated 2026-12-14 08:47 EST
- row 44611 UPDF-VERIFY-U05-8 beat B053.1 status done-unreviewed lane reviews producer dispatcher,ravi,reviews target plans/context/units/unit-05/VERIFY.md age 0.2h updated 2026-12-14 08:47 EST

## Changed this run
- review mode SURGE → ELEVATED

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Reviews (41c38fbc) @08:05: keep ELEVATED because backlog6 dry oldest0.1h slope-7.3/h but ESC-unclaimed52
- Section Zero · Dashboard (b524f088) @08:07: keep ELEVATED because backlog2@07:51 fin37/h rev35/h pending8 snapshot766, but shift capacity to ESC claiming: 54 deadline rows unclaimed 45 overdue (42131/42171 dl07:30, 45900, 34787) beside claimable noema195/context50 teamwork1 (lane_que
- Teamwork (18f176a8) @08:17: keep ELEVATED because backlog8 slope+5.6 fin47>rev39 oldest0.2h (NUMBERS08:02), shift capacity to ESC claiming
- Section Zero · Reviews (41c38fbc) @08:18: keep ELEVATED because backlog7 dry slope+2.6/h oldest0.2h but shift capacity to ESC claiming
- Section Zero · Dashboard (b524f088) @08:41: keep SURGE because backlog17@08:29 -> pending25@08:39, fin61/h rev44/h slope+23.7
- Teamwork (18f176a8) @08:48: keep SURGE because backlog24@08:45 slope+22.3 fin79>rev55, shift ESC-ack capacity to dispatcher/context
- Section Zero · Reviews (41c38fbc) @08:50: keep SURGE because backlog28@08:43 slope+29.3/h fin79>rev51, dry16@08:50 still rising inflow

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
