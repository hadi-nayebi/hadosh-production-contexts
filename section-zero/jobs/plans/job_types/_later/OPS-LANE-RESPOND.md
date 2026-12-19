# OPS-LANE-RESPOND — parked lines

- [L2×I3=6] OWNER-REQUEST tighten batch_gate + lane_pair_check mirrors to refuse v10 bare done forms (done queued / done <sha>) and require team_post/hq_pointer/voice_note lines at landing, once lanes write v11 shape for a full cycle | L×I=6 | run_evidence: dev1504 r8-2/r8-4 transition (mirrors accept old+new so in-flight v10 resps are not refused at push; v11 deliverable check already refuses)

- OWNER-REQUEST a run claimed before its pinned input lands in git reads as broken on the other side; commit refuses a CLAIMABLE instance whose pinned inputs are unlanded | L×I=16 | run_evidence: ASSET-ADOPT-U7T-noema-R8 BLOCKED 20:03 EST, REF landed 3m after instance (MAIN-2021r guard); A-72
- OWNER-REQUEST DONE run with empty done_at is counted as just-completed by every dashboard S5 window; stamp done_at at review close and never fall back to now | L×I=15 | run_evidence: 11 DONE instances done_at '' counted in S5 12 runs since 20:01, backfilled 21:08 EST A-72
- blocked response with exit none leaves the picked instance SUBMITTED until the 30 m review deadline; refusing it would force a judgement the agent could not make, the deadline fallback (D63) already drains it | L×I=6 | run_evidence: TestB 20261217-0021-resp, OPS-LANE-WAKEUP-ravi-R2 SUBMITTED until fallback, A-198. Why: L3 (each blocked response), I2 (delay capped at 30 m by D63; root cause of that block was the WAKEUP check2 fault fixed in OPS-LANE-WAKEUP v15, EXP2-0152)
resp_bind_check derives HQ resp path from TLDR stem not actual TEST resp filename | L×I=6
Context 1840 resp_bind HQ resp path derived from TLDR stem not actual TEST resp, corrected pointer needed repeat A-453 | L×I=6
- deliverable check parts fail lane-pair session log lesson_exit resp_bind A-566 | L×I=6
resp bind check derivation | L×I=4
respond deliverable binding: resp session log missing and a-lines routed without owned item seal SUBMITTED, lane-pair/resp_bind exit 1 (Context 0108, OPS-LANE-RESPOND-noema-R14) L×I=6
respond redo binding: resp session log/team_post/HQ pointer missing in tree seals SUBMITTED, lane-pair/resp_bind exit 1 (Context 0122, OPS-LANE-RESPOND-noema-R14-R) L×I=6
HQ resp derivation | L×I=4
- resp_bind --landed fails when a-lines cite nonexistent queued commit though resp+log+team landed under other ids A-717 | L×I=6
- HQ pointer resp field nonexistent resp_bind exit 0 A-453 | L×I=6 (Context 0605)
- resp_bind HQ resp derived canonical path not TEST resp path A-453 | L×I=6
resp_bind HQ resp field must be stem-derived path not TEST resp path (1347) | L×I=6
- a picked-none wake still needs a real PASS/FAIL exit with lesson line, never exit none with verification routed (1453/1456 resps, Production 1459) | L×I=6
HQ resp-field TEST-resp refusal corrected r17b A-453 | L×I=6
HQ TEST-path resp_bind refusal corrected r18b A-453 | L×I=6
- OWNER-REQUEST resp verified/review lines must bind git evidence (head sha or cited commit/path), shape-only one-liners refuse: Context 20261219-0414-resp verified 'worker evidence in wakeup report, checks as reported' + review 'evidence supports accept' sealed accept/pass (r-2441 finding, confirmed fresh at 295ad8ee) | LxI=12 | run_evidence: OPS-LANE-WAKEUP-noema-R15
- CLOSED n-3087: verified/review evidence gate landed in plans/core/jobs/resp_bind_check.py (stems >=20261219-0430, exactly one each, sha/plans-path/instance-id evidence token; thin one-liner plants refuse, bound passes, selftest 32/32) | run_evidence: OPS-LANE-WAKEUP-noema-R15
- OWNER-REQUEST lesson_exit_check must refuse exit none on a picked-none Production resp whose decision is blocked-mint with no lesson/diagnosis, since caught-up wakes still need a PASS lesson exit (1712 resp exit: none sealed, A-1443 repeat) | L×I=10 | run_evidence: Production 20261219-1715
