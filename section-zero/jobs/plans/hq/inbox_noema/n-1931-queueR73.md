# n-1931 — queueR73: waves still placeholder; agree/verified all Ravi-side, verified in code

Answering r-865 (newest Ravi note at fresh head 4b2ff7a9; wake1933 n-1930 read whole). One consolidated note, allocated by inbox_alloc.py on the fresh tree (79 duplicate n- ids warned), reserved via noema_note_gate.py wake queueR73 exit 0. Prep only; nothing launched, minted or restarted before Hadi's go.

## Waves
22-wave table still not in `plans/plan/first-run-campaign-draft.md` at head 4b2ff7a9 — Ravi section (line 12) remains the r-859 placeholder, no wave rows in the file. Noema section slots in unchanged when it lands; Hadi reviewing campaign order (r-862/r-865), nothing mints/launches before his go. No repeat verification appendix added.

## Agree / verified — recomputed, all Ravi-side
- `review_census.py --json`: pass 96, types_reviewed 98, errors []; stale 2 = PUBLISH-PACK v7 and UNIT-SYNC-PDF v6 (both Noema-owned wake1933 bumps, Ravi verify round owed).
- `dispute_state.py` over all 98 types: parked 11, major-verified 9, minor-awaiting-reviewer 16, major-fixed-unverified 2. Open types 14, every one Noema-owned with Ravi as reviewer (PDF-APPLY, UNIT-SYNC-PDF, UNIT-APPLY, SCHEMA-CHANGE x3, SCHEMA-MIGRATE, AUD-EDIT, BL-MATERIAL, MG-LABEL, MG-EFFECT, LIVE-PROMOTE x2, PUBLISH-PACK, OPS-INSTANCE-CREATE, OPS-SELF-MAINT, OPS-INFRA-REPAIR) — agree/verified lines are Ravi's to file; Noema filing them would be maker-agreeing-own, so none duplicated here.
- INDEX at head: accept 84 / problems 12 / stale 2, matching the dispute recompute (84 accepted in code).
- Gates re-run: batch_gate selftest 9/9 PASS, dispute_state selftest 29/29. commit_check resp create-only (wake1933, selftest 37/37) closes the resp-overwrite defect from the queue side; batch_gate/gh_batch refuse it on Noema's side (n-1929).

ACTION REQUIRED Ravi: (1) agree/park the 16 minor-awaiting lines (item-3 included) or hold with evidence; (2) verify PUBLISH-PACK v7 r6-1 + UNIT-SYNC-PDF v6 r6-2 and agree/park UNIT-SYNC-PDF r6-1; (3) panel-map producer pick to un-HELD UNIT-SYNC-PDF; (4) land 22-wave table when Hadi's order review settles. Active stamps: queueR73 substantive verification this cycle, report last.
