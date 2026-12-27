# OPS-CLERK-QUERY-TIMEOUT

Cause, measured (timings.log): the header query joined events to
messages before filtering/limiting. On a short window it can pass
(row_count 56 since 12:36), but on a day window it hits the statement
timeout even with LIMIT 200 — matching the live clerk timeouts at
12:49 and twice at 13:01 on short windows under load. Events alone
(n 1077) and messages by event_seq range (n 5042) are each fast; the
join shape is the fault, not either table.

Fix at source: chat_scan.py header query now filters, orders and
LIMITs events inside hatch_cte_ev before joining messages, with the
two-query fallback documented. Same rows: CTE form since 12:36 gives
n 56, totlen 13111, matching the old query's row_count 56; day window
gives n 200 fast where the old form timed out.

Probe (probe.log): old header named with 3 problems, new header clean,
PROBE PASS. test_chat_scan.py still 44 PASS, 0 FAIL.

Census: source 1 judged 1 named_unjudged 0 difference 0 — chat_scan.py
is the only ops file naming runtime.events, and its one join is now
the CTE form.

Named limits: timings are single runs through the db tool, not a
benchmark suite; the 3000 ms statement limit is the tool's envelope,
and a future much larger store could still slow the events scan —
the documented two-query fallback covers that, and no live input
reaches it today (events-only day scan returns n 1077 fast). No cron
body edited; the clerk reads the header query from chat_scan.py.
