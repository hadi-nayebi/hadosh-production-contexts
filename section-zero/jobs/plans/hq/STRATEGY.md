# STRATEGY — 2026-12-14 15:01 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

> STALE-ALLOCATION STAMP (ESC-STALE-ALLOC-1240): every oldest10 / ESC-UNCLAIMED entry and TLDR allocation ask carries generated_at plus flipped_since/landed_since and state_at_generation (row status@updated read at generation, both False then). Before claiming/acting, re-read the row: status or updated differing from state_at_generation = flipped-since (skip / re-run strategy.py); status done or effective/settled present = landed-since. annotate_stale_allocations(entries, fresh_rows) computes both.

**Review mode: NORMAL** — flow in 58/h vs reviewed 47/h · backlog 11 (ALL done-unreviewed rows, one denominator; 11 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -4.9/h, projected 1 h 22, oldest 0.3 h
- flippable backlog 11 of 11 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 6, 'learning': 8, 'reviews': 10, 'noema': 8, 'teamwork': 9, 'dispatcher': 9} → review lanes ['reviews', 'teamwork', 'dispatcher', 'learning', 'noema', 'context']
- review-eligible per lane (producer excluded, L-710): context:6, learning:8, reviews:10, noema:8, teamwork:9, dispatcher:9
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions (allocation asks generated_at 2026-12-14 15:01 EST, flipped_since/landed_since False at generation — re-check row status/updated vs state_at_generation before acting, ESC-STALE-ALLOC-1240)
- FLOOD noema: claimable 73 > 2 h of work → no new noema rows; dispatcher overflow takes oldest [generated_at 2026-12-14 15:01 EST flipped_since=False landed_since=False]
- LOAD 4.67× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds [generated_at 2026-12-14 15:01 EST flipped_since=False landed_since=False]
- ESC-UNCLAIMED 3 deadline rows due ≤30 min with no claim: 53329(reviews dl15:30), 53609(context dl15:30), 53649(context dl15:30) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04) [generated_at 2026-12-14 15:01 EST flipped_since=False landed_since=False]
- ESC-FROZEN-PROOF 1 frozen/not-released rows due ≤30 min: 2400(context dl15:30) → main owes proof/release decision by dl; do NOT claim the row (GATE-ESC-FROZEN-PROOF-1213) [generated_at 2026-12-14 15:01 EST flipped_since=False landed_since=False]
- ESC 1 escalation rows past deadline → dispatcher takes them first; main checks why same run [generated_at 2026-12-14 15:01 EST flipped_since=False landed_since=False]
- UNCLASSIFIED-GATE UNNAMED:parked 1 rows → classify in BOTTLENECKS.md (rows 32764) [generated_at 2026-12-14 15:01 EST flipped_since=False landed_since=False]
- SOURCE-GATE HADI-PDF-STAMP fan-out 35 owner ravi age 25.2h → push to Hadi (80%/99%) [generated_at 2026-12-14 15:01 EST flipped_since=False landed_since=False]

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 53569 ESC-AUD-PACE-B047-1430 beat B047 status done-unreviewed lane dispatcher producer dispatcher,ravi target work/ag46314-live/system/scenes/assets/audio/voice/placeholder-ravi/B047_ravi.wav age 0.3h updated 2026-12-14 14:44 EST generated_at 2026-12-14 15:01 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:44 EST
- row 52727 C3-ONSET-DRIFT beat B053.1 status done-unreviewed lane learning producer learning,ravi target plans/context/visual_audio_block.py (word-table generator) + plans/context/compartments.config.json samples expect_checks age 0.2h updated 2026-12-14 14:48 EST generated_at 2026-12-14 15:01 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:48 EST
- row 52607 GATE-COMM-SUPERSEDE-CLOSE-1414 beat ALL status done-unreviewed lane learning producer learning,teamwork target plans/context/comm_audit.py age 0.2h updated 2026-12-14 14:49 EST generated_at 2026-12-14 15:01 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:49 EST
- row 50454 REF-RECOUNT-U09-1243 beat U09 status done-unreviewed lane context producer context,ravi,ravi-ctxrev ctxrev-1443-1214 target plans/context/units/unit-09/REF.md age 0.2h updated 2026-12-14 14:49 EST generated_at 2026-12-14 15:01 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:49 EST
- row 50494 REF-RECOUNT-U10-1243 beat U10 status done-unreviewed lane context producer context,ravi,ravi-ctxrev ctxrev-1443-1214 target plans/context/units/unit-10/REF.md age 0.2h updated 2026-12-14 14:49 EST generated_at 2026-12-14 15:01 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:49 EST
- row 50534 REF-RECOUNT-U12-1243 beat U12 status done-unreviewed lane context producer context,ravi,ravi-ctxrev ctxrev-1443-1214 target plans/context/units/unit-12/REF.md age 0.2h updated 2026-12-14 14:49 EST generated_at 2026-12-14 15:01 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:49 EST
- row 53969 CTXREV-1443-1214 beat ALL status done-unreviewed lane None producer context,ravi target plans/context/CTX_RUN.md age 0.2h updated 2026-12-14 14:49 EST generated_at 2026-12-14 15:01 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:49 EST
- row 54176 TLDR-1442-1214 beat ALL status done-unreviewed lane None producer main,ravi target plans/hq/NUMBERS.json age 0.2h updated 2026-12-14 14:50 generated_at 2026-12-14 15:01 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:50
- row 46882 FILM-U02-B020-B021-DIFF-P24-P26 beat B020-B021 status done-unreviewed lane noema producer noema,noema-execute exec1451-1214 target plans/context/units/unit-02/VERIFY.md age 0.1h updated 2026-12-14 14:54 EST generated_at 2026-12-14 15:01 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:54 EST
- row 51048 VC-SKEL-U05 beat B049 status done-unreviewed lane noema producer noema,noema-forward fwd1453-1214 target plans/context/compartments/unit-05.json age 0.1h updated 2026-12-14 14:55 EST generated_at 2026-12-14 15:01 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 14:55 EST

## Bottlenecks (bottleneck_audit.py, registry plans/hq/BOTTLENECKS.md; Hadi 13:16: dependencies define holds, never order)
- held 294 · blockers 26 · faults 1
- SOURCE HADI-PDF-STAMP fan-out 35 owner ravi age 25.2h

## Changed this run
- mode NORMAL kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Reviews (41c38fbc) @14:18: keep NORMAL because backlog15@14:12 slope-4 oldest0.7h, shift capacity to ESC claiming + claimable-only overflow + U6 PDF (next approval in story order)
- Teamwork (18f176a8) @14:22: keep NORMAL because backlog15 slope-4 oldest0.7h, shift capacity to reviews + U6 continuity
- Dashboard (b524f088) @14:45: keep NORMAL because backlog11 slope-5.7 oldest0.5h, shift capacity to ESC claiming + U6 PDF + claimable-only overflow
- Section Zero · Reviews (41c38fbc) @14:46: keep NORMAL because backlog12 slope-6 oldest0.6h, shift capacity to ESC claiming (51048) + compartments/3 migration
- Teamwork (18f176a8) @14:48: keep NORMAL because backlog12 slope-6, shift capacity to ESC claiming + reviews

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
