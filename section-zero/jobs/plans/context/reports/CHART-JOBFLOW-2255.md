# CHART-JOBFLOW-2255 producer report (row 31333, 2026-12-13 23:18 EST)
STATS: new_items=5 sourced_items=6 gaps_closed=0 json_writes=0 reviews_cleared=0
CLAIMS:
1. TLDR chart now carries a JOB SYSTEM section stitched under F1-F5: hidden_files/tldr/sz-trend-20261213-2310.png is 1080x5928 (was 1080 wide, focus panels only); chart_gate.json jobflow_section=true; build 24.6 s (<60 s).
2. Collector tldr/dash/jobflow.py (mirror plans/context/tldr_dash/jobflow.py) builds hidden_files/tldr/jobflow.json in ~4.3 s; backlog_now 118 = count of rows status done-unreviewed at 23:06 (strategy.py dry run 122 at 23:03, NUMBERS.json 125 at 23:01; the chart's flow panel prints the NUMBERS.json value).
3. trend_gate.py: `--check-jobflow` refuses missing/stale (>30 min) jobflow.json or a missing series; `--built` refuses when chart_gate.json lacks jobflow_section. Measured: `python3 trend_gate.py --built` exit 0 at 23:12; empty db input to jobflow_save_db.py refused exit 1, previous file kept.
4. Cron sz-tldr-5min TREND IMAGE step updated (cron_update 23:14, schedule 15m / timeout 5000 / delivery unchanged); saved definition greps: ONE NUMBERS SOURCE 1, own mistakes 2, numbers_gate 3, orch-audit 1, JOB SYSTEM SECTION 1, trend_gate.py --built 1.
5. REQUESTS.md R-CHART-JOBFLOW 0% -> 90% (last 10% = first TLDR run posts it via the cron step).
