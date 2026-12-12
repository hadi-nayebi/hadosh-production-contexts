REVIEW-CONVERGE-2105 (2026-12-11 23:58 EST): effective yes, verified_ok 5, verified_wrong 1. FIX-2155: new_items 5 vs duplicates 4; >=1 new sourced fact closed a named gap at the time, and the run is NOT fully superseded by CONVERGE-2205 (2205 starts from 21:35 heads; 1810eb1 and the pull_hq flag appear only here).
New (5): sz-next 20f0e19->1810eb1 (20:56 EXEC-B037-PARITY, 6 PNG + b036-040.json); sz-dashboard b5791ce->4e6f5fa (collector v25/page v16); sz-jobs 660d33f->0fa7fe5; r-036 appended to local Noema HQ (121->122); pull_hq.sh parser traceback "substring not found" flagged (drive_fresh.json still written 21:04).
Duplicates/unchanged restated (4): section-zero-polish cc698c6; opening-1d 2b5818d; sz-noema-ctx 4be13cd/740 OPEN via job 2662; load-first line 1.
Gaps closed (2): stale 20:35 hub/branch stamp -> 21:05 refresh (hub regenerated 21:06, 156 lines); local Noema HQ lag 121 -> 122.
1 ok Prior heads: CONVERGE-2035 LOG (20:35) lists sz-next 20f0e19, sz-noema-ctx 4be13cd/740, polish cc698c6, opening-1d 2b5818d, sz-jobs 660d33f — exactly 2105's "from" values.
2 ok New heads: CONVERGE-2135 LOG line 46 moves sz-next 1810eb1->fa19b6f and sz-dashboard 4e6f5fa->6e83e46 — confirms 2105's "to" values.
3 ok Noema HQ: ../hq/noema/HQ.json (now 143) index 120 r-035 20:30, index 121 r-036 21:00 EST, index 122 n-100 21:10 — r-036 is message #122, matching the 121->122 append; Noema newest at 21:05 was n-099.
4 ok Load-first: line 1 "Load first: plans/CONTEXT_HUB.md" in plans/AGENTS.md, context/WORKER_BRIEF.md, playbooks/CTX.md, context/AGENTS.md, jobs/AGENTS.md.
5 ok Calls 7/35: 1+4+1+1 = 7, core.remaining 4656 (arithmetic; zero GitHub this review).
6 WRONG Commit files: job body says "+ HQ.json via jobcommit"; jobgrowth --job CONVERGE-2105 = 1 commit 7d06372, +193/-177, 3 files (5124.md, CONTEXT_HUB.md, hub_cache.json). LOG line 42 already says HQ.json dropped. Fixed: WRONG annotation in 5124.md body.
Note: pull_hq.sh parser fault not repeated — later LOG pulls (22:05, 22:35, 23:05, 23:35) all "ok". No -R: no real gap remains.
playbook fix: converge job body must list the files jobcommit actually took (from its output), not the files intended.
