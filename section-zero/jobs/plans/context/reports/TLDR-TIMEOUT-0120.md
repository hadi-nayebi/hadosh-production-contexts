# TLDR-TIMEOUT-0120 — TLDR cron timeout + completeness.py bound (Ravi main 01:20)

consumer: time python3 plans/context/completeness.py
consumer-check: time python3 plans/context/completeness.py -> bare run 33.6s cold walk-cache / 58.2s warm at load 9.28 (user CPU ~20s), exit 0, numbers identical to pre-fix: plan_ready 113/216 all-files, 94/195 canonical, gaps_open 82, overall 55.2. Pre-fix: 120.2s at load 2.8; >300s (killed) inside the 22:57 TLDR run.

## What was wrong
- sz-tldr-5min run scheduled 22:57 EST hit its 5000s cap; no TLDR posted since 22:54.
- completeness.py bare run profiled 191.7s (cProfile, under load): hub.build() re-scored all 216 beats in-process via score_beat (89.5s cumulative); open_gap_lines ran twice per beat (detail + needed_gaps) = 432 calls, 44,576 closed_ok regex passes (55s); PNG draw 25.8s; tree walks (_basenames over context 2.1G etc., _job_images over jobs 9G) ~14s. Under TLDR-run load this exceeded 5 min and was killed.

## What changed
1. Cron sz-tldr-5min: timeout_secs 5000 → 7500 (1.5x), body/schedule/delivery untouched (cron_update timeout only, read back: schedule interval@15m America/New_York, delivery main chat, next run 01:27 EST). Body verified intact: 🧭 strategy step, orch-audit adoption (step c + orch-audit-missing), 🔢 numbers_gate PASS-before-delivery, jobflow collector (jobflow_runs/spawns.sql → jobflow_save_db.py → jobflow.py) + trend_gate.py --built, 🪞 own-mistakes line (report shape 1c + step f). Nothing missing; chart worker's 23:16 edit preserved all of it.
2. plans/context/completeness.py (semantics identical, numbers unchanged):
   - open_gap_lines memoized by content hash (detail+needed_gaps+hub rescore share one pass).
   - detail() cached by (path, mtime_ns, size): hub.build()'s score_beat reuses main's results in-process.
   - _basenames/_job_images walks cached 15 min in /tmp/completeness_walk_cache.json; staleness only makes _exists() miss a brand-new file (gap stays open, conservative), never a false closure.

## Check
- Next TLDR runs post (chart + voice) without timeout; completeness bare run stays <~2 min wall even at load >9.
- If a TLDR run still exceeds half its 7500s limit, its own ⏱️ step raises the limit again — steps are never dropped.
