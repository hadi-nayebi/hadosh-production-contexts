# STRATEGY — 2026-12-14 17:17 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

> STALE-ALLOCATION STAMP (ESC-STALE-ALLOC-1240): every oldest10 / ESC-UNCLAIMED entry and TLDR allocation ask carries generated_at plus flipped_since/landed_since and state_at_generation (row status@updated read at generation, both False then). Before claiming/acting, re-read the row: status or updated differing from state_at_generation = flipped-since (skip / re-run strategy.py); status done or effective/settled present = landed-since. annotate_stale_allocations(entries, fresh_rows) computes both.

**Review mode: NORMAL** — flow in 33/h vs reviewed 26/h · backlog 7 (ALL done-unreviewed rows, one denominator; 7 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +13.5/h, projected 1 h 20.5, oldest 0.2 h
- flippable backlog 7 of 7 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 3, 'learning': 2, 'reviews': 3, 'noema': 3, 'teamwork': 2, 'dispatcher': 2} → review lanes ['context', 'reviews', 'noema', 'learning', 'teamwork', 'dispatcher']
- review-eligible per lane (producer excluded, L-710): context:3, learning:2, reviews:3, noema:3, teamwork:2, dispatcher:2
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions (allocation asks generated_at 2026-12-14 17:17 EST, flipped_since/landed_since False at generation — re-check row status/updated vs state_at_generation before acting, ESC-STALE-ALLOC-1240)
- STARVE context: claimable 0 → main mints ≥6 atomic rows for context this run, or points context at reviews [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- STARVE learning: claimable 0 → main mints ≥4 atomic rows for learning this run, or points learning at reviews [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- FLOOD noema: claimable 49 > 2 h of work → no new noema rows; dispatcher overflow takes oldest [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- ESC-UNCLAIMED 5 deadline rows due ≤30 min with no claim: 55190(teamwork dl17:38), 53649(dispatcher dl17:45), 55444(dispatcher dl17:45), 55564(dispatcher dl17:45), 55818(reviews dl17:45) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04) [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- ESC 1 escalation rows past deadline → dispatcher takes them first; main checks why same run [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- UNCLASSIFIED-GATE UNNAMED:parked 1 rows → classify in BOTTLENECKS.md (rows LIVE-PROMOTION) [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- ORDER-ONLY 1 held rows name no consumed input (depends_on) → release or name it (Hadi 13:16): LIVE-PROMOTION [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- SOURCE-GATE HADI-PDF-STAMP fan-out 36 owner ravi age 27.5h → push to Hadi (80%/99%) [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD PLAN-READY fan-out 10 age 3.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:20955 fan-out 3 age 3.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3601 fan-out 5 age 3.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3373 fan-out 3 age 3.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3379 fan-out 3 age 3.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3607 fan-out 3 age 3.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3391 fan-out 2 age 3.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:21595 fan-out 2 age 3.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3608 fan-out 2 age 3.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD PICTURE-NODES fan-out 2 age 4.2h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:53609 fan-out 2 age 2.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:53649 fan-out 2 age 2.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:53729 fan-out 2 age 2.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:53008 fan-out 2 age 2.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:53689 fan-out 2 age 2.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3421 fan-out 1 age 3.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3609 fan-out 1 age 3.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:51965 fan-out 1 age 3.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:37837 fan-out 1 age 2.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:53088 fan-out 1 age 2.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False]

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row MANIFESTO-1700-1214 MANIFESTO-1700-1214 beat ALL status done-unreviewed lane main producer main,ravi target plans/manifesto/20261214-17.md age 0.2h updated 2026-12-14 17:04 EST generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 17:04 EST
- row 52927 C3-MIGRATE-U06 beat B057 status done-unreviewed lane dispatcher producer dispatcher,ravi target work/c3-staging/system/scenes/section-zero/unit-06.json (staging via stage_writer; rel system/scenes/section-zero/unit-06.json) age 0.2h updated 2026-12-14 17:07 EST generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 17:07 EST
- row 52967 C3-MIGRATE-U07 beat B066 status done-unreviewed lane dispatcher producer dispatcher,ravi target work/c3-staging/system/scenes/section-zero/unit-07.json (staging via stage_writer; rel system/scenes/section-zero/unit-07.json) age 0.1h updated 2026-12-14 17:11 EST generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 17:11 EST
- row 53007 C3-MIGRATE-U08 beat B079.1 status done-unreviewed lane dispatcher producer dispatcher,ravi target work/c3-staging/system/scenes/section-zero/unit-08.json (staging via stage_writer; rel system/scenes/section-zero/unit-08.json) age 0.1h updated 2026-12-14 17:13 EST generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 17:13 EST
- row 56058 COMMS-ASYM-1712 beat - status done-unreviewed lane None producer ravi,teamwork target hq/CORE_RULES.md age 0.0h updated 2026-12-14 17:15 generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 17:15
- row 53047 C3-MIGRATE-U09 beat B083 status done-unreviewed lane dispatcher producer dispatcher,ravi target work/c3-staging/system/scenes/section-zero/unit-09.json (staging via stage_writer; rel system/scenes/section-zero/unit-09.json) age 0.0h updated 2026-12-14 17:15 EST generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 17:15 EST
- row 56018 C3-CARRY-C23-1713 beat ALL status done-unreviewed lane learning producer learning,learning-1713,ravi target plans/context/compartments/unit-05.json unit-06.json carry_in age -0.1h updated 2026-12-14 17:22 EST generated_at 2026-12-14 17:17 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 17:22 EST

## Bottlenecks (bottleneck_audit.py, registry plans/hq/BOTTLENECKS.md; Hadi 13:16: dependencies define holds, never order)
- held 297 · blockers 28 · faults 2
- SOURCE HADI-PDF-STAMP fan-out 36 owner ravi age 27.5h

## Changed this run
- mode NORMAL kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Teamwork (18f176a8) @16:18: keep NORMAL because backlog1 slope-3.6 oldest0.2h, shift capacity to ESC/stale-claim claiming + U6 builder + noema overflow
- Section Zero · Reviews (41c38fbc) @16:34: keep NORMAL because backlog3 oldest0.1h slope0, shift to ESC component claiming + U6 PDF + compartments migration
- Dashboard (b524f088) @16:45: keep NORMAL because backlog3@16:20 slope0 oldest0.1h and pending_review0 now, shift capacity to U6 ghost re-own + ESC53649 + noema overflow
- Section Zero · Reviews (41c38fbc) @16:47: keep NORMAL because backlog0 oldest0 slope-1.7, shift to ESC claiming C3-MIGRATE+55103
- Teamwork (18f176a8) @16:53: keep NORMAL because backlog0 slope-1.7 oldest0, shift idle context/learning/reviews capacity to noema/dispatcher overflow + U6 PDF

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
