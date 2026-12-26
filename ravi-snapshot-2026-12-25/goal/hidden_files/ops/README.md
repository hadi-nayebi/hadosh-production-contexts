# Ops dashboard (Section Zero)

The picture Hadi sees every 15 minutes: `~/workspace/goals/section-zero-blender-film/files/dashboard/latest.png`.
Timestamped copies are in `snapshots/`. Everything else in this folder is working state.

## Files
- `plan.json`: task blocks. Fields: id, title (short and plain), phase, type (research|review|build|publish|ops, or a list), depends_on[], status (waiting|running|done|blocked), worker, started_at/finished_at (epoch s), est_minutes, units[] (e.g. ["U2"], used to spot two renders of the same unit), render_frames, question (true if the block answers a question from Hadi), note.
- `workers.json`: one entry per worker: id (first 8 chars), name, type, status, task, blocks[], last_activity_age_s, started_at.
- `history.jsonl`: one sample per run, written by `collect.py`.
- `diagnosis.json`: the rules that fired on the last render.

## Every 15-minute run
1. **Workers.** Call `subagent_list` with scope `descendants`. Rewrite `workers.json`: every running agent becomes a worker with a type, a short task, its blocks and `last_activity_age_s`. Finished workers stay listed with status `done` and `finished_at` set.
2. **Plan.** Update `plan.json` from evidence: finished worker reports, output files and logs (for example `cut14-build/logs/status*`, `unit2-ravi-v1/logs/`). Set status, started_at and finished_at, and add new blocks for new work. Change only the blocks the evidence covers.
3. **Collect.** `python3 ~/workspace/goals/section-zero-blender-film/hidden_files/ops/collect.py`, which takes about 5 seconds.
4. **Render.** `python3 ~/workspace/goals/section-zero-blender-film/hidden_files/ops/dashboard.py`, or add `--width 1600` for a larger image. It takes about 10 seconds and prints the diagnosis.
5. **Look.** Open `latest.png` and confirm it renders cleanly.
6. **Act.** Work through every "Now" line in the diagnosis: merge renders of the same unit into one pass, queue extra renders, start no new render while memory is over budget, start a ready block when the CPU is idle, check a quiet or overdue worker, and add a review block before any publish. Act only within work Hadi has already authorised. Then record what changed in the block notes.
7. **Report.** Send Hadi the image with one or two plain sentences, plus a voice note, but only when something changed or a "Now" line fired. Stay quiet when nothing changed.

## Rules in `diagnosis`
| Fires when | Change |
|---|---|
| Two running build blocks share a unit | Merge them into one render pass |
| 2 or more Blender/ffmpeg processes on 1.5 cores | Run one render at a time and queue the rest |
| Memory at 90% or more of 6 GB | Start no new render |
| CPU under 60% while a waiting block has all its dependencies done | Start that block |
| Running block takes more than 1.5× its estimate | Check it, then split or re-estimate |
| Worker quiet for more than 20 minutes | Check its log |
| Publish block has a build upstream but no review | Add a review block |
| `question` block has no research upstream or worker | Assign a research worker |
| 2 or more builds running with no review worker | Line up a reviewer |

## Notes
- CPU % uses busy time in `/proc/stat` against the 1.5-core budget. The VM shows 4 CPUs, so the figure can go above 100%, which means work is waiting. `cpu_pressure` is the kernel's "some" CPU stall figure averaged over 10 seconds.
- Memory is MemTotal minus MemAvailable, measured against 6 GiB.
- Dyslexia-friendly style: Noto Sans at 15 px or larger (headline 34 px), cream background, dark text, short lines, left aligned. Colour always comes with a word or shape: status has a word next to each bar, and each type has a shape plus a word.

## Gap discovery / work debt (added Dec 23, 2026, Hadi's request 00:49 EST)

`asks-ledger.md` holds one row per thing Hadi asked for: `| # | Asked (EST) | Ask | Status | Evidence / owner |`.
Status is one of `done`, `running`, `scheduled`, `waiting-on-Hadi`, `DEBT` (asked, not done, nothing running or scheduled).

Every scheduled run, before drawing:
1. Read Hadi's messages in the main chat since `last_scanned`; add a row for each new ask.
2. Recheck every open row from evidence (worker reports, files, cron list). A row with no running worker, no scheduled job and no delivery becomes `DEBT`.
3. Update `last_scanned` / `last_report`.

`dashboard.py` parses the table and draws the **Work debt** panel right under the headline: the count of DEBT asks (red box) or "Work debt: none" (green box), a stacked bar of counts per status, and every row that isn't done as one line (status word + colour + shape, the ask, the owner). DEBT rows are red and listed first. Any DEBT row also fires a diagnosis: "Now: launch a worker for <ask>". The report to Hadi then names the debt and the worker launched for it.

