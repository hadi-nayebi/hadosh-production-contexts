# BRIEF-H134 — role jobs, professionalism re-score, video vs self-improvement, effectiveness
Written 2026-12-25 ~04:00 EST from records (jobs.json, throughput.jsonl, roles/, PRO-SCORECARD-20261225.md, REV-*.md, dailies.json, git log, render folder). Window: since Unit 1 focus start 00:06 EST.

## 1. Role jobs (yes — five, beside the daily review)
| Role | Kind / interval | Live since | What it actually did |
|---|---|---|---|
| Render wrangler | hook, 5 min | ~02:46 | 03:46 finish-drift wake → Hadi's finish time corrected to ~04:30. Dead-render detection added after the 03:08 VM kill (3 build+review rounds, all right way by 03:48). |
| Standards auditor | hook, 20 min | ~02:50 | Wake-ups 02:53 (ledger rows 140/145 not closed → fixed), 03:09 (Blender slot idle + WIP 9 over cap → render restarted 03:10), 03:30 (only 1 system job running). |
| Request clerk | cron, 15 min | ~02:53 | Quiet runs 03:22, 03:34, 03:47: no Hadi ask without a job, no debt; recorded the finish-time corrections. |
| Production coordinator | cron, 20 min | updated ~02:53 | Dashboards to Hadi at 03:06, 03:15, 03:36 (+03:51 snapshot). Found its own fault: Problem panel showed stale drift → fixed (DASH-PROBLEM-STALE, redo -2 in review). |
| Process reviewer | cron, 2 h | first run 03:54 | First window measured; found 3 problems (system rework loop ~86 job-min, CPU contention 73 min projected, hand-run Blender admission); registered 2 jobs; order to put RD-KIT-GRID behind Unit 2 → done 03:55. |
| Daily review | cron, 21:30 | Dec 23 | unchanged. |

Faults: the wrangler did not catch the VM kill itself (the auditor caught it as a generic idle slot); the coordinator's live cron body still says "25 min" freshness and the old single WIP cap (CRON-BODY-SYNC registered, not yet applied). Roles were first reviewed shortcut (REV-ROLES 02:35), fixed, right way 02:49.

## 2. Professionalism re-score (independent, honest)
Last independent: Unit 1 ~24→54, film ~44 (Ravi's own was 62 — that is the "60" remembered).
| Area | 02:04 (Unit 1 / film) | Now (Unit 1 / film) | Proven since | Not yet proven |
|---|---|---|---|---|
| Blender construction (pipeline TD) | 70 / 35 | 70 / 38 | Unit 2 fades kit (one view layer, `sz_fade`) right way in code | nothing built in Blender since — slot busy rendering |
| Editorial/finishing/colour/audio | 55 / 50 | 60 / 52 | music-only stem fade, loudness gate, accurate BT.601→709 — tests pass | final assembly not run yet |
| Production management (ToC+Kanban) | 50 / 50 | 55 / 55 | written Blender slot order; WIP per-stage caps live (03:51); 3+2 mix rule | WIP was over cap all night (15 at 02:26, 9 at 03:08); 17 redos in one window |
| Render management (wrangler) | 40 / 35 | 55 / 45 | CPU lock after 02:37 slowdown; dead-render detect + exact restart; finish-drift wake | 02:37 slowdown happened before any rule existed |
| Checks / CI | 65 / 50 | 68 / 52 | one command, recursive discovery, transitive freshness, fail-closed gate | no green CI run since; CI-FRESHNESS-EDGES just reviewed shortcut |
| Dashboard / coordinator + auditor | 45 / 45 | 55 / 50 | 5 roles live, output-first headline, drift auditor, stale panel found + fixed | redo still in review; cron body stale |
| **Overall** | **~54 / ~44** | **~60 / ~49** | | |

Gain is real but mostly in render watching and reporting; the film-side score barely moved because no new Blender work could run.

## 3. Video side
- Unit 1: code-complete (126/126 rows, gate all 1,356 frames). Render 1,102 / 1,356 PNGs at 03:58 (restarted 03:10 after VM kill, ~2 min lost, no frames lost). Finish ~04:25–04:30 (estimate); assembly ~10 min after.
- Shown to Hadi: letter proof 01:35, preview 1 (frames 1–156) 02:06, preview 2 (157–531, with sound) 03:03.
- Unit 2 prepared in code: inventory 26 items / 104 rows (83/100, right way), pacing/density report with one fix (P1), audio rebuilt sample-identical, fades method + kit right way, dump scripts ready, render route decided (full Cycles).
- Blocked on the Blender slot: INV-U2-DUMP, U2-BENCH, U2-GEN-BUILD, RENDER-U2 (+ RD-KIT-GRID now held behind them). Kit CI must go green first.

## 4. Self-improvement side (since 00:06)
- Jobs touched: 126 = 71 video, 55 system. Job-minutes: video 431, system 315 (42%).
- Build verdicts: video 39 right way / 3 shortcut; system 14 right way / 8 shortcut. Redo jobs: 16 video, 6 system.
- Key fixes: CPU contention (02:37), dead-render recovery chain (03:11–03:48), CI runner + discovery + freshness (02:37–03:53), per-job review verdicts / re-review (03:17), dashboard stale panel (03:37–03:55), WIP stage caps (03:51–03:55), role split (02:46–02:53).

## 5. Effectiveness verdict
- Video jobs done per clock hour: 00h 25 · 01h 13 · 02h 18 · 03h 2. Dashboard windows: 16 → 13.5 → 11.5 → 10.5 per hour. System jobs done per hour: 4 · 4 · 22 · 16.
- Why video fell: from ~03:00 every remaining video job needs the Blender slot, which the Unit 1 render holds (5 jobs waiting). That is the constraint, not lost effort — but system work filled the gap and ran a rework loop (6 of 8 system verdicts shortcut in the 01:41–03:41 window, 17 redos).
- Lead time median 6.0 min (was 6.8 → 9.6 → 8.0); defects caught before Hadi 19, found by Hadi 0.
- Saved: contention fix avoided a projected ~73 min render delay; VM-kill recovery cost ~2 min; render now ~6.9 s/frame vs 8.6 at start.
- Payoff test (Unit 2 clearly faster than Unit 1's 97 min focus→render): cannot be judged yet. Unit 2 focus began 02:04 but cannot touch Blender until the render ends, so clock time alone will exceed 97 min; it must be judged from slot-free time to render start.
- Plain verdict: effective for protecting the render and for catching defects before Hadi; not yet effective for video throughput, and system work cost too much rework. Process reviewer now gates it (SYS-REWORK-GATE).
