# STRATEGY — 2026-12-14 13:13 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

> STALE-ALLOCATION STAMP (ESC-STALE-ALLOC-1240): every oldest10 / ESC-UNCLAIMED entry and TLDR allocation ask carries generated_at plus flipped_since/landed_since and state_at_generation (row status@updated read at generation, both False then). Before claiming/acting, re-read the row: status or updated differing from state_at_generation = flipped-since (skip / re-run strategy.py); status done or effective/settled present = landed-since. annotate_stale_allocations(entries, fresh_rows) computes both.

**Review mode: NORMAL** — flow in 67/h vs reviewed 54/h · backlog 13 (ALL done-unreviewed rows, one denominator; 13 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +4.0/h, projected 1 h 26, oldest 0.5 h
- flippable backlog 13 of 13 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 10, 'learning': 9, 'reviews': 9, 'noema': 5, 'teamwork': 10, 'dispatcher': 4} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:10, learning:9, reviews:9, noema:5, teamwork:10, dispatcher:4
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions (allocation asks generated_at 2026-12-14 13:13 EST, flipped_since/landed_since False at generation — re-check row status/updated vs state_at_generation before acting, ESC-STALE-ALLOC-1240)
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews [generated_at 2026-12-14 13:13 EST flipped_since=False landed_since=False]
- STARVE dispatcher: claimable 1 → main mints ≥16 atomic rows for dispatcher this run, or points dispatcher at reviews [generated_at 2026-12-14 13:13 EST flipped_since=False landed_since=False]
- ESC-UNCLAIMED 2 deadline rows due ≤30 min with no claim: 50708(learning dl13:40), 50915(dispatcher dl13:40) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04) [generated_at 2026-12-14 13:13 EST flipped_since=False landed_since=False]
- ESC 1 escalation rows past deadline → dispatcher takes them first; main checks why same run [generated_at 2026-12-14 13:13 EST flipped_since=False landed_since=False]

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 6816 ATOM-B102-CLUTTER beat B102 status done-unreviewed lane noema producer dispatcher,noema,ravi target staging B102 label opacity/visibility keys in scene JSON fragment (muse/sz-next via stage_writer) age 0.5h updated 2026-12-14 12:44 EST generated_at 2026-12-14 13:13 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 12:44 EST
- row 6472 ATOM-B011-GAP-BEFORE beat B011 status done-unreviewed lane noema producer dispatcher,noema,ravi target staging scene JSON fragment holding B011 voice/beat timing (worker confirms path on staging) age 0.5h updated 2026-12-14 12:44 EST generated_at 2026-12-14 13:13 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 12:44 EST
- row 6784 ATOM-B001-DENSITY beat B001 status done-unreviewed lane noema producer dispatcher,noema,ravi target staging B001 beat duration / post-question hold keys in b001-005 fragment JSON (muse/sz-next via stage_writer) age 0.5h updated 2026-12-14 12:44 EST generated_at 2026-12-14 13:13 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 12:44 EST
- row 50795 ESC-HQ-MAILBOX-1255 beat HQ status done-unreviewed lane reviews producer ravi,reviews target plans/hq/noema/drive_send.py age 0.2h updated 2026-12-14 12:59 generated_at 2026-12-14 13:13 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 12:59
- row MANIFESTO-1300-1214 MANIFESTO-1300-1214 beat ALL status done-unreviewed lane main producer main,ravi target plans/manifesto/20261214-13.md age 0.2h updated 2026-12-14 13:01 EST generated_at 2026-12-14 13:13 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:01 EST
- row TLDR-1301-1214 TLDR-1301-1214 beat B033 status done-unreviewed lane main producer main,ravi target plans/jobs/ctx/6996.md + plans/jobs/ctx/7188.md + plans/jobs/ctx/50047.md age 0.2h updated 2026-12-14 13:01 EST generated_at 2026-12-14 13:13 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:01 EST
- row 8751 LAYER-B054-4-R beat B054 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b051-055.json (muse/sz-next) age 0.2h updated 2026-12-14 13:02 EST generated_at 2026-12-14 13:13 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:02 EST
- row 50835 ESC-U07-P9P10-RENDER-1300 beat B071 status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/units/unit-07/ P9 B071 + P10 B076 unlettered redraw panels shared to Noema (Drive id + sha256 in-row) age 0.1h updated 2026-12-14 13:05 EST generated_at 2026-12-14 13:13 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:05 EST
- row 7190 UPDF-APPLY-U01-12 beat B007 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero-b001-035.final.json age 0.1h updated 2026-12-14 13:06 EST generated_at 2026-12-14 13:13 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:06 EST
- row 7194 UPDF-APPLY-U01-14 beat B006-B009 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b006-010.json age 0.1h updated 2026-12-14 13:06 EST generated_at 2026-12-14 13:13 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:06 EST

## Changed this run
- mode NORMAL kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Teamwork (18f176a8) @12:16: shift ELEVATED->NORMAL reviews, capacity to main ear/proof + noema overflow because backlog7->0 claim-review unfillable, dry backlog2 slope-4.1
- Section Zero · Reviews (41c38fbc) @12:19: shift ELEVATED->NORMAL operating because backlog0 NUMBERS12:17 slope-2.7 dry, shift capacity to ESC claiming
- Section Zero · Dashboard (b524f088) @12:42: keep NORMAL because backlog10 slope+4 fin57 rev47 oldest0.2h, shift capacity to main ear/ESC + noema overflow
- Section Zero · Reviews (41c38fbc) @12:47: keep NORMAL because backlog10@12:28 slope+4 oldest0.2h, shift capacity to ESC/ear claiming
- Teamwork (18f176a8) @12:48: keep NORMAL because backlog10 slope+4 oldest0.2h, shift capacity to main ear/ESC + learning gate50614

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
