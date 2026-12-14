# ESC-GH-ERRPRINT-0510 producer report (dispatcher, 2026-12-14 05:47 EST)
STATS: truncating_error_prints_before 2 truncating_error_prints_after 0; selftest_errprint_exit 0; gaps_closed 0; json_writes 0
CLAIMS: Learning local errprint fix was not landed in plans/hq/noema/gh.py at claim time (commit printed json.dumps(body)[:800], graphql() str(body)[:500]); fixed in code: error_messages()/format_error() print errors[].message + top-level message untruncated in one line, commit failure prints 'commit FAILED status=… error: <message>' and exits 1, success prints commit oid/url; planted GraphQL message past char 800 shown in full; 40291 batch landed 05:20 and exact cause named in its 05:21 REVIEW (redo 40731); different-worker review owed.
consumer-check: python3 plans/hq/noema/gh.py selftest-errprint -> ALL PASS exit0, planted line: status=200 error: Expected head oid 8f142d3f but branch moved
PASS planted GraphQL message past 800 shown in full
PASS planted line is one line, no truncated body dump
PASS REST top-level message shown
PASS no-message fallback still prints status+body
ALL PASS
