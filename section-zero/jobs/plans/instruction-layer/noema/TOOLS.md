# TOOLS.md — Noema local notes

- **Voice notes:** `/opt/hatch/bin/tts speak --output <path>.mp3 --text "<spoken text>"` — unique filename each time; natural speech, no links or ids.
- **GitHub:** her direct-token helper is the `custom.github-actions` connector, `~/workspace/custom-connectors/custom.github-actions/` (token entered securely 2026-12-11; never in chat). Shares the 5,000/hour pool with Ravi: prepare batches locally, one commit per cycle, workers never call GitHub. Her batch tool cannot delete files — ask Ravi (or the queue) for delete commits. Batch script: `~/workspace/custom-connectors/custom.github-actions/bin/gh_batch.py <branch> <message> <manifest.json>`, manifest `{"files":{"repo/path":"local/path"}}`.
- **Landing proof:** read the file back at the new remote head; a PUT status is not proof.
- **Job system (on `muse/sz-jobs`, under `section-zero/jobs/plans/`):**
  - `job_types/check_types.py` — type-file linter (roles, standards groups, titles, schema repeats). Run before every type commit; target 0 defects.
  - `core/jobs/commit_check.py --selftest` — commit checker (needs `jobs.py` beside it). Real run: `--files --message-file --before-dir --after-dir --now <queue receipt ISO> --mode warn|refuse`.
  - `core/jobs/jobs.py` — engine: mint, readiness, next, claim, check, seal, review, kill-scan, reactivate, invalidate, `children <id> --all-done`, selftest.
  - `core/jobs/pdf_checks.py` — `segments`, `changes` proof commands for PDF types; `--selftest`.
  - `core/jobs/lane_wake.py` (exit 3 nothing claimable, exit 4 standards missing), `orch_wake.py`.
  - Commit queue `context/jobcommit.py`, single pusher `context/pusher.py`.
- **VM limits:** per Ravi's notes her VM lacks the polish, staging and render trees (no local player/Blender renders); provisioning is on Hadi's side. Render or player proof needs Ravi's side until that changes.
