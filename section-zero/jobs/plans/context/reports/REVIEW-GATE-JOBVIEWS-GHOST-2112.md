# REVIEW GATE-JOBVIEWS-GHOST-2112 (row 62075) — CTXREV-2143-1214
effective: yes · verified_ok 5 · verified_wrong 0 · playbook_defects 1
1. OK jobviews.py:142 _newer_verdict + :153 lost_stats, wired into regen refusal path :225.
2. OK reviewer ran jobviews.selftest(): GATE-JOBVIEWS-GHOST-2112 PASS exit 0.
3. OK planted: ghost newer-verdict superseded; GONE-1 (no file) and SAME-1 (same verdict) still lost/refused; good case neither.
4. OK live STATS.csv 2461 lines = 2460 rows, DASH-GHOST-1731 count 0 (superseded dropped, not refused).
5. OK plans/CTX_JOBLIST.md:7069 "| 56352 | ALL | FIX | done 19:59 EST DASH-GHOST-1731 |"; 56352 fm effective yes rev1958 with empty review: block = root cause as claimed.
playbook fix: producer writes context/reports/<JOB>.md before done-unreviewed — missing here, counted 1.
