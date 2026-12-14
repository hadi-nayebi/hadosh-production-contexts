# STRATEGY — 2026-12-14 04:34 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: ELEVATED** — flow in 71/h vs reviewed 54/h · backlog 17 (ALL done-unreviewed rows, one denominator; 17 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -10.0/h, projected 1 h 34, oldest 0.4 h
- flippable backlog 17 of 17 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 2 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 9, 'learning': 16, 'reviews': 17, 'noema': 16, 'teamwork': 17, 'dispatcher': 3} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:9, learning:16, reviews:17, noema:16, teamwork:17, dispatcher:3
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions
- STARVE teamwork: claimable 1 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- FLOOD context: claimable 37 > 2 h of work → no new context rows; dispatcher overflow takes oldest
- FLOOD noema: claimable 248 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- ESC-UNCLAIMED 24 deadline rows due ≤30 min with no claim: 35321(dispatcher dl04:15), 20308(noema dl04:40), 19273(main dl04:45), 30352(main dl04:45), 33985(main dl04:45), 31642(noema dl04:50), 18859(noema dl04:50), 40051(noema dl04:55), 35997(context dl05:00), 36037(context dl05:00) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 38077 ESC-B099-VALIDATORS-0400 beat B099 status done-unreviewed lane dispatcher producer dispatcher,ravi target live unit-12 compartment B099 manifest (validators) age 0.4h updated 2026-12-14 04:10 EST
- row 38117 ESC-FM-MERGE-0400 beat ALL status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/jobguard.py + plans/context/tests/test_stamp_loss.py age 0.4h updated 2026-12-14 04:12 EST
- row 38157 ESC-MUSIC-REANCHOR-0400 beat B066 status done-unreviewed lane dispatcher producer dispatcher,ravi target music anchor (beat-ID anchored) + unit-07 B066 pause values age 0.4h updated 2026-12-14 04:12 EST
- row 38197 ESC-U04-VALIDATOR-0400 beat B036 status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/reports/SKEL-U03-AUDIO.md (U04 slice) age 0.4h updated 2026-12-14 04:12 EST
- row 36757 ANCHOR-U04-P9 beat B041 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B041.md age 0.3h updated 2026-12-14 04:18 EST
- row 37677 AUDIO-U04-LOCKED-WORDS beat B036,B038,B044 status done-unreviewed lane dispatcher producer dispatcher,ravi target system/scenes/section-zero/b036-040.json + b040-045.json (muse/sz-next) via stage_writer.py age 0.3h updated 2026-12-14 04:18 EST
- row 36797 ANCHOR-U04-P10 beat B042 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B042.md age 0.3h updated 2026-12-14 04:19 EST
- row 35877 ESC-U04-SHARED-0350 beat ALL status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/shared/approved_units/unit-04.pdf + MANIFEST.md + plans/shared/CHANGELOG.md age 0.2h updated 2026-12-14 04:21 EST
- row 36837 ANCHOR-U04-P11 beat B043 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B043.md age 0.2h updated 2026-12-14 04:21 EST
- row 39771 G4-APPLY-0420 beat B001 status done-unreviewed lane main producer main,ravi target plans/shared/REVIEWS/GEMINI_V4_ITEMS.md age 0.2h updated 2026-12-14 04:21

## Changed this run
- mode ELEVATED kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Dashboard (b524f088) @03:41: keep ELEVATED operating (SURGE label is step-up only) because backlog30 below SURGE bands but pending_review 32->37 in 5m, fin107/h > rev77/h slope+11.7/h
- Section Zero · Dashboard (b524f088) @03:41: keep ELEVATED operating (SURGE label is step-up only) because backlog30 below SURGE bands but pending_review 32->37 in 5m, fin107/h > rev77/h slope+11.7/h
- Section Zero · Dashboard (b524f088) @03:41: keep ELEVATED operating (SURGE label step-up only) because backlog30 below SURGE bands but pending37 fin107>rev77 slope+11.7
- Section Zero · Dashboard (b524f088) @03:41: summary: keep ELEVATED operating (SURGE label step-up only) because backlog30 below SURGE bands but pending_review37 fin107/h>rev77/h slope+11.7/h. evidence: backlog30 proj60 oldest0.5h STRATEGY.json03:34 (bands >90/>120/>4h); pending37 sna
- Section Zero · Reviews (41c38fbc) @03:45: keep SURGE because backlog39 fin112/h>rev73/h slope+21.3/h
- Teamwork (18f176a8) @03:46: keep SURGE because backlog39 slope+21.3/h finished112>reviewed73 (HISTORY 03:43)
- Section Zero · Reviews (41c38fbc) @04:17: keep ELEVATED because backlog29 dry oldest1.1h finished>reviewed
- Teamwork (18f176a8) @04:18: keep ELEVATED because backlog25 finished74/h > reviewed54/h slope-27.1/h (NUMBERS.json 04:14), shift capacity reviews+ESC/alarm-close

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
