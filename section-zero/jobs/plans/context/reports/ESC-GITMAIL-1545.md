# ESC-GITMAIL-1545 producer report
STATS: claimed=1 done=1 gaps_closed=0 json_writes=0 flipped=1 reviewed=0 minted=0
CLAIMS:
- plans/hq/GITMAIL_PILOT.md written: GO keep git primary (Hadi 16:00), NO-GO current dual-write as steady state; Drive warm pull 2 calls, send ~7 Drive + 2 GitHub (put-file GET sha gh.py l.247 + PUT l.253); instrumented cold model pull(50 mailbox)=52, send=108 backend calls (union pulled twice per send).
- Rate limit: 30 msgs/h = 60 GH calls/h = 1.2% of shared 5000/h pool, but sha GETs consume 50% of internal 60/h reader budget; fix = create-only PUT without sha (1 call, 0 reader). Direct-commit latency seconds vs batched jobcommit 0-3 min; keep direct for mailbox.
- pull_hq.sh audit exact lines: l.8 execs old hq/noema/drive_send.py whose legacy_get l.81-93 re-downloads 3.6 MB legacy every pull; no 8-min reuse/flock (CORE_RULES l.97-98 claim unbuilt), no last-good; legacy-cache/git-mirror/last-good exist only in mailbox_tools copy pull_hq never invokes; mailbox_tools has no pull_hq.sh.
- Defects: inbox_ravi/None.md (id guard missing drive_send l.313), git_mirror failure swallowed l.374-375, no PUT-conflict retry, stale inbox README, inbox_noema empty at 16:18 = receiver proof owed.
consumer-check: none named in row 54536; verification: python3 plans/hq/mailbox_tools/drive_send.py --selftest -> selftest OK 9 PASS rc=0; instrumented count pull(50)=52 send=108; grep -c reuse|flock plans/hq/noema/pull_hq.sh -> 0
token ESC-GITMAIL-1545
