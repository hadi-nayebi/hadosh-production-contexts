# STRATEGY — 2026-12-14 14:32 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

> STALE-ALLOCATION STAMP (ESC-STALE-ALLOC-1240): every oldest10 / ESC-UNCLAIMED entry and TLDR allocation ask carries generated_at plus flipped_since/landed_since and state_at_generation (row status@updated read at generation, both False then). Before claiming/acting, re-read the row: status or updated differing from state_at_generation = flipped-since (skip / re-run strategy.py); status done or effective/settled present = landed-since. annotate_stale_allocations(entries, fresh_rows) computes both.

**Review mode: NORMAL** — flow in 44/h vs reviewed 33/h · backlog 11 (ALL done-unreviewed rows, one denominator; 11 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -5.7/h, projected 1 h 22, oldest 0.5 h
- flippable backlog 11 of 11 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 6, 'learning': 8, 'reviews': 8, 'noema': 7, 'teamwork': 9, 'dispatcher': 8} → review lanes ['teamwork', 'learning', 'reviews', 'dispatcher', 'noema', 'context']
- review-eligible per lane (producer excluded, L-710): context:6, learning:8, reviews:8, noema:7, teamwork:9, dispatcher:8
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions (allocation asks generated_at 2026-12-14 14:32 EST, flipped_since/landed_since False at generation — re-check row status/updated vs state_at_generation before acting, ESC-STALE-ALLOC-1240)
- STARVE teamwork: claimable 1 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews [generated_at 2026-12-14 14:32 EST flipped_since=False landed_since=False]
- FLOOD noema: claimable 82 > 2 h of work → no new noema rows; dispatcher overflow takes oldest [generated_at 2026-12-14 14:32 EST flipped_since=False landed_since=False]
- LOAD 4.01× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds [generated_at 2026-12-14 14:32 EST flipped_since=False landed_since=False]
- ESC-UNCLAIMED 5 deadline rows due ≤30 min with no claim: FROZEN-B041-B048(main dl14:30), 51048(noema dl14:50), 53489(dispatcher dl15:00), 53529(dispatcher dl15:00), 53569(dispatcher dl15:00) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04) [generated_at 2026-12-14 14:32 EST flipped_since=False landed_since=False]
- ESC 2 escalation rows past deadline → dispatcher takes them first; main checks why same run [generated_at 2026-12-14 14:32 EST flipped_since=False landed_since=False]
- SOURCE-GATE HADI-PDF-STAMP fan-out 35 owner ravi age 24.8h → push to Hadi (80%/99%) [generated_at 2026-12-14 14:32 EST flipped_since=False landed_since=False]

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row None LEARN-1343-1214 beat ALL status done-unreviewed lane learning producer learning target plans/hq/LESSONS.md age 0.5h updated 2026-12-14 14:01 EST generated_at 2026-12-14 14:32 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:01 EST
- row MANIFESTO-1400-1214 MANIFESTO-1400-1214 beat ALL status done-unreviewed lane main producer main,ravi target plans/manifesto/20261214-14.md age 0.4h updated 2026-12-14 14:06 EST generated_at 2026-12-14 14:32 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:06 EST
- row 50334 REF-RECOUNT-U06-1243 beat U06 status done-unreviewed lane context producer context target plans/context/units/unit-06/REF.md age 0.2h updated 2026-12-14 14:22 EST generated_at 2026-12-14 14:32 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:22 EST
- row 50374 REF-RECOUNT-U07-1243 beat U07 status done-unreviewed lane context producer context target plans/context/units/unit-07/REF.md age 0.2h updated 2026-12-14 14:22 EST generated_at 2026-12-14 14:32 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:22 EST
- row 50414 REF-RECOUNT-U08-1243 beat U08 status done-unreviewed lane context producer context target plans/context/units/unit-08/REF.md age 0.2h updated 2026-12-14 14:22 EST generated_at 2026-12-14 14:32 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:22 EST
- row 51260 VC-SKEL-U04 beat B037 status done-unreviewed lane noema producer noema,noema-execute exec1421-1214 target plans/context/compartments/unit-04.json age 0.1h updated 2026-12-14 14:26 EST generated_at 2026-12-14 14:32 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:26 EST
- row 51313 VC-CHOREO-U01 beat B001 status done-unreviewed lane noema producer noema,noema-forward fwd1423-1214 target plans/context/compartments/unit-01.json age 0.1h updated 2026-12-14 14:26 EST generated_at 2026-12-14 14:32 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:26 EST
- row 51525 VC-CHOREO-U05 beat B049 status done-unreviewed lane noema producer noema,noema-forward fwd1403-1214 14:16 est target plans/context/compartments/unit-05.json age 0.1h updated 2026-12-14 14:26 EST generated_at 2026-12-14 14:32 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:26 EST
- row 51645 VC-PLAYER-MAP beat B049 status done-unreviewed lane learning producer learning,ravi target system/compiler/v2/player.js (generic loader only: compartments/3 unit includes, pointer kinds word/take/open/voice_end/ref, unit background, video music) + plans/context/scene_load.js test age 0.1h updated 2026-12-14 14:26 EST generated_at 2026-12-14 14:32 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:26 EST
- row 53409 STORY-ORDER-1415 beat B057 status done-unreviewed lane reviews producer ravi,reviews target plans/hq/LANES.md age 0.1h updated 2026-12-14 14:26 EST generated_at 2026-12-14 14:32 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:26 EST

## Bottlenecks (bottleneck_audit.py, registry plans/hq/BOTTLENECKS.md; Hadi 13:16: dependencies define holds, never order)
- held 291 · blockers 19 · faults 0
- SOURCE HADI-PDF-STAMP fan-out 35 owner ravi age 24.8h

## Changed this run
- mode NORMAL kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Reviews (41c38fbc) @13:47: keep NORMAL because backlog17 oldest0.5h slope+14 fin72 rev55, shift capacity to ESC claiming + teamwork-to-reviews
- Teamwork (18f176a8) @13:52: shift NORMAL->ELEVATED because backlog17 slope+14 fin72 rev55
- Dashboard (b524f088) @13:56: keep NORMAL because backlog15@13:50 slope+3.2 oldest0.5h fin61 rev46, shift capacity to ESC/PDF-stamp not reviews
- Section Zero · Reviews (41c38fbc) @14:18: keep NORMAL because backlog15@14:12 slope-4 oldest0.7h, shift capacity to ESC claiming + claimable-only overflow + U6 PDF (next approval in story order)
- Teamwork (18f176a8) @14:22: keep NORMAL because backlog15 slope-4 oldest0.7h, shift capacity to reviews + U6 continuity

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
