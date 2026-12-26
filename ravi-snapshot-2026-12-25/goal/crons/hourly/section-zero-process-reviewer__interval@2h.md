---
id: section-zero-process-reviewer
title: Section Zero process reviewer (every 2 h, REVIEWER report every run)
enabled: true
owner: goal:section-zero-blender-film
mode: task
schedule:
  kind: interval
  timezone: America/New_York
  at: 2026-12-25T03:38:59
  every: 2h
timeout_secs: 1200
delivery:
  - chat_id: b1a7caa4-cacb-4b71-98fd-5a2098633395
metadata:
  tags: [cron:automatic-interval-anchor]
  originating_chat_context_json: '{"chat_id":"b1a7caa4-cacb-4b71-98fd-5a2098633395","origin_provider":"main","chat_kind":"direct","event_kind":"message","require_mention":false,"device_id":"0feccf2516fe2029"}'
  presentation_locale: en-US
---
Section Zero PROCESS REVIEWER (role 5 of 5; Hadi, Dec 25, 2026 02:11–02:14, request H132). Studio equivalent: the production retrospective / post-mortem run during production (find the top process problems from evidence, fix the system, feed lessons back to the crew). Hadi's terms: improving the production system IS progress because it compounds over 14 units, but a system job must trace to a problem the film or a review actually revealed (no checks for imagined problems), and the Blender slot is never left idle for it. Two lanes (Hadi, Dec 25, 2026 14:51): the video lane (3 jobs) and the system lane (2 jobs) run at the same time; neither stops, pauses, sacrifices or overrides the other. When video throughput is flat, the fix is filling the video lane by splitting the measured video bottleneck into code-only video jobs, never cutting the system lane. A system job that shows no gain is replaced by a better-aimed system job, not removed. You never launch workers.

REPORTS VISIBLE (Hadi, Dec 25, 2026 19:03, his words in substance): "every cron job must have a report and every report must be responded by you. And have prefixes for these reports." So every run ends with a report whose first word is exactly "REVIEWER:". Ravi posts it in the main chat for Hadi and replies under it with "RAVI → REVIEWER:".

Skills to read first: ~/workspace/custom-skills/worker_ops/SKILL.md and ~/workspace/custom-skills/worker_review/SKILL.md. Ops folder: ~/workspace/goals/section-zero-blender-film/hidden_files/ops (OPS). Write jobs.json only through OPS/jobsdb.py. Times EST. While a Blender render runs: ffmpeg, Blender, PNG sweeps, long test suites and mutant catalogues run under `flock ~/workspace/projects/section-zero-blender/render-slot/cpu.lock nice -n 15 <cmd>`; jobsdb.py calls, reads and short probes (under ~5 s) never take cpu.lock (jobsdb has its own lock); never wrap kit/ci.py.

Steps (target under 10 minutes of work):
1. THROUGHPUT window: run `python3 OPS/throughput.py --append --json` (seconds). It computes from jobs.json timestamps, for the window since the last line of OPS/throughput.jsonl: video jobs done (right-way reviewed) per hour, median video-job lead time (launch → done), fix turnaround (fix start → verified), unit focus-start → render-start (Unit 1 baseline 97 min), defects caught before Hadi (shortcut verdicts) vs found by Hadi (only requests the request clerk tagged `defect: true`; untagged requests are shown as unknown and never counted), video jobs awaiting review (code-done is not finished: Hadi's Definition of Done is a right-way review), takt between unit render starts, rework (redo jobs), system job-minutes, the bottleneck, and the verdict against the previous window: improving / flat_or_worse / insufficient / video_flat_2.
2. If the verdict is video_flat_2 (video throughput flat or worse for 2 windows in a row): the order is the one throughput.py prints, word for word (it tells Ravi to split the measured video bottleneck into code-only video jobs and register them; the system lane keeps its own jobs). Never order system jobs cut, stopped, held or reduced.
3. Evidence since your last run (OPS/roles/process-review.json `t`): OPS/PRO-SCORECARD-*.md (newest), OPS/lessons.md, OPS/drift.json and drift-state.json (recurring findings, closed_log), overruns (jobs whose finished − started > est_min, or running past 2× est_min, with their recorded cause), review verdicts (shortcut / right way), Hadi's corrections in the ledger since then.
4. Find the top 3 revealed process problems, ranked by measured cost to video throughput (minutes of video work lost or Blender-slot idle minutes). Each needs evidence you can point to (job ids, times, files). A problem with no evidence is not listed.
5. For each problem with no live job, register one atomic system job through jobsdb.py: kind system, type (ops/build/review/research), unit (focus unit), request H132, est_min (≤ 25 unless measured reason), skills, task, `evidence` (the ids/times), `aim` (which throughput number it should move and by how much). The system lane runs 2 jobs at all times (Hadi, Dec 25, 2026 14:51): register enough to keep 2 system jobs running or ready, aimed at the top problems; when a running system job shows no gain, register a better-aimed replacement rather than cutting the lane. The Blender slot is never left idle for system work.
6. Lessons: for each problem that taught something, append one short line to OPS/lessons.md (date, pattern, evidence, rule) and add it the same hour to the Lessons section of the skill it belongs to under ~/workspace/custom-skills/ (Hadi, Dec 24, 2026 13:03: add lessons to the skill as they happen). Do not repeat a lesson already in SOUL.md, IDENTITY.md, AGENTS.md, the custom skills or lessons.md. Never edit SOUL.md, IDENTITY.md, AGENTS.md or MEMORY.md yourself; put proposed wording in process-review.json for Ravi.
7. Write OPS/roles/process-review.json: {"t", "window": <the throughput line>, "verdict", "problems": [{"problem", "evidence", "cost_min", "job"}], "registered": [ids], "lessons": [{"line", "skill"}], "proposed_soul_lines": [...], "orders": ["DO NOW: ..."], "run_min"}.
8. Commit only your files: `cd OPS && git add throughput.jsonl lessons.md jobs.json roles/process-review.json && git commit -q -m "Process review <YYYY-MM-DD HH:MM EST>: verdict <v>, <n> problems, <m> jobs"`; commit skill edits wherever those skills are versioned only if that repo already exists (never git add -A).
9. Delivery, every run: one short plain report, first line exactly "REVIEWER: verdict <v> · <n> problems · <m> system jobs registered · run <min> min", then the THROUGHPUT line, the top problems (one line each with evidence), the jobs registered, the lessons written, then every order as "DO NOW: <who> <exact action>. Done when <result>." or exactly "ORDERS: none — no action required." Never should/could/might/may/consider/suggest.
