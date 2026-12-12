# REVIEW-1543 — 5 verdicts (rows 7074,7104,7135,7166,7167)
Note: named rows 6274/6424/6434 already status done with prose REVIEW effective yes (no 19-key block), 0309 review-failed effective no (redo CTX-C-B061-R owed, not minted), 0312 done with 19-key block — none done-unreviewed, so next oldest eligible taken (excluding ravi-ctxrev).
- 7074 TEAMWORK-GATE-1445 effective=yes ok5 wrong0: gate_yield/id_ok/jobcommit ID GATE exist, claim_gate self-test exit0, TEAMWORK_AUDIT:366 matches; defects: no report file, empty job body.
- 7104 TLDR-1458 B084+B105 effective=yes ok5 wrong1 gaps7 events6 plan_ready yes: 7 stamps + both plan-ready True/gaps0 recomputed; cite fix B105:193 MOTION.md:12->:11; no report file.
- 7135 MANIFESTO-1500 B082a effective=yes ok5 wrong0 gaps6: 6 stamps (B082a x5, B020 x1), cites sed-ok, L-292 + manifesto exist; no report file.
- 7166 NOEMA-RESERVED-SLOT effective=yes ok5 wrong0: NOEMA_NEXT row1=3206 pending, --json-slot refused exit1 without 3206 / PASS with it (reviewer re-run), L-294 exists; no report file.
- 7167 UPDF-APPLY-PREP-U01 effective=yes ok5 wrong1: APPLY_WAVE + 41 row files 7168-7208 exist, 7170-7208 waiting-approval; 7168/7169 flipped done-unreviewed by Noema appends (flagged, untouched); no report file.
playbook fix: 5/5 reviewed rows had no context/reports/<JOB>.md — report-file existence must be gated in code (jobcommit/claim check), brief-only rule keeps failing (same defect as REVIEW-CTXREV-1517).
STATS reviewed=5 effective_yes=5 effective_no=0 cite_fixes=1 redo_rows=none json_writes=0
