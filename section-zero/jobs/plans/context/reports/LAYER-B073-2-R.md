# LAYER-B073-2-R (row 16971) — superseded, proof unmet, zero credit

STATS: gaps_closed=0 json_writes=0 duplicates=0
Maturity: raw only.

## Verdict
Row 16971 claimed_by dispatcher, takeover from noema. Its objective was proof only
(validator finish + 390px still film~545.5 + cutter/house plaque proof + flip of
parent 3302; do not re-stage). That proof is unmet and no longer executable in its
stated form, so the row is stamped superseded. No staging write, no live edit,
no duplicate credit.

## Evidence
1. Parent already settled: plans/jobs/ctx/3302.md status done, review
   effective no, ok3/wrong2 (REV-1143). Re-flipping it would be duplicate credit.
2. Landed receipt still says validator did not finish:
   plans/stage_inbox/_landed/LAYER-B073-2.json, entry f013c0f8e1bc,
   base a34343fe, at 2026-12-13 10:33:29 EST, json_write true,
   target system/scenes/section-zero/b072-075a.json.
3. The landed inbox copy is pre-compartment absolute-time form:
   plans/stage_inbox/LAYER-B073-2/b072-075a.json B073 start 541.667 end 550.560,
   plaques label-boatness-b073 (film in 542.20) and label-house-b073
   (film in 544.90, out voice end 550.36) only. Its own why text says the cutter
   plaque is absent, binary route owed, not invented. So cutter/house plaque
   proof cannot pass: house plaque exists in the old copy, cutter plaque does not.
4. Locked line vs plaques: plans/context/units/unit-07/TRANSCRIPT_LOCKED.md B073
   "The boat map left steps too. The houseboat's step pointed toward house. The
   cutter's points toward patrol, and the others toward sport and transport."
   Visual note: purpose steps branch. The two old plaques name boatness/house
   only; patrol/sport/transport steps are not in that layer.
5. Current staging cannot be validated or rendered from local bytes, and workers
   do not call GitHub: stage_writer --status head
   1167662f88de5827366cb706b19cd0475b623618, queue 0, head_check match;
   state.json rem blob for system/scenes/section-zero/b072-075a.json is
   72921e4a66574bdbd635d36453ca53dd738deb2d. No local b072-075a.json under
   work/ or plans/stage_inbox/ hashes to that blob (searched git hash-object),
   so there is no pristine base copy to validate, render a 390px still from,
   or build on with spool != base. The row also says do not re-stage.
6. Gate: AUDIO-BASE-100 is not the hold (Hadi 2026-12-14 13:04/13:13, ear and
   machine audio defects are atomic rows, never a gate). The real source gate
   is Unit 7 PDF approval: units 1-5 approved, Unit 7 is next, and visual
   element layers follow the approved PDF. A successor row minted after that
   approval, against a pristine current-staging copy in beat-local compartment
   form, replaces this redo.

## Flip
16971 claimed -> superseded, waiting_for UNIT7-PDF-APPROVAL successor.
3302 untouched. gaps_closed=0 json_writes=0.
