# CND-5: TOOL lessons condensed (9 jobs, 04:40–05:25 EST 2026-12-11) · J0169 P115
1. **PLAYBOOK CHANGED:** NEW `plans/playbooks/TOOL.md` (TOOL had no playbook). Steps: branch from latest live; failing test
   first as the user meets it (412×915, real tap, mocks; clock mocks on performance.now); **prove the label's promise per
   item**; **diff vs live and carry forward other tools' features**; two-writer fake-branch tests for sync/claims; measure
   targets under load; separate review → integrate → refresh wt.
2. **EFFECTIVENESS** (9): effective **4** (J0103 Play, J0116 job branch, J0126 real-time clock, J0137 assets re-sent
   42 MB→0 but <30 s target not met) · no effect **1** (J0087 voice modes: Ravi-only played Hadi, re-marked tonight) ·
   n/a **4** (reviews J0123, J0127, J0129, J0130; J0129 did catch a data-loss bug) · faked 0. Rate 4/9 = **44%**.
3. **RECURRING DEFECTS → INSTRUCTION FIX** (done above): shipped switch with no content (J0087) → step 4 · P103 silently
   replaced P100's pause extras → step 5 · partial pull marked unpulled files synced (J0129) → step 6 · quiet-machine
   targets (J0137) → step 7 · slow headless audio masked fast clock (J0126) → step 2.
4. **NEXT-RUN CHECKS:** next TOOL integrate lists removed/changed commands vs live; P112 (audio.js) tests per-item stop.
5. **TIME vs TARGET:** executions median **33:24** (5:03–117:29, n=5); reviews **2:18** (n=4). No prior target; set by this CND.
6. **NEW JOBS:** restore P100 pause extras lost in P103 merge — already queued as P114.
7. **TASTE ITEMS FOR HADI:** none.
CONDENSE GATE — PASS
