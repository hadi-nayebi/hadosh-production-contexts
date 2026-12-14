# ESC-STRATEGY-OLDEST-2250 (row 31046) 2026-12-13 23:38 EST
strategy.py oldest_done_unreviewed() publishes oldest 10 done-unreviewed row
ids + age_h (+lane/updated), oldest-first by updated, unparseable last;
measure() feeds STRATEGY.json + NUMBERS.json oldest10; STRATEGY.md gains
'## oldest-10 done-unreviewed (lanes take top-down)' every run (n-1127).
Real run: backlog 101, oldest 2.0h, head GAPCLOSE-REV2128-1213 age 2.0h,
10 rows listed; grep -c oldest-10 STRATEGY.md = 1.
consumer-check: python3 plans/context/strategy.py --test -> STRATEGY-TEST PASS
STATS new_items=1 sourced_items=3 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. oldest-10 section with 10 ids+ages in STRATEGY.md — plans/hq/STRATEGY.md (grep oldest-10 = 1)
2. planted test PASS (12 done-unreviewed + done/pending decoys -> rows 0-9, ages 13.0..4.0h) — strategy.py --test 2026-12-13 23:38 EST
3. NUMBERS.json oldest10 len 10, head GAPCLOSE-REV2128-1213 age 2.0h — plans/hq/NUMBERS.json