## Colours (Dec 23, 2026, Hadi 01:10)
Shared style lives in `dashstyle.py` (used by `dashboard.py`, `daily.py`, `performance.py`, `rebuild_past.py`).
- **Colour = job/worker type** everywhere (colour-blind-safe): research purple ●, review vermillion ◆, build blue ■, publish green ▲, ops grey ⬢. Two-type blocks get split stripes.
- **Status = fill pattern + word**, never colour alone: done = solid + "✓ done"; running = solid up to now, then light + striped; waiting = dashed outline; blocked = red crosshatch + thick red outline + "✕ blocked".
- Headline pills: CPU blue, memory orange (orange-red + "over" when ≥100%), renders grey (orange-red + "too many" when >1), debt green/red. A strip shows every block in order, type-coloured.
- Problem box: Now red, Soon amber, Note grey; the box takes the worst colour.
- Resources: CPU blue circles, memory orange squares, over-budget area tinted orange-red, unused CPU light grey; renders >1 tinted orange-red.

## Data kept for later (day views, rebuilds, performance)
- Every `dashboard.py` run also writes `runs/run-YYYYMMDD-HHMM.json`: full plan, workers.json, parsed asks ledger (+ last_scanned), diagnosis, latest history sample, snapshot filename.
- `history.jsonl` stays the resource time series.
- **Block times:** each run must set `started_at` / `finished_at` when a block's status changes, from evidence (log/output file mtimes, worker report or agent spawn/complete times in `agent.subagent_spawns`), with `started_src` / `finished_src` and `*_approx: true` when inferred. If the run sets nothing, `dashboard.py` stamps the run time and marks it approx. `backfill_times.py` did the one-off backfill on Dec 23 01:20.
- `daily.py [YYYY-MM-DD]` → `files/dashboard/daily-YYYY-MM-DD.png`: blocks, workers, CPU/memory/renders across the day, work debt over time, the day's lessons, and a performance summary.
- `performance.py [YYYY-MM-DD]` → `files/dashboard/performance-YYYY-MM-DD.png` + `perf/performance-YYYY-MM-DD.csv`: per block type, worker, planned vs actual minutes, wait before start; per type totals/medians; render share of the CPU budget; worst overruns.
- `rebuild_past.py` redraws every old snapshot in the current style into `snapshots-v2/` (originals kept). `build_pdf.py` uses the v2 page when it exists.

## History in git
This folder is a local git repo (started Dec 23 01:13 EST; `voice/` ignored). Each scheduled run commits after updating its files; never amend, rebase or force.
- Past state at time t: `git log --format='%H %ct' -- plan.json`, then `git show <sha>:plan.json` (same for `workers.json`, `asks-ledger.md`, `history.jsonl`). `history_src.py` wraps this (`file_at`, `json_at`, `commits`).
- Source order for any past time: git (main source after 01:13) → `runs/*.json` → reconstruction from block/worker evidence times (approx).

## Phone-size dashboard + last-10 PDF (Hadi, Dec 23 22:14)
- dashboard.py draws one phone screen (asserted max 1080x2400): open blocks + last 2 h, running/recent workers, open asks capped, newest lesson; older done work collapses to one count line. `--full` draws the old tall layout. rebuild_past.py still calls the full layout.
- build_pdf.py: all-dashboards.pdf = last 10, newest first, page 1 LATEST (tall pre-redesign dashboards show their top screen). Older dashboards go to files/dashboard/archive/dashboards-YYYY-MM-DD.pdf, split into phone-screen pages, rebuilt only when the day set changes. Encoded pages cached in pdf-cache/ (git-ignored). Snapshots untouched.

## Decomposition panel (added Dec 23, 2026, Hadi 22:59)

Hadi asked whether the 15-minute report analyses task decomposition quality. It did not: it counted blocks, estimates vs actuals, debt and 2x overruns. `critpath.py` now computes six metrics from evidence (`critical-path.json` names the delivery Hadi is waiting for, its blocks in order, real inputs `needs`, ordering-only waits `after`, and evidence files whose birth = start and mtime = finish; `history.jsonl` samples; `workers.json`; deliverable files). Ravi updates `critical-path.json` when he defines the next delivery, and appends a `deliveries` entry when a unit reaches Hadi. Window: since the last dashboard run (`critpath.py --since-request` = whole window; `--at "YYYY-MM-DD HH:MM"` replays with later evidence hidden).

| # | Metric | Rule -> order |
|---|---|---|
| 1 | Critical path: blocks in order, running one, minutes a ready path block sat idle with no path block running | Ready path block not running and nothing on the path running -> DO NOW start it |
| 1b | Granularity: one plan block covering 2+ delivery units | Running past 30 min with no named steps -> DO NOW split it, each step own estimate + done-when |
| 2 | Render slot: % of window rendering (slot log + samples), minutes non-render work held the slot while a render was ready, worst ready-render wait | Ready render behind non-render slot work -> DO NOW run it next; diagnosis outside the slot |
| 3 | Gates: blocks waiting, how long, real input vs ordering only | Real inputs done, wait is ordering only, nothing running -> DO NOW start it |
| 4 | Rework: deliverable files per unit, unit renders this window, blocks attempted 2+ times | Attempt 3+ not done -> DO NOW stop and record the cause before the next attempt |
| 5 | Minutes since a finished unit reached Hadi; finished files not sent | Finished unit unsent >15 min -> DO NOW send it with the joined film from Unit 1 once review passes |
| 6 | Side work: worker-minutes off the path vs on it | Path idle while side work runs -> DO NOW give the slot to the path first |

