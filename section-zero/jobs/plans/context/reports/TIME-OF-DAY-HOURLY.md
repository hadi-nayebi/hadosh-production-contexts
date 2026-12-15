## TIME-OF-DAY-HOURLY (Hadi 2026-12-14 19:39 EST)
Hadi: "include a times of day report regularly to tell me what you're spending your time on… similar reports to that" (the 18:06 time audit).
- hq/time_audit.py: --append LABEL history mode (appends compact block to TIME_LEDGER.md history section + TIME_LEDGER_HISTORY.jsonl; full-rewrite mode now preserves the history section); 3 thread keyword sets widened (void/scene layer/background/lens → compartments; side chat/prefix/supervisor/dispatcher → supervise; times of day/minimal → reporting). --selftest PASS.
- hq/time_of_day.py (new): anchor-sql / sql --seq S --page N (db-tool SELECTs, seq floor needed for 3 s db limit, 100 rows/page) / report (last hour + day blocks, prints manifesto ⏱ section). E2E tested 19:46 with real db pages.
- sz-manifesto-hourly cron: ⏱ TIME OF DAY step added (cron_view verified; diff = one inserted paragraph; schedule/delivery/timeout unchanged).
- Ledger run 19:42: since 18:00 and day 08:00→19:42 appended.
consumer-check: python3 hq/time_audit.py --selftest
SELFTEST PASS: 8 planted turns, categories + hourly % + plan deltas + spiral threads + worker minutes asserted
