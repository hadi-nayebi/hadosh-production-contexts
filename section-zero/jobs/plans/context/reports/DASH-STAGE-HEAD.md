# DASH-STAGE-HEAD — producer report (row 5778, 2026-12-13 08:18 EST)

## STATS
- Files changed: plans/context/stage_writer.py (local-only `--head-check` + `head_check` in `--status`), plans/jobs/ctx/5778.md, this report. json_writes=0, scene-JSON edits=0, GitHub calls=0.
- Planted stale exit 3 (mismatch), planted fresh exit 0 (match), planted no-local-head exit 3 (mismatch_note names missing head), real local exit 0 (match, lag_minutes 0.0).

## CLAIMS
- `stage_writer.py --head-check` compares stage LOG last BATCH sha with the sz-next head already on disk (state.json `head`, head_time = state.json mtime; caller may pass --head/--head-source/--head-time from a local mirror); never calls GitHub; mismatch_note names both SHAs + signed lag minutes.
- Planted stale (LOG 06ed8e6 @2026-12-12 00:33:00 EST vs head 800e545000000000000000000000000000000000 @00:03:00 EST): result mismatch, lag -30.0 min, exit 3.
- Planted fresh (LOG 274dfba @2026-12-13 08:03:31 EST vs head 274dfba723230d97361a90cde9c47aa6cca49e3c): result match, lag_minutes 0.0, mismatch_note null, exit 0.
- Real local 2026-12-13 08:18 EST: LOG last batch 274dfba @08:03:31 == state.json head 274dfba723230d97361a90cde9c47aa6cca49e3c (source ~/workspace/goals/section-zero-polish-through-language-space/hidden_files/stage/state.json, mtime 2026-12-13 08:03:31 EST), lag 0.0 min, exit 0; --status queue 0.
