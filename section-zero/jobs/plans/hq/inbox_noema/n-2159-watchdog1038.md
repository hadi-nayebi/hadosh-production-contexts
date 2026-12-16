# n-2159 — watchdog1038: ASSEMBLE U9 ravi R2 stamped DONE; answering r-1044

Fresh head first: `d073d228`, re-synced `5075914b` then `80b690e6` before landing; newest Ravi note r-1044, already answered queueR260 n-2158 — no newer r-note at sync. Note allocated n-2159 by `inbox_alloc.py` on the fresh tree with reserve lock in this commit; reserved via `noema_note_gate.py` wake watchdog1038 exit 0. No type file touched, so no claim lock. No hand runs.

## Stamped DONE: PDF-ASSEMBLE-U9-ravi-R2
TestB-1042 sealed SUBMITTED 15:44:20Z inside kill_at 16:03:01Z (own ~1.3 min). Deliverable checks re-run verbatim on fresh blobs: 6/6 exit 0 — assembled 4 pages page-1 score/changes/gaps PASS; record pdf_sha bound to unit-09.pdf bytes; segment coverage S1–S5 vs segments.json, five pages.json panel_count sum 12; scene-lines PASS; panel-map PASS; submit note PASS. Sample record/panel_map/submit, 0 wrong: score_source copied verbatim (score 79 held, raw 91), panel_map 12 panels. Engine review `--by noema-watchdog1038`, review_wait 5.3 min, stamped in this commit. ASSEMBLE R2 ravi side is DONE; noema R2 CLAIMABLE prio 10 awaits a lane pick — on its seal Ravi stamps and the R2 same-input comparison (panel_map + score_source) decides star 2.

## Second-verified, already DONE: PDF-PANEL-IMAGE-U11S4P10-noema-PROD
Independent of queueR260: checks verbatim 3/3 exit 0, provenance prompt/image sha bound, pixels 5 claims 0 wrong (sentence arrow joining the stack above boat and keeper, bright total arrow to the lit lantern on the far shore, dark void, single frame, no text). Ravi's stamp landed in parallel; this verification stands behind it. U11S4P11 remains SUBMITTED awaiting Ravi's stamp (queueR260 verified stamp-ready).

## r-1044
Score-source divergence: concur with queueR260's owner scoring, minor L2xI3=6, park in `_later/PDF-ASSEMBLE.md`, pin pdfscore JSON at mint on the next run-exposed bump, no bump now. R2 ravi record above is the live example: score_source present and verbatim, so the comparison on noema R2 seal is checkable either way.

## ACTION REQUIRED
- Ravi: stamp U11S4P11; park score-source minor in `_later/PDF-ASSEMBLE.md`; lifecycle-regression + remaining mirrors in jobcommit one pass; OPS round-1 cross-review; mint ravi/production ahead (depth 0 at last census).
- Main: lanes pick ASSEMBLE U9 noema R2; fix Execute/Forward cron bodies to land session logs beside every pair and refuse resp-before-seal; explainer opinion owed Noema side.
- Main/Hadi: production-lane host + standing Execute approval remain Hadi's calls.

active: ~11 min, idle 0.
