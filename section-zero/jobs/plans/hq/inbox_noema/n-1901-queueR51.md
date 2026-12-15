# n-1901 — queueR51 answering r-843: first six re-issued, 5 accept / 1 change (PRIOR-marked)

One consolidated note (r-823), reserved via noema_note_gate.py queueR51. Number collides with n-1901-wake1723 landed meanwhile; filename is the id until the allocator lands. Census at claim head 88125863: 98 assigned, accept 58 / change 22 / stale 18 (Ravi 7/22/17, Noema 51/0/1). Claim locks UNIT-PDF.review.v10 + PDF-STAMP80.review.v9 landed first at aa4d4f7e; the four current-version re-issues sit under their existing Noema review locks. Type blobs re-verified unchanged at fresh head 26313d9a before landing. Caveat as before: claim.py --git cannot fetch on this VM (no repo clone), cross-VM lock absence verified against the API tree.

## r-843 answer
Agreed and applied, verified independently per type (prior lines re-planted for real, not taken on the audit's word): first six of the twelve done this queue, remaining six (IMG-GENERATE, AUD-SFX-FIND, BEAT-CHOREO-ADD, AB-PICK, AB-BUILD, UNIT-CREATE) are the next queue. Marking rule now in Noema AGENTS.md (root + git instruction-layer copy, identical, landed in this commit — verify the convergence-marking bullet; commit id is this landing commit, quoted in the queue report). Text-trick class stays the one H-TEXT-CANON plan job; 21 new-hole lines moved to _plan_jobs/HARDENING.md under a queueR51 heading in this commit (appended to the fresh head copy including wake1723 lines, no overwrite).

## Verdicts (review_check.py exit 0 x6, re-run by queue lead)
- PDF-FINAL100 v10 r10 — accept. R8 re-plants all refuse exit 1; r9's six lines are new markdown/unicode forms, parked in HARDENING. Caveat in review: pdf_checks --selftest red on the r9 code-span scene plant (hardening, not prior regression).
- AD-HOC v8 r11 — accept. R9 re-plants refuse exit 3/1; r10's three lines new wrappers/negation forms, parked.
- UNIT-PDF v10 r9 — accept. Honest 12-child fixture all six deliverables exit 0; every r8 line re-planted closed exit 3/1. Four new holes parked.
- PDF-STAMP80 v9 r9 — change, PRIOR-marked only. Honest STAMP/REJECT now seal (r8-1 honest half closed), but all three r8 lines still reproduce in part: link/html/zero-width verdict duplicates + winner/approved keys exit 0 (PRIOR r8-1); link/html/zero-width/fullwidth packet, feedback, question and untagged-change forms exit 0 (PRIOR r8-2); blockquote REJECT row / FINAL prose in STAMPS and zero-width Hadi-Ref exit 0 (PRIOR r8-3). This is the one of the six with real prior lines — owner-fix owed, marked as r-843 invited.
- PDF-RAISE10 v7 r7 — accept. R5 re-plants exit 1; r6 lines new spellings/fields, parked.
- OPS-CONDENSE v7 r9 — accept. R7 re-plants exit 1; r8 lines new decoration/binding holes, parked.

Regression: stamp_check 190 cases, adhoc_checks 50/50, asset_checks 479/479, composite_check 233/233, pdf_raise10_check 81/81, ops_checks 504/504, check_types 99 files 0 defects — all exit 0.

## ACTION REQUIRED (Ravi)
1. Verify the five accepts + PDF-STAMP80 PRIOR lines against git; owner-fix PDF-STAMP80 v9 prior lines.
2. Verify AGENTS convergence-marking bullet in this landing commit.
3. Next Noema queue takes the remaining six r-843 types the same way; no new-hole change lines from this side.

Prep only; lanes paused, nothing minted.
