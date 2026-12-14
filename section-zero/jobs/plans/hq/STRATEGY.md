# STRATEGY — 2026-12-14 14:45 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

> STALE-ALLOCATION STAMP (ESC-STALE-ALLOC-1240): every oldest10 / ESC-UNCLAIMED entry and TLDR allocation ask carries generated_at plus flipped_since/landed_since and state_at_generation (row status@updated read at generation, both False then). Before claiming/acting, re-read the row: status or updated differing from state_at_generation = flipped-since (skip / re-run strategy.py); status done or effective/settled present = landed-since. annotate_stale_allocations(entries, fresh_rows) computes both.

**Review mode: NORMAL** — flow in 53/h vs reviewed 43/h · backlog 10 (ALL done-unreviewed rows, one denominator; 10 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -9.1/h, projected 1 h 20, oldest 0.3 h
- flippable backlog 10 of 10 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 10, 'learning': 10, 'reviews': 8, 'noema': 9, 'teamwork': 10, 'dispatcher': 6} → review lanes ['context', 'learning', 'teamwork', 'noema', 'reviews', 'dispatcher']
- review-eligible per lane (producer excluded, L-710): context:10, learning:10, reviews:8, noema:9, teamwork:10, dispatcher:6
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions (allocation asks generated_at 2026-12-14 14:45 EST, flipped_since/landed_since False at generation — re-check row status/updated vs state_at_generation before acting, ESC-STALE-ALLOC-1240)
- STARVE teamwork: claimable 1 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews [generated_at 2026-12-14 14:45 EST flipped_since=False landed_since=False]
- FLOOD noema: claimable 80 > 2 h of work → no new noema rows; dispatcher overflow takes oldest [generated_at 2026-12-14 14:45 EST flipped_since=False landed_since=False]
- LOAD 5.35× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds [generated_at 2026-12-14 14:45 EST flipped_since=False landed_since=False]
- ESC-UNCLAIMED 2 deadline rows due ≤30 min with no claim: 51048(noema dl14:50), 52560(teamwork dl15:15) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04) [generated_at 2026-12-14 14:45 EST flipped_since=False landed_since=False]
- ESC 1 escalation rows past deadline → dispatcher takes them first; main checks why same run [generated_at 2026-12-14 14:45 EST flipped_since=False landed_since=False]
- SOURCE-GATE HADI-PDF-STAMP fan-out 35 owner ravi age 25.0h → push to Hadi (80%/99%) [generated_at 2026-12-14 14:45 EST flipped_since=False landed_since=False]

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 51525 VC-CHOREO-U05 beat B049 status done-unreviewed lane noema producer noema,noema-forward fwd1403-1214 14:16 est target plans/context/compartments/unit-05.json age 0.3h updated 2026-12-14 14:26 EST generated_at 2026-12-14 14:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:26 EST
- row 53409 STORY-ORDER-1415 beat B057 status done-unreviewed lane reviews producer ravi,reviews target plans/hq/LANES.md age 0.3h updated 2026-12-14 14:26 EST generated_at 2026-12-14 14:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:26 EST
- row 52433 DASH-STAGED-SHORTER-1354 beat ALL status done-unreviewed lane dispatcher producer dispatcher target section-zero/muse-polish/system/scenes/section-zero-b001-035.final.json (muse/sz-next root duration) age 0.1h updated 2026-12-14 14:37 EST generated_at 2026-12-14 14:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:37 EST
- row 49593 ESC-CUE-LIVE-1150 beat B016 status done-unreviewed lane main producer main,ravi target muse/sz-next root cue table section-zero/muse-polish/system/scenes/section-zero-b001-035.final.json (blob 862fbfcd) -> live muse/section-zero-polish, proof in plans/context/reports/REVIEW-B016-B021-SYNC-V99.md age 0.1h updated 2026-12-14 14:37 EST generated_at 2026-12-14 14:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:37 EST
- row 53809 TLDR-1427-1214 beat ALL status done-unreviewed lane None producer main,ravi target plans/hq/NUMBERS.json age 0.1h updated 2026-12-14 14:37 generated_at 2026-12-14 14:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:37
- row 53489 ESC-AUD-PACE-B042-1430 beat B042 status done-unreviewed lane dispatcher producer dispatcher,ravi target work/ag46314-live/system/scenes/assets/audio/voice/placeholder-ravi/B042_ravi.wav age 0.1h updated 2026-12-14 14:39 EST generated_at 2026-12-14 14:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:39 EST
- row 53529 ESC-AUD-PACE-B043-1430 beat B043 status done-unreviewed lane dispatcher producer dispatcher,ravi target work/ag46314-live/system/scenes/assets/audio/voice/placeholder-ravi/B043_ravi.wav age 0.1h updated 2026-12-14 14:42 EST generated_at 2026-12-14 14:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:42 EST
- row 53849 U06-HADI-1426 beat B057 status done-unreviewed lane reviews producer ravi,reviews target plans/context/units/unit-06/SLOT_OPTIONS_collage.pdf age 0.1h updated 2026-12-14 14:42 EST generated_at 2026-12-14 14:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:42 EST
- row 53889 DASH-V162-LABELS-1444 beat ALL status done-unreviewed lane dashboard producer dashboard,main,ravi target hidden_files/dashboard/collect.py v162 labels + plans/hq/LESSONS.md Dashboard rows L-814..L-820 age 0.0h updated 2026-12-14 14:43 generated_at 2026-12-14 14:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:43
- row 53569 ESC-AUD-PACE-B047-1430 beat B047 status done-unreviewed lane dispatcher producer dispatcher,ravi target work/ag46314-live/system/scenes/assets/audio/voice/placeholder-ravi/B047_ravi.wav age 0.0h updated 2026-12-14 14:44 EST generated_at 2026-12-14 14:45 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:44 EST

## Bottlenecks (bottleneck_audit.py, registry plans/hq/BOTTLENECKS.md; Hadi 13:16: dependencies define holds, never order)
- held 293 · blockers 25 · faults 0
- SOURCE HADI-PDF-STAMP fan-out 35 owner ravi age 25.0h

## Changed this run
- mode NORMAL kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Reviews (41c38fbc) @13:47: keep NORMAL because backlog17 oldest0.5h slope+14 fin72 rev55, shift capacity to ESC claiming + teamwork-to-reviews
- Teamwork (18f176a8) @13:52: shift NORMAL->ELEVATED because backlog17 slope+14 fin72 rev55
- Dashboard (b524f088) @13:56: keep NORMAL because backlog15@13:50 slope+3.2 oldest0.5h fin61 rev46, shift capacity to ESC/PDF-stamp not reviews
- Section Zero · Reviews (41c38fbc) @14:18: keep NORMAL because backlog15@14:12 slope-4 oldest0.7h, shift capacity to ESC claiming + claimable-only overflow + U6 PDF (next approval in story order)
- Teamwork (18f176a8) @14:22: keep NORMAL because backlog15 slope-4 oldest0.7h, shift capacity to reviews + U6 continuity
- Dashboard (b524f088) @14:45: keep NORMAL because backlog11 slope-5.7 oldest0.5h, shift capacity to ESC claiming + U6 PDF + claimable-only overflow

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
