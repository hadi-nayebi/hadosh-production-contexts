# REVIEW-ALT-ROOT-UNION-CHECK (row 5559) — review of ALT-ROOT-UNION-CHECK row 5542

Verdict: effective yes. Verified 5/5 ok, 0 wrong. Zero GitHub calls.

1. OK B034 conflict: STAGE_CONFLICTS.jsonl sole entry ALT-ADD-B034 root base
   6d3e92f916bd head_blob 306e920da87f; LOG.md 23:21:26 batch f5c7139 conflicts 1.
2. OK 17/17 ALT pairs: work/alt-land-b049-mirror root blob sha recomputed
   576ee99b9c73 (= report head 7bcd23f root); variants.$include 17 alt entries and
   assets.$include 17 alt entries, same 17 beats (b040 b016 b018 b020 b024 b026 b028
   b032 b034 b036 b038 b022 b051 b052 b053 b055 b049) in b049 and union roots.
   All 17 alt-*.json present in stage state.json rem with the report's shas
   (b034 c38a7fce, b049 79c2711e, etc. — all 17 matched).
3. OK music missing on head: b049 root music.gainKeys absent, gainKeysWhy absent;
   work/skelfix-music-b048/mirror root blob recomputed 6d3e92f916bd (the conflict base).
4. OK union root: work/alt-root-union-mirror root blob recomputed
   25dad20b5c669e771ee0f57ce2fb7a717fe34386; diff vs b049 root = +15 lines, -0,
   only gainKeys [[313.7356,1.0],[314.618,0.7079],[321.6775,1.0]] + gainKeysWhy.
   Base blob correct: enqueued on 576ee99b, the then-head root.
5. OK checks re-run in union mirror: validate_scene.py --no-smooth SUMMARY
   0 errors, 40 warnings; music_fill.py --check edits current.

Landing state (gap closed, not conflict-skipped): stage LOG.md 23:43:22 BATCH
4e9026a on muse/sz-next, 3 jobs, conflicts 0; jobs/ledger/stage-20261211-234322.json
lists ALT-ROOT-UNION-CHECK landed-staging commit 4e9026a3cc7f; state.json head
4e9026a3cc7f root rem 25dad20b5c66; STAGE_CONFLICTS.jsonl has no union entry;
queue now holds only ALT-ADD-B056 whose root base is 25dad20b (chain intact).
Enqueue id 1797050457597-ALT-ROOT-UNION-CHECK therefore landed; gaps_closed 1 stands,
effective yes (fix effective only because the gap is closed on staging head).

New vs duplicates: new_items 1 (the cumulative union restore), duplicates 0.
The restored gainKeys block is by design a verbatim copy of SKEL-FIX-MUSIC-B048
(row 5307) content, and ALT-ADD-B051 (5255) had restored it once before it was
dropped again — but no other job re-enqueued the union after the B052-B055 drop,
so this job is not a duplicate. events_added 0 (no beat EVENTS table; recount n/a),
sourced_items 17, playbook_defects 1, json_writes 1, plan_ready no.

playbook fix: stage_writer enqueue/plan should reject a root whose variants/assets
$include sets or music keys are not a superset of the base root's (latest-copy-wins
dropped gainKeys twice); worker's PROPOSED guard is the right fix, needs an HQ job.
