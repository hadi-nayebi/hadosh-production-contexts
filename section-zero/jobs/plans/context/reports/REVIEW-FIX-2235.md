REVIEW-FIX-2235 (row 5571) 23:46-23:47 EST — review of FIX-2235 row 5560 (tracking row created 23:43 by FIX-ORPHAN-WORKER-2227-R; cap landed 22:45-22:54 with no row, row 5417 review effective=no). Verdict: effective=yes, 6 ok / 2 wrong, both wrongs fixed by reviewer in this job, no -R redo.
1. OK HOUR_CAP present + enforced — plans/context/pusher.py:45 `HOUR_CAP = 160`, :78-79 own calls in last hour (from REGIME_START) >= HOUR_CAP -> Stop.
2. WRONG docstring not stale — pusher.py:10-13 said "capped at 2,500 calls per rolling hour" + "one commit per job". FIXED by reviewer: :10-15 now HOUR_CAP=160, budget <=150/h, one batch commit/3-min cycle + per-job ledger; grep 2500 = 0 hits, py_compile ok.
3. OK burn criterion + measured — criterion post-reset <80 calls/6min in row 5560; gitq/LOG.md remaining 4988@22:49:43 -> 4953@22:55:34 = 35/6min, pusher own 7/160 -> 19/160; worst <=6-min window 22:48-23:46 = 38 (22:52:38->22:58:38), still <80.
4. OK quota target <=500/h ours — hidden_files/gitq/BUDGET.md FIX-2235 split pusher 150/readers 60/staging 150/crons 100; measured remaining 4737@23:46:34 = 263 used in ~58 min since 22:48:30 reset (<500/h and <600 check at 23:48), pusher own 124/160.
5. OK fixes/LOG.md entry — hidden_files/fixes/LOG.md:63 (22:54 EST) exact: batches de1df88 39 jobs/7 calls, 849a56f 35/7, queue 102->0 (gitq LOG 22:48:36 queue 102, 22:52:38 queue 0); ledger plans/jobs/ledger/20261211-224937.json = 39 entries, 225233.json = 35.
6. WRONG fixes/REVIEW.md entry — no FIX-2235 verdict row existed (mentions only in rows 1/10/12 as superseding/in-flight). FIXED by reviewer: row 33 appended, EFFECTIVE with the numbers above.
7. OK staging-writer half — dispatcher BRIEF.md:59 "## FIX-2235 STAGING WRITER" present, stage_writer.py enqueue-only, workers never call GitHub.
8. OK tracking row now exists — row 5560 id FIX-2235 (was missing per row 5417 review); report field points at FIX-ORPHAN-WORKER-2227-R report, no own FIX-2235 report (playbook_defects=1).
playbook fix: a fix that changes a cap/regime must grep its own module docstring for the old number in the same job — stale 2,500 survived the 160 cap by ~1 h and would mislead the next pusher editor.
STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
CLAIMS:
1. HOUR_CAP=160 enforced — src: plans/context/pusher.py:45,78-79.
2. Docstring was stale 2,500/one-commit-per-job, now fixed — src: plans/context/pusher.py:10-15.
3. Burn 35/6min, worst window 38 — src: hidden_files/gitq/LOG.md 22:49:43, 22:55:34, 22:52:38, 22:58:38.
4. 263 used/~58min, pusher own 124/160 — src: hidden_files/gitq/LOG.md 23:46:34; split src: hidden_files/gitq/BUDGET.md FIX-2235 section.
5. LOG entry + ledger counts exact — src: hidden_files/fixes/LOG.md:63; plans/jobs/ledger/20261211-224937.json (39), 20261211-225233.json (35).
