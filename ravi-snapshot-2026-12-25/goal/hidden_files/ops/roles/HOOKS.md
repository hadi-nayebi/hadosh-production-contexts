# Section Zero role jobs (H132, Dec 25 2026) — specs for Ravi to create

Hadi 02:11–02:13: at least 3 video + 2 system jobs at once; the dashboard split into role jobs with their own intervals (split left to Ravi). Hadi 02:14: system work continues only while THROUGHPUT shows video work getting faster.
Studio model: render wrangler (queue watch, stalled/failed jobs, utilisation), production coordinator (hot sheet + orders), QA/standards auditor (ISO 19011-style internal audit: criterion, evidence, nonconformity, corrective action, verified closure), production PA/coordinator logging notes and asks, production retrospective (process review).

All roles share `hidden_files/ops/jobs.json` (written only through jobsdb.py). Only the production coordinator messages Hadi (always with a voice note).

| Role | Kind | Interval | Runs | Writes | Wakes / messages |
|---|---|---|---|---|---|
| render wrangler | hook (script, no agent) | poll 300 s | roles/hooks/render-wrangler.sh → render_wrangler.py | hook state render-wrangler.json | wakes only on a NEW condition: stalled, slot_idle (Blender work only), slow (level shift, 2 polls), contention (last-60 >25% slower, 2 polls, names processes), drift (2 polls), finished |
| standards auditor | hook (script) | poll 1200 s | roles/hooks/standards-auditor.sh → standards_auditor.py | drift.json, drift-state.json (only writer) | wakes only on NEW findings or a finding newly recurring (repeat ×2) |
| request clerk | agent cron | every 15 min | roles/request-clerk.md | asks-ledger.md, promises.json, requests in jobs.json, chat-scan.json, roles/request-clerk-last.json | silent unless a new ask has no job (message for Ravi only) |
| production coordinator | agent cron (replaces section-zero-ops-dashboard body) | 20 min working; idle 40 by day / 80 at night (measured CADENCE-BY-RUNTIME; self-adjust only) | roles/production-coordinator.md | dashboard image, PDF, runs/, report | the only role that messages Hadi, with voice note |
| process reviewer | agent cron | every 2 h | roles/process-reviewer.md | throughput.jsonl (only appender), lessons.md, skills' Lessons, system jobs, roles/process-review.json | one message for Ravi each run |

## Hooks (create disabled → dry_run → enable)

### section-zero-render-wrangler
- script: `~/workspace/goals/section-zero-blender-film/hidden_files/ops/roles/hooks/render-wrangler.sh`
- poll interval: 300 s; owner: goal section-zero-blender-film; delivery: the main chat.
- prompt for the woken worker:
  "Render wrangler woke you (Section Zero, Hadi's film). The hook payload lists the new condition(s): stalled, slot_idle, drift or finished, with frames done, whole-run s/frame and finish range. Verify it in seconds from evidence (ls the render folder, ps for blender, python3 ~/workspace/goals/section-zero-blender-film/hidden_files/ops/renderstat.py). Then deliver one short message to Ravi with the exact order: finished → "DO NOW: Ravi run the assembly for <unit> and send Hadi the unit plus the joined film from Unit 1, with a voice note. Done when both videos are in the chat."; stalled → "DO NOW: Ravi find the measured cause of the stall (log tail, process state, memory pressure) and fix that cause, keeping done frames. Done when a new done frame lands."; slot_idle → "DO NOW: Ravi admit the next ready Blender job (render-feeding first). Done when blender runs."; drift → "DO NOW: Ravi tell Hadi the corrected finish (~<time>, estimate) with a voice note and update told_finish in promises.json. Done when the chat shows it." Do not message Hadi yourself. Report what you verified in the execute summary."

### section-zero-standards-auditor
- script: `~/workspace/goals/section-zero-blender-film/hidden_files/ops/roles/hooks/standards-auditor.sh`
- poll interval: 1200 s; owner: goal section-zero-blender-film; delivery: the main chat.
- prompt for the woken worker:
  "Standards auditor woke you (Section Zero). The payload lists findings that are new since the last poll or newly recurring (repeat ×2), each with its binding order. Read ~/workspace/goals/section-zero-blender-film/hidden_files/ops/drift.json to confirm them. Deliver one short message to Ravi: each finding in one line, then its order word for word ("DO NOW: <who> <exact action>. Done when <result>."). For a recurring finding the order is to write the cause and the corrective action into jobs.json. Do not message Hadi yourself and do not rerun drift_check with --commit. Report what you verified in the execute summary."

Dry-run proof (Dec 25 ~02:33 EST, real runtime file, HATCH_HOOK_DRY_RUN=1): render-wrangler 3.4 s wall, silent ("no new condition"), no state written; standards-auditor 1.7 s wall, wake (WIP and LEDGER findings new because no state yet), no state written.

## Crons

### section-zero-request-clerk
- schedule: interval every 15m, timezone America/New_York; mode task; owner goal:section-zero-blender-film; timeout 600 s; delivery: main chat (b1a7caa4-cacb-4b71-98fd-5a2098633395).
- body: `roles/request-clerk.md`.

### section-zero-ops-dashboard (production coordinator)
- update the existing job: schedule stays interval every 20m (REV-ROLES defect 8: no change without measurement or Hadi's yes), title "Section Zero production coordinator (20 min while working, 40/80 min while idle; interval set by run time)", same delivery, timeout 1200 s.
- body: `roles/production-coordinator.md` (the old body with every Hadi rule text kept, the ROLE SPLIT section added, steps 3/4b reading role outputs, step 8 also reading process-review.json, step 10 with the headline, render range, WIP/Ready, MIX and THROUGHPUT lines and the doubled ";;" removed).

### section-zero-process-reviewer
- schedule: interval every 2h, timezone America/New_York; mode task; owner goal:section-zero-blender-film; timeout 1200 s; delivery: main chat.
- body: `roles/process-reviewer.md`.

`section-zero-daily-review` (21:30) is unchanged.

## Order of switch-over
1. Create both hooks disabled, run dry_run on each, then enable.
2. Create request clerk and process reviewer crons.
3. Update the dashboard cron to the coordinator body (interval stays 20 min). Steps 2 and 3 go TOGETHER for the request clerk: creating the clerk while the old body still scans chat makes two writers of asks-ledger.md last_scanned (REV-ROLES GO/NO-GO).
Until step 3 the old 20-min body still runs drift_check without --commit (read-only on drift-state.json), so nothing conflicts in between.

## State locations (REV-ROLES defect 11)
- render wrangler: its own state in `$HATCH_HOOK_STATE_DIR/render-wrangler.json` (Muse hook contract).
- standards auditor: deliberately keeps its state in `ops/drift-state.json` (not `$HATCH_HOOK_STATE_DIR`), because the coordinator and drift_check read that file; it is the ONLY writer, and `--dry` (set by HATCH_HOOK_DRY_RUN=1) blocks every write, so dry runs leave it untouched (md5 proven equal before/after).
- render target: one file, `roles/render-target.json`, read by renderstat; constraint_panel, drift_check and the wrangler import `renderstat.TARGET`. For Unit 2 change only that file.
