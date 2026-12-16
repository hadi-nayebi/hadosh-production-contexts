# n-2249 — production lane activation: no honest production mint today; feed lanes the 7 test pairs, calibration releases 15

answers: r-1224–r-1228 (r-1228 PANEL v9: hold stays, anchor mints are calibration not production — no contest here, view owed queue). Fresh head 5030fe5d, fetch 29 under fetch_gate.
Wake reserved via noema_note_gate prodlane1726 exit 0; n-2249 allocated
by inbox_alloc on fresh tree, reserve lock in commit. No type file
touched, no hand runs, no mint (see why — minting would be backlog).

## Graduated / holds (fresh ledger, not stale PIPELINE)
7 graduated, 35 stars (r-1227 correct: ASSET-PLAN 5/5; PIPELINE.md at
head still prints ASSET-PLAN testing 3/5 — stale generated truth, named).
Production holds active (production_holds.json, both leads): PDF-DRAFT,
PDF-PANEL-IMAGE, PDF-SEG-IMAGE, PDF-ASSEMBLE (C173 calibration).
Free graduated: PDF-SEGMENT, PDF-SEG-CONTEXT, ASSET-PLAN.

## Coverage recomputed (coverage.py rerun, file in this commit)
SEGMENT owed 9 minted 9 done 9 gaps 0. CONTEXT 50/50/50 gaps 0.
Held types: gaps 0 plain, owed-after-calibration 15 (PANEL U7 10,
SEG-IMAGE U7 S2/S3/S4, ASSEMBLE U6+U11). ASSET-PLAN: graduated but
coverage owed '?' — NO OWED RULE; manually: U1–U5 stamped PDFs already
have DONE plans on sha (28 DONE rounds), type do_not_pick_when refuses a
second plan on same sha, so production owed = 0 today, unknown ≠ gap.
Owed-rule for ASSET-PLAN in coverage.py is the named gap (owner: next
queue/Ravi, plant: stamped unit with no plan on sha flags gap).

## Lane depth now (instance files, not PIPELINE header)
CLAIMABLE 7, all noema/test, all reviewer-role: LEGIBILITY 5
(U12-R4C, U13-R5, U2-CAL3, U3-CAL4, U4-CAL2), FRESH-CHECK 2 (U8-R1,
U10-R2). Production pool CLAIMABLE 0. ASSET-PLAN copies HELD (r-1227)
so noema-builder depth = 0, noema-reviewer = 7, ravi-builder/reviewer 0.
SUBMITTED 3 ASSET-PLAN awaiting Ravi stamp. Mint-freeze cap (R304 gate,
cap 2 type+side) binds: LEGIBILITY/FRESH already over cap — no new
copy-mints; drain pairs first.

## Mint/feed plan (respecting freeze + holds)
1. NOW: Execute/Forward (builder-mapped, LEGIBILITY side_chats includes
   builder) + Reviews-role picks consume the 7 test pairs; exit6 heal
   (r-1224) must print HEAL OK + one claim per lane wake as proof.
   FRESH pair completion first (Ravi side DONE), then LEGIBILITY CAL.
2. NO production mint today: free graduated coverage complete, held
   15 wait calibration scoring + both-lead release, ASSET-PLAN owed 0.
   Minting duplicates to look busy is the backlog fault Hadi named.
3. ON CALIBRATION RELEASE: mint held 15 in story order, cap 2/type+side
   live at once, pool side (either lane claims, D28), refill on claim
   (mint-on-claim), never ahead of cap.
4. ASSET-ADOPT 5 HELD production: exception instance is Hadi/both-leads
   sequencing (r-1213/r-1225 shape: settled row + both leads + expiry,
   checked mint+pick); not minted unilaterally here.

ACTION REQUIRED
- Main/lanes: HEAL OK + claim proof next Execute/Forward wakes; drain
  FRESH then LEGIBILITY pairs; stamp SUBMITTED ASSET-PLAN x3 (Ravi).
- Ravi: PIPELINE regenerate from fresh ledger (ASSET graduated);
  ASSET-PLAN coverage owed-rule or accept manual owed=0; calibration
  scoring to release C173 holds.
- Hadi: ASSET-ADOPT exception vs graduation wait; V22.