Proof (known-bad case, Dec 23): `critpath.py --since-request` flags the Unit 4 range render ready 21:33, started 22:39, waited 66 min (60 behind U5 bake/check work in the slot, 6 slot empty); replay `--at "2026-12-23 22:00"` already orders "run U4r next in the slot". Plan block M51 was split into M51a-M51i the same night.

## Standards drift, comprehensive gaps, cadence by run time (DASH-V2, Hadi Dec 25 01:56, H130)
- `drift_check.py`: 18 rules (VOICE, FOCUS, WIP, MIN3, HYGIENE, VERDICT, UNSURE, RENDERDEPS, OVERRUN, CONSTRAINT, DAILIES, ESTIMATE, PROMISE, LEDGER, VOCAB, CONTRA, MIX, REDOCHAIN, STALEFOCUS), seconds, writes `drift.json`; `dashboard.py` runs it, adds each finding to the orders and draws the "Standards drift" strip under the Constraint strip.
- `test_drift.py`: one known-good and one known-bad case per rule plus a live smoke run; must print ALL PASS before any rule change ships. A new rule without both cases fails the test.
- `chat_scan.py`: turns the run's main-chat `db` rows (query in its header) into `chat-scan.json` (replies, voice notes, Hadi messages).
- `promises.json`: Ravi's promises/estimates to Hadi; `drift-state.json`: baseline of pre-existing unsure verdicts.
- Cadence: interval = max(15, round-up-5(median scheduled→delivered / 0.55)); 20 min working, 40/80 idle (Dec 25 02:08).

## Role jobs, shared render numbers, WIP, recurrence, MIX, THROUGHPUT (Dec 25 2026; SYS-DASH-SPLIT, DASH-FIX-RATE-WIP, DASH-FIX-ESTIMATE-RECUR)
- Five role jobs share jobs.json; specs, schedules and hook prompts in `roles/HOOKS.md`. Hooks: `roles/hooks/render-wrangler.sh` (300 s), `roles/hooks/standards-auditor.sh` (1200 s). Crons: `roles/request-clerk.md` (15 min), `roles/production-coordinator.md` (30 min working, 60/120 idle; only role that messages Hadi), `roles/process-reviewer.md` (2 h).
- `renderstat.py` is the one source of render numbers for every panel and rule: done frame = assemble_u1 test (>1000 B, PIL verify + full decode, 1280x720; decode cache `render-frames-cache.json` keyed by path/size/mtime); s/frame = whole-run mean excluding pauses (gap >5x median), range = 10-90th pct of 60-frame windows; finish ESTIMATE with lo-hi. A cold cache decodes every frame (~0.6 s/frame); warm runs take ~1-3 s.
- `focus.wip_jobs`: WIP = running + code-done + started waiting_blender_admission, in focus. `focus.ready_jobs`: scheduled, in focus, deps finished (shown apart). Backlog never counted.
- `focus.job_kind`: explicit `kind` wins; else DASH/SYS/KIT/... ids and pure ops jobs = system, unit work = video. Open jobs backfilled Dec 25 02:33.
- drift_check: ESTIMATE ordered only after 2 consecutive runs >15 min off (streak in drift-state.json `estimate_off`); every finding keyed rule+subject (`finding_key`), repeat count across consecutive runs, repeat ×2 → order becomes "write cause + corrective action into jobs.json", closed only when absent on the next run (`closed_log`). Only `standards_auditor.py` / `drift_check.py --commit` advance drift-state.json. New rule `r_mix`: ≥3 video + ≥2 system running; blocked video chain → note "no real video job available" (no order); THROUGHPUT cut_system → cut to one system job.
- `throughput.py`: video jobs/hour, median lead time, fix turnaround, focus→render per unit (U1 baseline 97 min), defects before Hadi vs by Hadi, rework, system job-minutes; verdict vs previous window; video_flat_2 after 2 flat windows orders more code-only VIDEO jobs at the bottleneck — never a system cut (Hadi 14:51 Dec 25, two lanes; SYS-LANES-NO-CUT, roles/test_lanes.py). Process reviewer appends `throughput.jsonl`; coordinator only reports.
- Proofs: `python3 roles/test_roles.py` (43 cases), plus test_drift.py (18 rules, 36 cases + SYS-FOCUS-ADVANCE enumeration table: focus.unit naming a locked unit or blender_slot_order naming a non-running job as running fires one STALEFOCUS finding, silent on the live register), test_constraint.py (21), test_redo_chain.py (SYS-REDO-CHAIN-CAP: 3rd shortcut on one id base stops the chain; drift REDOCHAIN + jobsdb registration refusal until `rescope_decision` recorded; redo_chain.py is the one predicate).
