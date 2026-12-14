# GHOST-ACTIVITY-0015 (row 5674) producer report — 2026-12-14 00:25 EST

STATS: target plans/context/jobstats.py; ghost candidates checked 4 stale claimed rows; ghost_running 4; fresh claimed excluded 1 (row 5674 itself); counts-only exit 0; full run 18.7s.

CLAIMS:
- Ghost check now covers claimed+running with updated: >10m old (was running-only >5m, bare ids).
- ghost_activity lists each candidate with last-activity evidence: row-file mtime, report/target_file mtime, newest matching ledger/batch entry at/after the claim stamp, plus idle_min and verdict.
- ghost_running holds only rows with no activity in the last 10m.
- No auto-flip: re-queue pending attempts+1 with cause only after confirming the worker dead (jobs/AGENTS.md); the 3 Noema-claimed ghosts were listed, not flipped, from the dispatcher.
- Live output 00:25 EST: LAYER-B065-3-R (15753, idle 191.5m, row-file 21:13), SKEL-U03-AUDIO (18859, idle 56.6m, target report 23:28), AUDIO-U07-PAUSE (19273, idle 124.9m, ledger 20261213-222018), UPDF-FIX-U12V2 (21888, idle 23.7m, ledger 20261214-000127).

consumer-check: JOBSTATS_NO_REGEN=1 python3 context/jobstats.py | grep ^ghost -> ghost_running 4 ids above, ghost_activity with per-row evidence; --counts-only exits 0.
Check: grep ghost_activity plans/context/jobstats.py >=1
consumer-check: JOBSTATS_NO_REGEN=1 python3 plans/context/jobstats.py | grep ^ghost -> ghost_running: [LAYER-B065-3-R, SKEL-U03-AUDIO, AUDIO-U07-PAUSE, UPDF-FIX-U12V2], ghost_activity per-row evidence (15753 idle 192.1m, 18859 idle ~57m, 19273 idle ~125m, 21888 idle ~24m)
  ghost_running: ['LAYER-B065-3-R', 'SKEL-U03-AUDIO', 'AUDIO-U07-PAUSE', 'UPDF-FIX-U12V2']
  ghost_activity: 4 rows with last_activity/idle_min/verdict (15753 idle 192.1m row-file 21:13; 18859 target report 23:28; 19273 ledger 20261213-222018; 21888 ledger 20261214-000127)
