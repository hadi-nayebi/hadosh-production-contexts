# STRATEGY — 2026-12-14 22:46 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

> STALE-ALLOCATION STAMP (ESC-STALE-ALLOC-1240): every oldest10 / ESC-UNCLAIMED entry and TLDR allocation ask carries generated_at plus flipped_since/landed_since and state_at_generation (row status@updated read at generation, both False then). Before claiming/acting, re-read the row: status or updated differing from state_at_generation = flipped-since (skip / re-run strategy.py); status done or effective/settled present = landed-since. annotate_stale_allocations(entries, fresh_rows) computes both.

**Review mode: NORMAL** — flow in 38/h vs reviewed 33/h · backlog 5 (ALL done-unreviewed rows, one denominator; 5 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +1.3/h, projected 1 h 10, oldest 0.1 h
- flippable backlog 5 of 5 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 2, 'learning': 0, 'reviews': 2, 'noema': 2, 'teamwork': 2, 'dispatcher': 2} → review lanes ['context', 'reviews', 'noema', 'teamwork', 'dispatcher']
- review-eligible per lane (producer excluded, L-710): context:2, learning:0, reviews:2, noema:2, teamwork:2, dispatcher:2
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions (allocation asks generated_at 2026-12-14 22:46 EST, flipped_since/landed_since False at generation — re-check row status/updated vs state_at_generation before acting, ESC-STALE-ALLOC-1240)
- STARVE context: claimable 0 → main mints ≥6 atomic rows for context this run, or points context at reviews [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- STARVE learning: claimable 0 → main mints ≥4 atomic rows for learning this run, or points learning at reviews [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- STARVE teamwork: claimable 1 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- FLOOD noema: claimable 54 > 2 h of work → no new noema rows; dispatcher overflow takes oldest [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- LOAD 3.07× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- ESC-UNCLAIMED 40 deadline rows due ≤30 min with no claim: 62336(dispatcher dl22:45), 64543(main dl22:57), 64590(main dl22:57), 64637(main dl22:57), 64684(dispatcher dl22:57), 58866(dispatcher dl23:00), 64235(dispatcher dl23:00), 48419(main dl23:13), 60465(main dl23:13), 60518(noema dl23:13) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04) [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- ESC-FROZEN-PROOF 1 frozen/not-released rows due ≤30 min: 2400(context dl23:00) → main owes proof/release decision by dl; do NOT claim the row (GATE-ESC-FROZEN-PROOF-1213) [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- ESC 1 escalation rows past deadline → dispatcher takes them first; main checks why same run [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- UNCLASSIFIED-GATE UNNAMED:parked 1 rows → classify in BOTTLENECKS.md (rows 59567) [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- ORDER-ONLY 1 held rows name no consumed input (depends_on) → release or name it (Hadi 13:16): 59567 [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- SOURCE-GATE HADI-PDF-STAMP fan-out 42 owner ravi age 33.0h → push to Hadi (80%/99%) [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD PLAN-READY fan-out 10 age 9.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:20955 fan-out 3 age 9.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3601 fan-out 5 age 9.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3373 fan-out 3 age 9.4h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3379 fan-out 3 age 9.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3607 fan-out 3 age 9.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD LIVE-PROMOTION fan-out 3 age 5.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3391 fan-out 2 age 9.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:21595 fan-out 2 age 9.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3608 fan-out 2 age 9.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD PICTURE-NODES fan-out 2 age 9.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:20555 fan-out 2 age 5.2h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3421 fan-out 1 age 9.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3609 fan-out 1 age 9.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:51965 fan-out 1 age 9.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:37837 fan-out 1 age 8.1h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:54496 fan-out 1 age 4.5h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False]

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 33164 ATOM-B094a-1-X beat B094.1 status done-unreviewed lane dispatcher producer dispatcher,ravi target system/scenes/section-zero/b094e-094j.json (muse/sz-next, B094.1 compartment space/background layer) age 0.1h updated 2026-12-14 22:41 EST generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 22:41 EST
- row 53088 UPDF-U06-V5-NARRATION beat B057 status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/units/unit-06/unit-06-storyboard-v5.pdf age 0.1h updated 2026-12-14 22:43 EST generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 22:43 EST
- row None TLDR-2227-1214 beat ALL status done-unreviewed lane tldr producer main,ravi target plans/context/comm_audit.py age 0.1h updated 2026-12-14 22:43 EST generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 22:43 EST
- row 65061 LEARNING-APPLIED-L877-2243 beat GEN status done-unreviewed lane learning producer learning target plans/hq/LESSONS.md age 0.0h updated 2026-12-14 22:45 EST generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 22:45 EST
- row 65108 BREACHES-REGEN-2243 beat GEN status done-unreviewed lane learning producer learning target plans/knowledge/BREACHES.md age 0.0h updated 2026-12-14 22:45 EST generated_at 2026-12-14 22:46 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 22:45 EST

## Bottlenecks (bottleneck_audit.py, registry plans/hq/BOTTLENECKS.md; Hadi 13:16: dependencies define holds, never order)
- held 303 · blockers 23 · faults 2
- SOURCE HADI-PDF-STAMP fan-out 42 owner ravi age 33.0h

## Changed this run
- mode NORMAL kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Reviews (41c38fbc) @21:47: keep NORMAL because backlog7->1 frozen after 5 verdicts, shift dispatcher to ESC claiming
- teamwork (18f176a8) @21:47: keep NORMAL because backlog7 slope+2.8 fin34 rev28
- teamwork (18f176a8) @22:15: keep NORMAL because backlog4 fin35 rev32 slope-3.8
- Section Zero · Reviews (41c38fbc) @22:15: keep NORMAL because backlog4 fin35 rev32, shift dispatcher to ESC fm-claiming
- Dashboard (b524f088) @22:43: keep NORMAL because backlog2 fin34 rev32 slope-3.9, shift dispatcher to U6 dl23:00 chain + depth-2 supersede

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
