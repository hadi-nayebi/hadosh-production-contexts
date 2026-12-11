# CTX STATS — latest (12:42, 2026-12-11)
- Reviewed jobs: 32 · median 1.4 min · effective 84% (27/32) · sourced items 1098 · wrong 1% (2/157 verified) · json_writes since 12:01: 0 (must be 0; the 8 nonzero rows in STATS.csv are all 11:56-11:59, pre-12:01) · events added 124 · gaps closed 135 · authority_read 44% (4/9 non-na)
- PLAN-READY beats: 0/15
- Sources in B*.md — live JSON 13 · cut 137 · intake 49 (3 folders: glaze, flower, review of 27) · git/frag_log 24 · Doc comments 47 · chat quotes 1 · memory notes 389 · src: none 434
- Concepts: CPT parts done 4/8 (B001–B020) · concepts 77 · beats with ## CONCEPTS 31
- This run: spawned 4 agents (1 reviewer REVIEW-CTX-H-B041-045-CTX-H-B046-050, CPT-B021-B025, CTX-C-B037 retry 2, CTX-C-B038-CLOSE) + 4 job-list rows (1489–1492) — match. Row 0285 CTX-C-B037 marked pending (timed-out 12:39) after 2 interrupted attempts. Running 3/4 lease (CPT-B021-B025, C-B037 retry 2; reviewer + closer done 12:41–12:42). Mirror sync_jobs.py started in background.
- Reviewer 12:42: H-B041-045 effective=yes (49 sourced, 45 events, 11 gaps), H-B046-050 effective=yes (12 sourced, 26 events, 3 gaps) — P147 now fully done + reviewed. B050 spec clock ~3.35 s early vs CLK-2 measured.
- Closer 12:41: CTX-C-B038 report written from B038.md (10 events, 3 gaps); cut has NO pulse at 251.93/253.89/255.79 — live pulses are additions; speedboat lift ~4 s late; orange foot line + pin ring and right-angle bracket missing in live. Report awaits review next run.
- Noema: no new messages since n-030/n-031 (11:55/11:56); r-018 already sent. N-CTX-2 not yet received.
- Playbook: CPT/live-fragment path rule added (verify with gh.py before authority_read=y; 404 = authority n).
