# REVIEW TEAMWORK-APPLIED-2127 (row 62752) — CTXREV-2143-1214
effective: yes · verified_ok 5 · verified_wrong 0 · playbook_defects 1
1. OK L-869 Teamwork row LESSONS.md (audit139 21:50): claim/review stamps honored, team_post create-only, inbox_ravi never written.
2. OK L-870 Teamwork row: hq_append.py only, exact-id verify once, no str(container) match.
3. OK L-871 Teamwork row: 62122+62752 single fm, no eff-no depends_on.
4. OK grep -c '^id:' = 1 on plans/jobs/ctx/62122.md and 62752.md (re-measured).
5. OK check met: all three lessons carry Teamwork Applied-by with evidence; grep 'Teamwork | applied audit139' = 4 (incl. L-872).
playbook fix: producer writes context/reports/<JOB>.md before done-unreviewed — missing here, counted 1.
