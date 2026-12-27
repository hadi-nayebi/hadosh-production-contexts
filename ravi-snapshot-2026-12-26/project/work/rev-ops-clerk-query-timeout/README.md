# REV-OPS-CLERK-QUERY-TIMEOUT — verdict: shortcut

## Critical list covered
- Real product judged live (muse.db, 3000 ms statement limit):
  - Old flat join, SINCE 2026-12-26T12:36 EST: statement timeout now
    (builder measured row_count 56 earlier; load-dependent). Cause
    confirmed live.
  - New CTE-join form, same window: ok, n 63, totlen 13946,
    lo 18865 hi 19165 (grown from builder n 56/hi 19133 as chat grew).
  - Independent IN-subquery shape, same window: identical
    n 63, totlen 13946, lo 18865 hi 19165 — same rows.
  - Events CTE alone, day window SINCE 2026-12-26T00:00: ok n 200.
  - IN-subquery form, day window: ok n 200 fast.
  - CTE-join form, day window: statement timeout, twice in a row.
- Probe re-run: old header 3 problems, new header clean, PROBE PASS.
  test_chat_scan.py 44 PASS 0 FAIL re-run.
- Census (census.py/log): 80 ops py files scanned, only chat_scan.py
  names runtime.events or joins runtime.messages; source 1 judged 1
  named_unjudged 0 difference 0 count_outside 0.
- Diff vs chat_scan.py.before: header query + comment only; no cron
  body, no convert() change.

## MUST-FIX (c: feeds the clerk, the consumer of the header)
The documented primary query (CTE then JOIN runtime.messages) times
out on the day-wide window live now (2/2), while the header claims
"the CTE form returns the same rows fast on both" and the named limit
says no live input reaches the fallback today. A clerk catching up
after a stall presents exactly that window. The IN-subquery form the
header keeps as fallback is measured fast on both windows with
identical rows. Redo scope, exactly: make the measured-fast form the
documented primary query (or another form measured fast on short AND
day windows), correct the header claim, update probe.py to guard the
new shape, re-measure both windows in timings.log. Short-window
behaviour and same-rows are already proven; do not redo those.

## Archive
1. probe.py check() is string-shape: unseen plants (CTE name in a
   comment + flat join under alias ev; lowercase join) pass clean.
   Live header judged directly above; disposition lesson.
2. LIMIT 200 moved before the join changes cap semantics (200 events
   vs 200 joined rows); clerk advances last_scanned to newest
   returned row, so a message event past the cap is rescanned next
   run, never skipped. Disposition dropped with this reason.
