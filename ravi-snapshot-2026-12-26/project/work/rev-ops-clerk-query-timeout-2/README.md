# REV-OPS-CLERK-QUERY-TIMEOUT-2 verdict: right way

No must-fix. Critical list covered:

- Real product judged live (muse.db, statement_timeout_ms 3000):
  day window query 1 events ok n 200 lo 13790 hi 14961; query 2
  messages IN ok n 200 totlen 51837 lo 13790 hi 14961 — identical
  to builder timings.log. Short window since 12:36 EST IN ok
  n 69 totlen 14846 lo 18865 hi 19209 (grew from builder n 67
  with the live chat; same shape). Primary fast both windows,
  same rows day window.
- Probe re-run PASS (CTE-join, flat-join, lowercase-join, alias
  plants refused by name; live header clean).
- test_chat_scan.py re-run under cpulock: 44 PASS, 0 FAIL.
- Census re-derived (census.py/census.log): 80 ops py files, only
  chat_scan.py names runtime.events/messages; source 1 judged 1
  named_unjudged 0 difference 0 count_outside 0.
- Diff vs chat_scan.py.before: header only, no cron body, no
  convert() change. Header claim corrected (join forms timed out
  under load; IN fast short and day-wide).

Unseen plants (mine): newline-join refused by name (regex \s+
covers newline; builder named limit was pessimistic, safe
direction). Comma-join plant (FROM runtime.events,
runtime.messages) passes probe clean — archive, dropped: probe
is string-shape, live header clean by census, consumer clerk
reads header as written, a/b/c absent.

Archive: 1 row appended, archive_report.py --check rc 0.
