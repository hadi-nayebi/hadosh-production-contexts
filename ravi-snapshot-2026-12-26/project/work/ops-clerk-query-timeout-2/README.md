# OPS-CLERK-QUERY-TIMEOUT-2 — redo

Must-fix (REV-OPS-CLERK-QUERY-TIMEOUT): the documented primary
CTE-join query timed out on the day-wide window at review while the
header claimed it fast on both windows. A clerk catching up after a
stall presents exactly that window.

Fix: the measured-fast two-query IN form is now the documented
primary in the chat_scan.py header (events alone, then messages
WHERE event_seq IN the same filtered subquery, merged by event_seq);
the header claim now says join forms timed out under load and the
IN form was fast on short and day-wide windows. No cron body, no
convert() change; diff vs chat_scan.py.before is header only.

Evidence beside this file: probe.py/probe.log (known-bad first:
CTE-join header, flat-join header, lowercase-join plant and
CTE-name-in-comment alias plant all refused by name; new header
clean; PROBE PASS), timings.log (both windows re-measured this run:
day n 200 totlen 51837 lo 13790 hi 14961; short n 67 totlen 14542;
join+IN hybrid timed out; CTE-join aggregate passed this run --
join forms are load-dependent, IN was fast every time),
census.log (80 ops py files, only chat_scan.py names the tables;
source 1 judged 1 named_unjudged 0 difference 0 count_outside 0),
test.log (44 PASS, 0 FAIL).

Named limits: single-run timings through the db tool, not a
benchmark suite; timeouts are load-dependent, so a join passing
once proves nothing -- that is why the primary is the form fast in
every measurement. Probe check() is string-shape over the documented
query region; a join spelled with newlines between JOIN and the
table name would pass the regex -- no live header does that
(census above), consumer is the clerk reading the header as
written, disposition dropped with this reason. LIMIT 200 cap
semantics unchanged from round 1 (archive disposition stands).
