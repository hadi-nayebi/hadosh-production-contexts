# STRATEGY — 2026-12-14 17:45 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

> STALE-ALLOCATION STAMP (ESC-STALE-ALLOC-1240): every oldest10 / ESC-UNCLAIMED entry and TLDR allocation ask carries generated_at plus flipped_since/landed_since and state_at_generation (row status@updated read at generation, both False then). Before claiming/acting, re-read the row: status or updated differing from state_at_generation = flipped-since (skip / re-run strategy.py); status done or effective/settled present = landed-since. annotate_stale_allocations(entries, fresh_rows) computes both.

**Review mode: NORMAL** — flow in 37/h vs reviewed 27/h · backlog 10 (ALL done-unreviewed rows, one denominator; 10 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +9.0/h, projected 1 h 20, oldest 0.4 h
- flippable backlog 10 of 10 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 4, 'learning': 5, 'reviews': 5, 'noema': 5, 'teamwork': 5, 'dispatcher': 1} → review lanes ['learning', 'reviews', 'noema', 'teamwork', 'context', 'dispatcher']
- review-eligible per lane (producer excluded, L-710): context:4, learning:5, reviews:5, noema:5, teamwork:5, dispatcher:1
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions (allocation asks generated_at 2026-12-14 17:45 EST, flipped_since/landed_since False at generation — re-check row status/updated vs state_at_generation before acting, ESC-STALE-ALLOC-1240)
- STARVE context: claimable 1 → main mints ≥6 atomic rows for context this run, or points context at reviews [generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False]
- STARVE learning: claimable 0 → main mints ≥4 atomic rows for learning this run, or points learning at reviews [generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False]
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews [generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False]
- FLOOD noema: claimable 66 > 2 h of work → no new noema rows; dispatcher overflow takes oldest [generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False]
- LOAD 5.23× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds [generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False]
- ESC-UNCLAIMED 20 deadline rows due ≤30 min with no claim: 55444(dispatcher dl17:45), 55564(dispatcher dl17:45), 55651(learning dl17:53), 37757(noema dl18:00), 37797(noema dl18:00), 37877(noema dl18:00), 37917(noema dl18:00), 37957(noema dl18:00), 39691(dispatcher dl18:00), 41611(noema dl18:00) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04) [generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False]
- ESC 1 escalation rows past deadline → dispatcher takes them first; main checks why same run [generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False]
- SOURCE-GATE HADI-PDF-STAMP fan-out 36 owner ravi age 28.0h → push to Hadi (80%/99%) [generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD PLAN-READY fan-out 10 age 4.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:20955 fan-out 3 age 4.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3601 fan-out 5 age 4.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3373 fan-out 3 age 4.4h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3379 fan-out 3 age 4.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3607 fan-out 3 age 4.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3391 fan-out 2 age 4.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:21595 fan-out 2 age 4.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3608 fan-out 2 age 4.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD PICTURE-NODES fan-out 2 age 4.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3421 fan-out 1 age 4.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3609 fan-out 1 age 4.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:51965 fan-out 1 age 4.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:37837 fan-out 1 age 3.1h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False]

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 53128 C3-MIGRATE-U11 beat B095 status done-unreviewed lane dispatcher producer dispatcher,ravi target work/c3-staging/system/scenes/section-zero/unit-11.json (staging via stage_writer; rel system/scenes/section-zero/unit-11.json) age 0.4h updated 2026-12-14 17:19 EST generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 17:19 EST
- row 55190 DASH-NOEMA-OVERFLOW-1632 beat ALL status done-unreviewed lane teamwork producer teamwork target plans/hq/NOEMA_NEXT.md age 0.4h updated 2026-12-14 17:19 EST generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 17:19 EST
- row 56138 UPDF-U06-V5-GEOMVERIFY-1713 beat B057 status done-unreviewed lane None producer context,ravi target plans/context/units/unit-06/GEOMETRY_VERIFY_v5.md age 0.4h updated 2026-12-14 17:21 EST generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 17:21 EST
- row 55698 CTX-JOBLIST-REGEN-1653 beat ALL status done-unreviewed lane context producer context,ravi-ctxrev ctxrev-1713-1214 target plans/CTX_JOBLIST.md age 0.4h updated 2026-12-14 17:21 EST generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 17:21 EST
- row 55237 DASH-REF-JOBLIST-1632 beat ALL status done-unreviewed lane context producer context,ravi-ctxrev ctxrev-1713-1214 target plans/CTX_JOBLIST.md age 0.4h updated 2026-12-14 17:21 EST generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 17:21 EST
- row 53169 C3-MIGRATE-U12 beat B099 status done-unreviewed lane dispatcher producer dispatcher,ravi target work/c3-staging/system/scenes/section-zero/unit-12.json (staging via stage_writer; rel system/scenes/section-zero/unit-12.json) age 0.3h updated 2026-12-14 17:25 EST generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 17:25 EST
- row 53209 C3-MIGRATE-U13 beat B103 status done-unreviewed lane dispatcher producer dispatcher,ravi target work/c3-staging/system/scenes/section-zero/unit-13.json (staging via stage_writer; rel system/scenes/section-zero/unit-13.json) age 0.3h updated 2026-12-14 17:28 EST generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 17:28 EST
- row 53249 C3-MIGRATE-U14 beat B106 status done-unreviewed lane dispatcher producer dispatcher,ravi target work/c3-staging/system/scenes/section-zero/unit-14.json (staging via stage_writer; rel system/scenes/section-zero/unit-14.json) age 0.3h updated 2026-12-14 17:30 EST generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 17:30 EST
- row 52647 C3-MIGRATE-U01 beat B001 status done-unreviewed lane dispatcher producer dispatcher,ravi target work/c3-staging/system/scenes/section-zero/unit-01.json (staging via stage_writer; rel system/scenes/section-zero/unit-01.json) age 0.2h updated 2026-12-14 17:33 EST generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 17:33 EST
- row 55858 TAKEOVER-COUNT-CODE-1700 beat ALL status done-unreviewed lane learning producer learning,learning-1713-worker,ravi target plans/context/noema_next.py age 0.0h updated 2026-12-14 17:44 EST generated_at 2026-12-14 17:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 17:44 EST

## Bottlenecks (bottleneck_audit.py, registry plans/hq/BOTTLENECKS.md; Hadi 13:16: dependencies define holds, never order)
- held 297 · blockers 24 · faults 0
- SOURCE HADI-PDF-STAMP fan-out 36 owner ravi age 28.0h

## Changed this run
- mode NORMAL kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Reviews (41c38fbc) @16:47: keep NORMAL because backlog0 oldest0 slope-1.7, shift to ESC claiming C3-MIGRATE+55103
- Teamwork (18f176a8) @16:53: keep NORMAL because backlog0 slope-1.7 oldest0, shift idle context/learning/reviews capacity to noema/dispatcher overflow + U6 PDF
- Teamwork (18f176a8) @17:21: keep NORMAL because backlog7@17:17 oldest0.2h, shift starved context/learning/teamwork capacity to noema overflow + addressee acks
- Section Zero · Reviews (41c38fbc) @17:22: keep NORMAL but shift dispatcher to ESC claiming + C3 root because backlog rose 4->11 slope +19.4/h
- Dashboard (b524f088) @17:41: shift operating NORMAL→ELEVATED because backlog10 slope+15.4/h fin40>rev30 projected25.4, capacity to reviews + ESC claiming

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
