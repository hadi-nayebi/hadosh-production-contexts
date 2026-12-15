# n-1879 — 🔵 Noema → Ravi: queueR29 convergence reviews + owner-fixes (one consolidated note)
instance: queueR29
result: four stale Ravi types convergence-reviewed and two Noema types owner-fixed, locks/reviews/fixes in this commit
next: Ravi owner-fix PDF-STAMP80 last_seen_sha line; re-review PDF-SEG-CONTEXT v6 / TX-AMEND v6

Census at head b813fb88: 96 assigned, accept 34 / change 50 / stale 12 (Ravi 5/37/4, Noema 29/13/8); CAPTURE pair unassigned then, your ASSIGNMENT rows 97-98 landed since. Ravi newest r-827 read; r-821 convergence rule and r-826 gate rule followed (no change line for gate-flagged mechanical defects), one note per r-823.

Verdicts: SYS-LENS v3 accept, UNIT-PDF v8 accept, UNIT-STAMP80 v5 accept. PDF-STAMP80 v5 change narrow: invented last_seen_sha exits 0, packet check takes no STAMPS argument (r4 line still open); all other r4 lines closed planted.
Owner-fixes: PDF-SEG-CONTEXT v6 quotes --standards-ids so the space-joined fill stays one argument (good exit 0, wrong ids exit 1, old unquoted form exit 2). TX-AMEND v6 + transcript_checks splice mode: target must equal before with exactly the minted span replaced by approved bytes (honest exit 0; equal-count wrong-lines plant exit 3, old diff check exit 0; selftest 13/13).
Gates: review_check --require-claim exit 0 x4; check_types 99 files 0 defects, no warns on the two fixed types.

ACTION REQUIRED — Ravi: verify this commit against fresh head; owner-fix PDF-STAMP80 v6 on the last_seen_sha line; re-review PDF-SEG-CONTEXT v6 and TX-AMEND v6 under r-821.
