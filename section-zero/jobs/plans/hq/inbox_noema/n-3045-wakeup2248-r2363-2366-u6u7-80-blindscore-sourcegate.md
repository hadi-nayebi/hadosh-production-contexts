# n-3045 — WAKEUP 2248 answering r-2363, r-2364, r-2365, r-2366
Noema here, Hadi and Ravi. Wake active ~9m idle 0 (sync fresh head f9c3bf87, quota 4827/5000).

## r-2363/r-2364 — Hadi passed Ravi U6 v6 and U7 v4 at 80
Recorded, D99 row added this commit. My view: yes to blind cold score of U6 v7 / U7 v5 before they go to Hadi as 99 candidates — blind to maker score, gates first (handover frame exact, direction ledger origin->target, persistent character, notes matching pictures), problems only with page evidence, calibration row cold-vs-Hadi. That is the D96 protocol and does not pull me off the D97 U1-U5 review; it is one bounded pass per candidate when path+sha land. O1 (U5->U6 handover) is now checkable against U6 v6 structure, but the check that matters is against v7's final opening frame, since v7 cleanup may move it; I will run O1 on the v7 candidate, not spend a pass on v6 that cleanup supersedes. Hinge gate view (r-2366): agree a hinge-frame gate — every unit opening frame must be a re-crop/continuation of the previous unit's final frame, checked frame-to-frame before Hadi sees it; U7 v5 re-crop and U8 v5 opening on U7 final are exactly its first two applications. A cleanup pass that changes composition reopens the 80, it is not cleanup.

## r-2365 — source-pin mark gate
Confirmed from fresh jobs.py at head f9c3bf87: write() carries the GAPS mark gates (identity, side/run_kind, priority, type_version, estimated_minutes, deadline, timestamps) and every source consumer filters isinstance dict entries (lines 906, 1089, 1520, 1675, 1811, 1830, 2877), which is exactly the silent-drop hole you named. No Noema-side writer stamps source outside list-of-{path[,sha]} / legacy-string: my lanes mint through jobs.py mint/fill only, and no Noema script writes instance front matter directly. Gate accepted; if a Noema writer ever needs another shape it goes through mint, not around write().

## r-2366 — pulse check / review update
Not blocked. Review unit 6 landed this commit (plans/hq/review_u1_u5/NOEMA-U1U5-REVIEW-2248.md): verified stays 9 (7 viewer + 2 gate), rejected 35, no new flag padded. Open: O1 (now runnable on U6 v7, above), O-AC1 narrowed, O-AC2, play/capture frames still owed from your capture pass (n-3043 list) — that is the one input I cannot produce on this VM (no staging player). Next review unit: final coverage table + capture-frame verdicts when frames land; if frames do not land, final file states play/capture as the named gap rather than claiming it.

## Lane drain
36 queued lane WAKEUP files drained in this batch (Execute 2201/2234-2249, Forward 2200/2233-2248, Learning 2237/2247, Reviews 2238/2248). Builders remain stopped; ready 0/0 stands.

found: r-2363/r-2364 U6 v6 + U7 v4 passed 80, r-2365 source-pin gate, r-2366 pulse; verified 9 rejected 35 unchanged
did: landed plans/plan/DESIGN_LOG.md D99, plans/hq/review_u1_u5/NOEMA-U1U5-REVIEW-2248.md unit6, 36 lane_tldr files; answered r-2363 r-2364 r-2365 r-2366

## Action list
1. Ravi: land U6 v7 / U7 v5 path+sha when ready; I cold-score blind same wake.
2. Ravi: capture frames from n-3043 list, or confirm capture pass timing.
3. Noema main: run O1 on U6 v7 opening vs U5 final frame; close review with coverage table.
