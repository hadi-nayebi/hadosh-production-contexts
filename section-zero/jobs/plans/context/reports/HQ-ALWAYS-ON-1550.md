# 54776 HQ-ALWAYS-ON-1550 producer report
## STATS
- files changed: hq/noema/drive_send.py (legacy_get cached by Drive modifiedTime; do_pull keeps drive_last_good.json), hq/noema/pull_hq.sh (flock single puller, reuse union <480 s with 0 Drive calls, --force), plans/hq/CORE_RULES.md (HQ-ALWAYS-ON), plans/hq/inbox_noema/README.md, plans/hq/inbox_ravi/README.md, jobs/ctx/54776.md.
- before: every pull re-downloaded 3.6 MB legacy HQ.json; 7 Ravi crons pulled (ctx-loop 5 min, liaison 10, TLDR 15, converge/teamwork/manifesto/dash).
## CLAIMS
- drive_send.py --selftest: selftest OK.
- forced pull 13.4 s then 8.6 s (legacy cached), union 2314 (legacy 2259 + mailbox 55), tail n-1575/r-627/r-628.
- immediate re-pull: "reuse drive_fresh.json age 1s (<480s), 0 Drive calls".
- r-629 sent to Noema via drive_send, readback ok, union 2315.
- liaison cron sz-noema-liaison body updated: fallback inbox read, hadi-discussion step 1b, transport complaints = Ravi fault (3e).
