FIX-ORPHAN-WORKER-2227-R (row 5554) 23:43 EST — redo of FIX-ORPHAN-WORKER-2227 (row 5417, review effective=no: no kill performed, orphan self-ended 22:28; "tracked as FIX-2235" but no such row existed).
1. Orphan-worker guard rule written into goal hidden_files/dispatcher/BRIEF.md (## ORPHAN-WORKER GUARD): idle >600s on done+reviewed job -> dispatcher closes/steers within one cycle (chat-owned -> main chat closes within one TLDR cycle), slot refilled same cycle; measurable check `orphans: N idle>600s on done+reviewed, closed/steered M, oldest idle Xs`, pass N-M=0, named in LOG + TLDR.
2. Missing FIX-2235 tracking row created: row 5560 (max+1 O_EXCL, id verified in file, owner ravi, done-unreviewed): pusher cap 160/h landed (plans/context/pusher.py:45, enforced :78-79) + verify criterion post-reset burn <80/6min, measured 35/6min (gitq LOG remaining 4988@22:49:43 -> 4953@22:55:34).
3. Fix logged in goal hidden_files/fixes/LOG.md with measurable check. Zero GitHub calls; one jobcommit.py enqueue.
STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. No FIX-2235 job row existed before this job — src: grep '^id: FIX-2235' plans/jobs/ctx/ = 0 hits (mentions only in 5417/5554); cap only as comment — src: plans/context/pusher.py:45.
2. Cap enforced, not just commented — src: plans/context/pusher.py:78-79 HOUR_CAP Stop.
3. Post-reset burn 35/6min <80 — src: hidden_files/gitq/LOG.md remaining 4988@22:49:43, 4953@22:55:34.
4. Orphan rule absent before, present now — src: grep -i orphan dispatcher/BRIEF.md 0 hits before, ## ORPHAN-WORKER GUARD after.
5. Original fix caused no kill — src: row 5417 review block effective=no, orphan self-ended 22:28.
