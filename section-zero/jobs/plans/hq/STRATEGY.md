# STRATEGY — 2026-12-14 16:20 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

> STALE-ALLOCATION STAMP (ESC-STALE-ALLOC-1240): every oldest10 / ESC-UNCLAIMED entry and TLDR allocation ask carries generated_at plus flipped_since/landed_since and state_at_generation (row status@updated read at generation, both False then). Before claiming/acting, re-read the row: status or updated differing from state_at_generation = flipped-since (skip / re-run strategy.py); status done or effective/settled present = landed-since. annotate_stale_allocations(entries, fresh_rows) computes both.

**Review mode: NORMAL** — flow in 22/h vs reviewed 19/h · backlog 3 (ALL done-unreviewed rows, one denominator; 3 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +0.0/h, projected 1 h 6, oldest 0.1 h
- flippable backlog 2 of 3 total (frozen B041-B048 0 + settled/held 1 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 3, 'learning': 2, 'reviews': 3, 'noema': 2, 'teamwork': 3, 'dispatcher': 2} → review lanes ['context', 'reviews', 'teamwork', 'learning', 'noema', 'dispatcher']
- review-eligible per lane (producer excluded, L-710): context:3, learning:2, reviews:3, noema:2, teamwork:3, dispatcher:2
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions (allocation asks generated_at 2026-12-14 16:20 EST, flipped_since/landed_since False at generation — re-check row status/updated vs state_at_generation before acting, ESC-STALE-ALLOC-1240)
- STARVE context: claimable 0 → main mints ≥6 atomic rows for context this run, or points context at reviews [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- STARVE learning: claimable 0 → main mints ≥4 atomic rows for learning this run, or points learning at reviews [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- FLOOD noema: claimable 72 > 2 h of work → no new noema rows; dispatcher overflow takes oldest [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- LOAD 8.02× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- ESC-UNCLAIMED 2 deadline rows due ≤30 min with no claim: 53649(dispatcher dl16:15), 54816(reviews dl16:45) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04) [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- ESC 2 escalation rows past deadline → dispatcher takes them first; main checks why same run [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- UNCLASSIFIED-GATE UNNAMED:parked 1 rows → classify in BOTTLENECKS.md (rows 20555) [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- STALE-HOLD row:52045 gate done, 1 rows still held → release (rows 3279) [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- SOURCE-GATE HADI-PDF-STAMP fan-out 36 owner ravi age 26.6h → push to Hadi (80%/99%) [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:52045 fan-out 1 age 2.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD PLAN-READY fan-out 10 age 2.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:20955 fan-out 3 age 2.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3601 fan-out 5 age 2.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3373 fan-out 3 age 3.0h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3379 fan-out 3 age 2.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3607 fan-out 3 age 2.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3391 fan-out 2 age 2.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:21595 fan-out 2 age 2.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3608 fan-out 2 age 2.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD PICTURE-NODES fan-out 2 age 3.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3421 fan-out 1 age 2.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3609 fan-out 1 age 2.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:51965 fan-out 1 age 2.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False]

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 54863 GATE-FUTURE-UPDATED-1607 beat ALL status done-unreviewed lane learning producer learning target plans/context/jobcommit.py age 0.0h updated 2026-12-14 16:18 EST generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 16:18 EST
- row 54536 ESC-GITMAIL-1545 beat B001 status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/hq/GITMAIL_PILOT.md + hq/noema/pull_hq.sh incremental audit age 0.0h updated 2026-12-14 16:20 EST generated_at 2026-12-14 16:20 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 16:20 EST

## Bottlenecks (bottleneck_audit.py, registry plans/hq/BOTTLENECKS.md; Hadi 13:16: dependencies define holds, never order)
- held 295 · blockers 26 · faults 2
- SOURCE HADI-PDF-STAMP fan-out 36 owner ravi age 26.6h

## Changed this run
- mode NORMAL kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Dashboard (b524f088) @15:53: keep NORMAL because backlog3 slope-15.0 oldest0.6h, shift capacity to ESC claiming (54416) + U6 PDF + noema overflow
- Teamwork (18f176a8) @15:55: keep NORMAL because backlog7 slope+4.4 oldest0.6h, shift capacity to ESC claiming + reviews + U6 builder
- Section Zero · Reviews (41c38fbc) @16:00: keep NORMAL because backlog7 slope+4.4 oldest0.6h, shift to ESC claiming + U6 PDF + compartments migration
- Teamwork (18f176a8) @16:18: keep NORMAL because backlog1 slope-3.6 oldest0.2h, shift capacity to ESC/stale-claim claiming + U6 builder + noema overflow

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
