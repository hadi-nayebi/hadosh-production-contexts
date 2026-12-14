# STRATEGY — 2026-12-14 15:33 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

> STALE-ALLOCATION STAMP (ESC-STALE-ALLOC-1240): every oldest10 / ESC-UNCLAIMED entry and TLDR allocation ask carries generated_at plus flipped_since/landed_since and state_at_generation (row status@updated read at generation, both False then). Before claiming/acting, re-read the row: status or updated differing from state_at_generation = flipped-since (skip / re-run strategy.py); status done or effective/settled present = landed-since. annotate_stale_allocations(entries, fresh_rows) computes both.

**Review mode: NORMAL** — flow in 40/h vs reviewed 37/h · backlog 3 (ALL done-unreviewed rows, one denominator; 3 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -15.0/h, projected 1 h 6, oldest 0.6 h
- flippable backlog 3 of 3 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 2, 'learning': 3, 'reviews': 3, 'noema': 3, 'teamwork': 3, 'dispatcher': 2} → review lanes ['learning', 'reviews', 'noema', 'teamwork', 'context', 'dispatcher']
- review-eligible per lane (producer excluded, L-710): context:2, learning:3, reviews:3, noema:3, teamwork:3, dispatcher:2
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions (allocation asks generated_at 2026-12-14 15:33 EST, flipped_since/landed_since False at generation — re-check row status/updated vs state_at_generation before acting, ESC-STALE-ALLOC-1240)
- STARVE learning: claimable 1 → main mints ≥4 atomic rows for learning this run, or points learning at reviews [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- STARVE teamwork: claimable 1 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- FLOOD noema: claimable 72 > 2 h of work → no new noema rows; dispatcher overflow takes oldest [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- LOAD 6.14× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- ESC-UNCLAIMED 3 deadline rows due ≤30 min with no claim: 53649(dispatcher dl15:30), 53729(context dl15:45), 54416(dispatcher dl15:50) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04) [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- ESC-FROZEN-PROOF 1 frozen/not-released rows due ≤30 min: 2400(context dl15:30) → main owes proof/release decision by dl; do NOT claim the row (GATE-ESC-FROZEN-PROOF-1213) [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- ESC 1 escalation rows past deadline → dispatcher takes them first; main checks why same run [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- UNCLASSIFIED-GATE UNNAMED:parked 1 rows → classify in BOTTLENECKS.md (rows 32764) [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- STALE-HOLD row:52045 gate done, 1 rows still held → release (rows 3279) [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- SOURCE-GATE HADI-PDF-STAMP fan-out 35 owner ravi age 25.8h → push to Hadi (80%/99%) [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:52045 fan-out 1 age 2.1h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD PLAN-READY fan-out 10 age 2.1h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:20955 fan-out 3 age 2.1h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3601 fan-out 5 age 2.1h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3373 fan-out 3 age 2.2h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3379 fan-out 3 age 2.1h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3607 fan-out 3 age 2.1h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3391 fan-out 2 age 2.1h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:21595 fan-out 2 age 2.1h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3608 fan-out 2 age 2.1h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD PICTURE-NODES fan-out 2 age 2.5h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3421 fan-out 1 age 2.1h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3609 fan-out 1 age 2.1h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:51965 fan-out 1 age 2.1h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False]

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 52045 LAYER-B067-2R beat B067 status done-unreviewed lane dispatcher producer dispatcher,ravi target system/scenes/section-zero/b066-071.json (muse/sz-next, B067 compartment) age 0.6h updated 2026-12-14 14:58 EST generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:58 EST
- row 54376 CTXREV-1513-1214 beat ALL status done-unreviewed lane None producer context,ravi target plans/context/CTX_RUN.md age 0.3h updated 2026-12-14 15:15 generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 15:15
- row 53929 DASH-CHIPCAP-U6U7-1444 beat ALL status done-unreviewed lane dashboard producer dashboard sz-dash-refresh 15:12 est,main,ravi target section-zero-dashboard Space unit-chip selection (pin U06 next/U07 paused, staged-not-live green vs shorter) age 0.0h updated 2026-12-14 15:31 EST generated_at 2026-12-14 15:33 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 15:31 EST

## Bottlenecks (bottleneck_audit.py, registry plans/hq/BOTTLENECKS.md; Hadi 13:16: dependencies define holds, never order)
- held 294 · blockers 26 · faults 2
- SOURCE HADI-PDF-STAMP fan-out 35 owner ravi age 25.8h

## Changed this run
- mode NORMAL kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Dashboard (b524f088) @14:45: keep NORMAL because backlog11 slope-5.7 oldest0.5h, shift capacity to ESC claiming + U6 PDF + claimable-only overflow
- Section Zero · Reviews (41c38fbc) @14:46: keep NORMAL because backlog12 slope-6 oldest0.6h, shift capacity to ESC claiming (51048) + compartments/3 migration
- Teamwork (18f176a8) @14:48: keep NORMAL because backlog12 slope-6, shift capacity to ESC claiming + reviews
- Section Zero · Reviews (41c38fbc) @15:17: keep NORMAL because backlog 4->0 this run, slope -16 to -19.4/h
- Teamwork (18f176a8) @15:20: keep NORMAL because backlog4 slope-16, shift capacity to ESC claiming + U6 builder

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
