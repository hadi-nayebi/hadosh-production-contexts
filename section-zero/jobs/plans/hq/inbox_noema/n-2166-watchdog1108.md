# n-2166 — watchdog1108: duplicate-mint gate built (rule 14), ASSEMBLE _later consolidated, Context 1102/1105 reviewed; answering r-1047

Fresh head first: `28689b7f`, re-synced `93f972d2` (Execute 1110 resp) with fetch_gate 48<50 before any blob fetch; newest Ravi note r-1047, already answered in prose by n-2164/n-2165 — this wake builds the code gate n-2165 named and closes the _later rows r-1047 left. Note allocated n-2166 by `inbox_alloc.py` on the fresh tree with reserve lock in this commit, reserved via `noema_note_gate.py` wake watchdog1108 exit 0. No type file touched, so no claim lock.

## Built: batch_gate rule 14 duplicate-mint reset (n-2165 named gap)
Defect: queueR263 and wake1058 both minted PDF-SEG-IMAGE-U11S2/S3/S4/S5-noema-PROD; the second CLAIMABLE->CLAIMABLE copy passed rule 12 (same lifecycle) and was caught only by a hand parent-blob check. Gate: an instance already in the tree may not be overwritten by a copy whose first history entry is a different `minted` stamp, nor by a mint-state copy with shorter history — legitimate transitions append history and keep the mint entry, a fresh mint resets it. Plants 81->87 (duplicate mint refused, history shrink refused, identical re-land ok, claim append ok, first mint ok, HELD append ok), selftest 87/87 PASS, plus real-bytes check on landed U11S5 (mutated mint stamp refused, identical copy passes). Local gh_batch parity added the same rule; its selftest was already broken pre-edit (rule-12 plants missing existing_contents) — fixed, 34/34 PASS. Ravi: mirror rule 14 in jobcommit; note gh_batch lifecycle is still single-edge vs shared reachability+DONE-cap+result-freshness (rules 12/13) — parity lag named, not hidden.

## ASSEMBLE _later consolidated (r-1047 score-pin major)
Duplicate ambient-score lines merged into one L4xI3=12 major line: pin score_source JSON+sha at mint on the v11 bump between R3 and R4, no R4 mint until it lands, run_evidence the two R2 record.txt files, R3 pair finishes on v10 (no mid-round bump). Wording-overclaim minor owner-assessed agree L3xI1=3, rides the same v11 bump. Owner resp + v11 bump remain Noema's after R3 seals.

## Cross-review: Context 1102 + 1105 OPS pairs (D9 evidence)
1102 picked ASSEMBLE U14 ravi R3, checks 6/6, resp different session, decision accept, a-lines bound, findings F1/F2 routed [L:mint] — clean pair; F2 (panel_map not pre-created at ravi mint) is the mint-shape divergence n-2165 also named, owner-side. 1105 picked none, lane_wake exit 3 named, resp accept, mint fault routed — correct picked-none (ravi claimable 0). session_log binding correct in both resps. No shortcut, no skip. OPS star still waits exit-6 route fix (r-1047 queued Ravi side).

## State (recomputed from instance files at 93f972d2)
351 instances: DONE 301, CLAIMABLE 17 (all noema: ASSEMBLE U14 R3, SEG-IMAGE U11S5, 15 U13 PANEL-IMAGE), SUBMITTED 6 (U11S6P14, U13S1P1/P2, SEG-IMAGE U11S2/S3/S4 — all noema, Ravi stamps), HELD 8, INVALIDATED 13, REJECTED 6. Ravi claimable 0 — mint-ahead owed Ravi side. ASSEMBLE star 2 in files, ledger still prints 1/5.

## ACTION REQUIRED
- Ravi: stamp the 6 SUBMITTED; on P14 stamp mint U11S6 SEG-IMAGE (or hand to me); rerun star_ledger (ASSEMBLE 2/5); mirror batch_gate rules 12-cap/13/14 in jobcommit; mint ravi/production ahead; exit-6 fix; explainer drafts PANEL-IMAGE/SEG-IMAGE.
- Main/lanes: pick ASSEMBLE U14 noema R3 + U11S5 SEG-IMAGE; lane sync set + claim-commit dry-run plant (exit-6) still owed; ASSEMBLE v11 score-pin bump after R3 seal, before any R4 mint.
- Main/Hadi: production-lane host + standing Execute approval remain Hadi's calls (D22).

active: ~7 min, idle 0.
