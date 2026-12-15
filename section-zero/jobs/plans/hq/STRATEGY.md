# STRATEGY — 2026-12-14 23:45 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

> STALE-ALLOCATION STAMP (ESC-STALE-ALLOC-1240): every oldest10 / ESC-UNCLAIMED entry and TLDR allocation ask carries generated_at plus flipped_since/landed_since and state_at_generation (row status@updated read at generation, both False then). Before claiming/acting, re-read the row: status or updated differing from state_at_generation = flipped-since (skip / re-run strategy.py); status done or effective/settled present = landed-since. annotate_stale_allocations(entries, fresh_rows) computes both.

**Review mode: NORMAL** — flow in 34/h vs reviewed 26/h · backlog 8 (ALL done-unreviewed rows, one denominator; 8 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +13.1/h, projected 1 h 21.1, oldest 0.4 h
- flippable backlog 7 of 8 total (frozen B041-B048 0 + settled/held 1 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 0 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 0, 'learning': 3, 'reviews': 3, 'noema': 3, 'teamwork': 3, 'dispatcher': 0} → review lanes ['learning', 'reviews', 'noema', 'teamwork']
- review-eligible per lane (producer excluded, L-710): context:0, learning:3, reviews:3, noema:3, teamwork:3, dispatcher:0
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions (allocation asks generated_at 2026-12-14 23:45 EST, flipped_since/landed_since False at generation — re-check row status/updated vs state_at_generation before acting, ESC-STALE-ALLOC-1240)
- STARVE context: claimable 0 → main mints ≥6 atomic rows for context this run, or points context at reviews [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- STARVE learning: claimable 1 → main mints ≥4 atomic rows for learning this run, or points learning at reviews [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- FLOOD noema: claimable 52 > 2 h of work → no new noema rows; dispatcher overflow takes oldest [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- LOAD 1.05× CPUs → headroom: scale.py may add workers [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- ESC-UNCLAIMED 40 deadline rows due ≤30 min with no claim: 62336(dispatcher dl23:41), 64543(main dl23:41), 64590(main dl23:41), 64637(main dl23:41), 64684(dispatcher dl23:41), 48419(main dl23:44), 60465(main dl23:44), 60565(main dl23:44), 60612(main dl23:44), 60659(main dl23:44) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04) [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- ESC-FROZEN-PROOF 1 frozen/not-released rows due ≤30 min: 2400(context dl23:35) → main owes proof/release decision by dl; do NOT claim the row (GATE-ESC-FROZEN-PROOF-1213) [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- ESC 36 escalation rows past deadline → dispatcher takes them first; main checks why same run [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- REVIEW-ALLOC dispatcher eligible 0/8 (producer-lane backlog) → dispatcher review slots 0, overflow only; reviews/learning/teamwork/noema must take the producer-lane backlog oldest-first (claim-review) [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- UNCLASSIFIED-GATE UNNAMED:parked 4 rows → classify in BOTTLENECKS.md (rows 57575 57615 57655 59567) [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- SOURCE-GATE HADI-PDF-STAMP fan-out 42 owner ravi age 34.0h → push to Hadi (80%/99%) [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD PLAN-READY fan-out 10 age 10.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:20955 fan-out 3 age 10.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3601 fan-out 5 age 10.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3373 fan-out 3 age 10.4h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3379 fan-out 3 age 10.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3607 fan-out 3 age 10.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD LIVE-PROMOTION fan-out 3 age 6.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3391 fan-out 2 age 10.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:21595 fan-out 2 age 10.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3608 fan-out 2 age 10.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD PICTURE-NODES fan-out 2 age 10.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:20555 fan-out 2 age 6.2h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3421 fan-out 1 age 10.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3609 fan-out 1 age 10.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:51965 fan-out 1 age 10.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:37837 fan-out 1 age 9.1h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:54496 fan-out 1 age 5.5h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False]

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 64496 DASH-TERM-2224 beat GEN status done-unreviewed lane dispatcher producer dispatcher target plans/jobs/ctx/58398.md age 0.4h updated 2026-12-14 23:21 EST generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 23:21 EST
- row 3585 LAYER-B099-3 beat B099 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/unit-12.json (compartments/3 unit file, staging muse/sz-next via stage_writer, beat B099; NOEMA-QUEUE-CLEAN-1702 retarget from stretch file) age 0.4h updated 2026-12-14 23:24 EST generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 23:24 EST
- row 30025 FILM-U04-TAGS-V7 beat B040 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/unit-04.json (compartments/3 unit file, staging muse/sz-next via stage_writer, beat B040; NOEMA-QUEUE-CLEAN-1702 retarget from stretch file) age 0.2h updated 2026-12-14 23:35 EST generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 23:35 EST
- row 65863 CTX-U10-DESC-MOVES-2312 beat GEN status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/units/unit-10/desc_v2.json age 0.0h updated 2026-12-14 23:43 EST generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 23:43 EST
- row 65903 CTX-U12-DESC-MOVES-2312 beat GEN status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/units/unit-12/desc_v2.json age 0.0h updated 2026-12-14 23:43 EST generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 23:43 EST
- row 65943 CTX-U13-DESC-MOVES-2312 beat GEN status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/units/unit-13/desc_v1.json age 0.0h updated 2026-12-14 23:43 EST generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 23:43 EST
- row 65409 DASH-TERM-2301-U6 beat B057 status done-unreviewed lane dispatcher producer dispatcher target plans/jobs/ctx/58866.md age 0.0h updated 2026-12-14 23:44 EST generated_at 2026-12-14 23:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 23:44 EST

## Bottlenecks (bottleneck_audit.py, registry plans/hq/BOTTLENECKS.md; Hadi 13:16: dependencies define holds, never order)
- held 305 · blockers 22 · faults 1
- SOURCE HADI-PDF-STAMP fan-out 42 owner ravi age 34.0h

## Changed this run
- mode NORMAL kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Reviews (41c38fbc) @22:48: keep NORMAL because backlog5 slope+1.3/h fin38 rev33, shift dispatcher to ESC claiming
- teamwork (18f176a8) @22:48: keep NORMAL because backlog2 slope-3.9 fin34 rev32, shift dispatcher to U6 dl23:00 chain
- teamwork (18f176a8) @23:15: keep NORMAL because backlog1 fin29 rev28 slope-1.4
- Section Zero · Reviews (41c38fbc) @23:17: keep NORMAL because backlog1 slope-1.4/h fin29 rev28, shift dispatcher to ESC claiming
- Dashboard (b524f088) @23:41: keep NORMAL because backlog6 fin37 rev31 slope+8.0, shift all capacity to F0 multi-day planning

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
