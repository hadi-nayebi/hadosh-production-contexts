# STRATEGY — 2026-12-15 00:13 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

> STALE-ALLOCATION STAMP (ESC-STALE-ALLOC-1240): every oldest10 / ESC-UNCLAIMED entry and TLDR allocation ask carries generated_at plus flipped_since/landed_since and state_at_generation (row status@updated read at generation, both False then). Before claiming/acting, re-read the row: status or updated differing from state_at_generation = flipped-since (skip / re-run strategy.py); status done or effective/settled present = landed-since. annotate_stale_allocations(entries, fresh_rows) computes both.

**Review mode: NORMAL** — flow in 38/h vs reviewed 28/h · backlog 10 (ALL done-unreviewed rows, one denominator; 10 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +5.5/h, projected 1 h 20, oldest 0.5 h
- flippable backlog 10 of 10 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 6, 'learning': 5, 'reviews': 10, 'noema': 10, 'teamwork': 10, 'dispatcher': 4} → review lanes ['reviews', 'noema', 'teamwork', 'context', 'learning', 'dispatcher']
- review-eligible per lane (producer excluded, L-710): context:6, learning:5, reviews:10, noema:10, teamwork:10, dispatcher:4
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions (allocation asks generated_at 2026-12-15 00:13 EST, flipped_since/landed_since False at generation — re-check row status/updated vs state_at_generation before acting, ESC-STALE-ALLOC-1240)
- STARVE context: claimable 0 → main mints ≥6 atomic rows for context this run, or points context at reviews [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- STARVE learning: claimable 0 → main mints ≥4 atomic rows for learning this run, or points learning at reviews [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- FLOOD noema: claimable 53 > 2 h of work → no new noema rows; dispatcher overflow takes oldest [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- LOAD 0.82× CPUs → headroom: scale.py may add workers [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- ESC-UNCLAIMED 45 deadline rows due ≤30 min with no claim: 66230(main dl23:57), 65362(main dl00:00), 65783(main dl00:15), 48419(main dl00:19), 60465(main dl00:19), 60565(main dl00:19), 60612(main dl00:19), 60659(main dl00:19), 60753(main dl00:19), 60800(main dl00:19) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04) [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- ESC 2 escalation rows past deadline → dispatcher takes them first; main checks why same run [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- SOURCE-GATE HADI-PDF-STAMP fan-out 42 owner ravi age 34.4h → push to Hadi (80%/99%) [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- SOURCE-GATE PLAN-FIRST fan-out 4 owner main age 5.7h → push to Hadi (80%/99%) [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD PLAN-READY fan-out 10 age 10.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:20955 fan-out 3 age 10.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3601 fan-out 5 age 10.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3373 fan-out 3 age 10.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3379 fan-out 3 age 10.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3607 fan-out 3 age 10.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD LIVE-PROMOTION fan-out 3 age 7.4h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3391 fan-out 2 age 10.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:21595 fan-out 2 age 10.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3608 fan-out 2 age 10.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD PICTURE-NODES fan-out 2 age 10.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:20555 fan-out 2 age 6.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3421 fan-out 1 age 10.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3609 fan-out 1 age 10.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:51965 fan-out 1 age 10.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:37837 fan-out 1 age 9.6h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:54496 fan-out 1 age 5.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False]

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 65943 CTX-U13-DESC-MOVES-2312 beat GEN status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/units/unit-13/desc_v1.json age 0.5h updated 2026-12-14 23:43 EST generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 23:43 EST
- row 65823 CTX-U06-DESC-MOVES-2312 beat B057 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/units/unit-06/desc_v5.json age 0.5h updated 2026-12-14 23:46 EST generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 23:46 EST
- row 66270 LEARN-U01-STALE-EVID-2327 beat B001 status done-unreviewed lane learning producer learning,ravi target plans/context/units/unit-01/fresh_check_v9_narration.md age 0.4h updated 2026-12-14 23:48 EST generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 23:48 EST
- row 66350 LEARN-SELFCITE-GATE-2327 beat GEN status done-unreviewed lane learning producer learning,ravi target plans/context/jobstats.py age 0.4h updated 2026-12-14 23:48 EST generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 23:48 EST
- row 66063 UPDF-U04-OCCPATH-MIXED-2313 beat B036 status done-unreviewed lane context producer context,ravi,ravi-ctxrev target plans/context/units/unit-04/desc_v7.json age 0.4h updated 2026-12-14 23:48 EST generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 23:48 EST
- row 66684 REF-REFRESH-2343 beat GEN status done-unreviewed lane context producer context,dispatcher target plans/context/units/unit-13/REF.md age 0.4h updated 2026-12-14 23:52 EST generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 23:52 EST
- row 66884 PLAN-ATOMIC-GATE-2342 beat GEN status done-unreviewed lane learning producer dispatcher,learning,ravi target plans/context/plan_atomic_check.py age 0.2h updated 2026-12-15 00:04 EST generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-15 00:04 EST
- row 66557 DASH-F0-THREAD-2344 beat GEN status done-unreviewed lane main producer main target plans/hq/FOCUS.md age 0.1h updated 2026-12-15 00:06 EST generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-15 00:06 EST
- row 66924 PLAN-DUR-MEASURE-2342 beat GEN status done-unreviewed lane learning producer dispatcher,learning,ravi target plans/context/reports/PLAN_DURATIONS.md age 0.1h updated 2026-12-15 00:07 EST generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-15 00:07 EST
- row 66390 LEARN-U07-PANELIMG-2327 beat B068 status done-unreviewed lane learning producer dispatcher,learning,ravi target plans/context/units/unit-07/desc_v7.json age 0.1h updated 2026-12-15 00:10 EST generated_at 2026-12-15 00:13 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-15 00:10 EST

## Bottlenecks (bottleneck_audit.py, registry plans/hq/BOTTLENECKS.md; Hadi 13:16: dependencies define holds, never order)
- held 305 · blockers 23 · faults 0
- SOURCE HADI-PDF-STAMP fan-out 42 owner ravi age 34.4h
- SOURCE PLAN-FIRST fan-out 4 owner main age 5.7h

## Changed this run
- mode NORMAL kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- teamwork (18f176a8) @23:15: keep NORMAL because backlog1 fin29 rev28 slope-1.4
- Section Zero · Reviews (41c38fbc) @23:17: keep NORMAL because backlog1 slope-1.4/h fin29 rev28, shift dispatcher to ESC claiming
- Dashboard (b524f088) @23:41: keep NORMAL because backlog6 fin37 rev31 slope+8.0, shift all capacity to F0 multi-day planning
- Section Zero · Reviews (41c38fbc) @23:46: keep NORMAL because backlog6 fin37 rev31 slope+8.0/h, shift dispatcher/main to ESC claiming
- teamwork (18f176a8) @23:47: keep NORMAL because backlog6 fin37 rev31 slope+8.0, shift capacity to F0 planning + ack debt

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
