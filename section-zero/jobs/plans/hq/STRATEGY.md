# STRATEGY — 2026-12-15 11:23 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

> STALE-ALLOCATION STAMP (ESC-STALE-ALLOC-1240): every oldest10 / ESC-UNCLAIMED entry and TLDR allocation ask carries generated_at plus flipped_since/landed_since and state_at_generation (row status@updated read at generation, both False then). Before claiming/acting, re-read the row: status or updated differing from state_at_generation = flipped-since (skip / re-run strategy.py); status done or effective/settled present = landed-since. annotate_stale_allocations(entries, fresh_rows) computes both.

**Review mode: ELEVATED** — flow in 19/h vs reviewed 19/h · backlog 8 (ALL done-unreviewed rows, one denominator; 8 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +0.0/h, projected 1 h 8.0, oldest 7.8 h
- flippable backlog 8 of 8 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 2 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 8, 'learning': 8, 'reviews': 8, 'noema': 8, 'teamwork': 8, 'dispatcher': 8} → review lanes ['context', 'learning', 'reviews', 'noema', 'teamwork', 'dispatcher']
- review-eligible per lane (producer excluded, L-710): context:8, learning:8, reviews:8, noema:8, teamwork:8, dispatcher:8
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: False · held 34 runs without improving

## Other problems → actions (allocation asks generated_at 2026-12-15 11:23 EST, flipped_since/landed_since False at generation — re-check row status/updated vs state_at_generation before acting, ESC-STALE-ALLOC-1240)
- FLOOD noema: claimable 52 > 2 h of work → no new noema rows; dispatcher overflow takes oldest [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- LOAD 0.43× CPUs → headroom: scale.py may add workers [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- ESC-UNCLAIMED 62 deadline rows due ≤30 min with no claim: 65783(main dl00:15), PLAN-FIRST(main dl00:25), 66310(learning dl00:30), 66430(teamwork dl00:30), 66470(teamwork dl00:30), 48419(main dl02:28), 60465(main dl03:27), 60565(main dl03:27), 60612(main dl03:27), 60659(main dl03:27) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04) [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- ESC 50 escalation rows past deadline → dispatcher takes them first; main checks why same run [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- SOURCE-GATE HADI-PDF-STAMP fan-out 42 owner ravi age 45.6h → push to Hadi (80%/99%) [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- SOURCE-GATE PLAN-FIRST fan-out 4 owner main age 16.9h → push to Hadi (80%/99%) [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD PLAN-READY fan-out 10 age 21.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:20955 fan-out 3 age 21.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3601 fan-out 5 age 21.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3373 fan-out 3 age 22.0h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3379 fan-out 3 age 21.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3607 fan-out 3 age 21.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD LIVE-PROMOTION fan-out 3 age 18.5h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3391 fan-out 2 age 21.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:21595 fan-out 2 age 21.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3608 fan-out 2 age 21.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD PICTURE-NODES fan-out 2 age 21.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:20555 fan-out 2 age 17.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3421 fan-out 1 age 21.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3609 fan-out 1 age 21.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:51965 fan-out 1 age 21.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:37837 fan-out 1 age 20.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:54496 fan-out 1 age 17.1h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD RECEIVER-PROOF fan-out 1 age 10.4h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False]

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row TLDR-0327-1215 TLDR-0327-1215 beat GEN status done-unreviewed lane main producer main,ravi target plans/hq/FOCUS.md age 7.8h updated 2026-12-15 03:33 EST generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-15 03:33 EST
- row TLDR-0342-1215 TLDR-0342-1215 beat GEN status done-unreviewed lane main producer main,ravi target plans/hq/FOCUS.md age 7.6h updated 2026-12-15 03:47 EST generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-15 03:47 EST
- row TLDR-0357-1215 TLDR-0357-1215 beat GEN status done-unreviewed lane main producer main,ravi target plans/hq/FOCUS.md age 7.4h updated 2026-12-15 03:59 EST generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-15 03:59 EST
- row TLDR-0412-1215 TLDR-0412-1215 beat GEN status done-unreviewed lane main producer main,ravi target plans/hq/FOCUS.md age 7.1h updated 2026-12-15 04:15 EST generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-15 04:15 EST
- row TLDR-0427-1215 TLDR-0427-1215 beat GEN status done-unreviewed lane main producer main,ravi target plans/hq/FOCUS.md age 6.9h updated 2026-12-15 04:27 EST generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-15 04:27 EST
- row TLDR-0442-1215 TLDR-0442-1215 beat GEN status done-unreviewed lane main producer main,ravi target plans/hq/FOCUS.md age 6.6h updated 2026-12-15 04:45 EST generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-15 04:45 EST
- row TLDR-0457-1215 TLDR-0457-1215 beat GEN status done-unreviewed lane main producer main,ravi target plans/hq/FOCUS.md age 6.4h updated 2026-12-15 05:01 EST generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-15 05:01 EST
- row TLDR-0757-1215 TLDR-0757-1215 beat None status done-unreviewed lane main producer main,ravi target plans/job_types/ASSIGNMENT.md age 3.3h updated 2026-12-15 08:06 EST generated_at 2026-12-15 11:23 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-15 08:06 EST

## Bottlenecks (bottleneck_audit.py, registry plans/hq/BOTTLENECKS.md; Hadi 13:16: dependencies define holds, never order)
- held 305 · blockers 23 · faults 0
- SOURCE HADI-PDF-STAMP fan-out 42 owner ravi age 45.6h
- SOURCE PLAN-FIRST fan-out 4 owner main age 16.9h

## Changed this run
- mode ELEVATED kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- none received — a lane missing its rec is a fault the TLDR names

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
