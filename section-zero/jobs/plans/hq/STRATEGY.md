# STRATEGY — 2026-12-14 14:55 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

> STALE-ALLOCATION STAMP (ESC-STALE-ALLOC-1240): every oldest10 / ESC-UNCLAIMED entry and TLDR allocation ask carries generated_at plus flipped_since/landed_since and state_at_generation (row status@updated read at generation, both False then). Before claiming/acting, re-read the row: status or updated differing from state_at_generation = flipped-since (skip / re-run strategy.py); status done or effective/settled present = landed-since. annotate_stale_allocations(entries, fresh_rows) computes both.

**Review mode: NORMAL** — flow in 59/h vs reviewed 47/h · backlog 12 (ALL done-unreviewed rows, one denominator; 12 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -4.2/h, projected 1 h 24, oldest 0.3 h
- flippable backlog 12 of 12 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 8, 'learning': 10, 'reviews': 12, 'noema': 12, 'teamwork': 10, 'dispatcher': 9} → review lanes ['reviews', 'noema', 'learning', 'teamwork', 'dispatcher', 'context']
- review-eligible per lane (producer excluded, L-710): context:8, learning:10, reviews:12, noema:12, teamwork:10, dispatcher:9
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions (allocation asks generated_at 2026-12-14 14:55 EST, flipped_since/landed_since False at generation — re-check row status/updated vs state_at_generation before acting, ESC-STALE-ALLOC-1240)
- FLOOD noema: claimable 74 > 2 h of work → no new noema rows; dispatcher overflow takes oldest [generated_at 2026-12-14 14:55 EST flipped_since=False landed_since=False]
- LOAD 4.29× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds [generated_at 2026-12-14 14:55 EST flipped_since=False landed_since=False]
- ESC 1 escalation rows past deadline → dispatcher takes them first; main checks why same run [generated_at 2026-12-14 14:55 EST flipped_since=False landed_since=False]
- SOURCE-GATE HADI-PDF-STAMP fan-out 35 owner ravi age 25.1h → push to Hadi (80%/99%) [generated_at 2026-12-14 14:55 EST flipped_since=False landed_since=False]

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 53489 ESC-AUD-PACE-B042-1430 beat B042 status done-unreviewed lane dispatcher producer dispatcher,ravi target work/ag46314-live/system/scenes/assets/audio/voice/placeholder-ravi/B042_ravi.wav age 0.3h updated 2026-12-14 14:39 EST generated_at 2026-12-14 14:55 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:39 EST
- row 53529 ESC-AUD-PACE-B043-1430 beat B043 status done-unreviewed lane dispatcher producer dispatcher,ravi target work/ag46314-live/system/scenes/assets/audio/voice/placeholder-ravi/B043_ravi.wav age 0.2h updated 2026-12-14 14:42 EST generated_at 2026-12-14 14:55 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:42 EST
- row 53889 DASH-V162-LABELS-1444 beat ALL status done-unreviewed lane dashboard producer dashboard,main,ravi target hidden_files/dashboard/collect.py v162 labels + plans/hq/LESSONS.md Dashboard rows L-814..L-820 age 0.2h updated 2026-12-14 14:43 generated_at 2026-12-14 14:55 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:43
- row 53569 ESC-AUD-PACE-B047-1430 beat B047 status done-unreviewed lane dispatcher producer dispatcher,ravi target work/ag46314-live/system/scenes/assets/audio/voice/placeholder-ravi/B047_ravi.wav age 0.2h updated 2026-12-14 14:44 EST generated_at 2026-12-14 14:55 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:44 EST
- row 52560 DASH-NOEMA-OVERFLOW-1329-R beat ALL status done-unreviewed lane teamwork producer teamwork target plans/hq/NOEMA_NEXT.md age 0.2h updated 2026-12-14 14:46 EST generated_at 2026-12-14 14:55 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:46 EST
- row 52727 C3-ONSET-DRIFT beat B053.1 status done-unreviewed lane learning producer learning,ravi target plans/context/visual_audio_block.py (word-table generator) + plans/context/compartments.config.json samples expect_checks age 0.1h updated 2026-12-14 14:48 EST generated_at 2026-12-14 14:55 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:48 EST
- row 52607 GATE-COMM-SUPERSEDE-CLOSE-1414 beat ALL status done-unreviewed lane learning producer learning,teamwork target plans/context/comm_audit.py age 0.1h updated 2026-12-14 14:49 EST generated_at 2026-12-14 14:55 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:49 EST
- row 50454 REF-RECOUNT-U09-1243 beat U09 status done-unreviewed lane context producer context,ravi,ravi-ctxrev ctxrev-1443-1214 target plans/context/units/unit-09/REF.md age 0.1h updated 2026-12-14 14:49 EST generated_at 2026-12-14 14:55 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:49 EST
- row 50494 REF-RECOUNT-U10-1243 beat U10 status done-unreviewed lane context producer context,ravi,ravi-ctxrev ctxrev-1443-1214 target plans/context/units/unit-10/REF.md age 0.1h updated 2026-12-14 14:49 EST generated_at 2026-12-14 14:55 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:49 EST
- row 50534 REF-RECOUNT-U12-1243 beat U12 status done-unreviewed lane context producer context,ravi,ravi-ctxrev ctxrev-1443-1214 target plans/context/units/unit-12/REF.md age 0.1h updated 2026-12-14 14:49 EST generated_at 2026-12-14 14:55 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:49 EST

## Bottlenecks (bottleneck_audit.py, registry plans/hq/BOTTLENECKS.md; Hadi 13:16: dependencies define holds, never order)
- held 293 · blockers 25 · faults 0
- SOURCE HADI-PDF-STAMP fan-out 35 owner ravi age 25.1h

## Changed this run
- mode NORMAL kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Dashboard (b524f088) @13:56: keep NORMAL because backlog15@13:50 slope+3.2 oldest0.5h fin61 rev46, shift capacity to ESC/PDF-stamp not reviews
- Section Zero · Reviews (41c38fbc) @14:18: keep NORMAL because backlog15@14:12 slope-4 oldest0.7h, shift capacity to ESC claiming + claimable-only overflow + U6 PDF (next approval in story order)
- Teamwork (18f176a8) @14:22: keep NORMAL because backlog15 slope-4 oldest0.7h, shift capacity to reviews + U6 continuity
- Dashboard (b524f088) @14:45: keep NORMAL because backlog11 slope-5.7 oldest0.5h, shift capacity to ESC claiming + U6 PDF + claimable-only overflow
- Section Zero · Reviews (41c38fbc) @14:46: keep NORMAL because backlog12 slope-6 oldest0.6h, shift capacity to ESC claiming (51048) + compartments/3 migration
- Teamwork (18f176a8) @14:48: keep NORMAL because backlog12 slope-6, shift capacity to ESC claiming + reviews

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
