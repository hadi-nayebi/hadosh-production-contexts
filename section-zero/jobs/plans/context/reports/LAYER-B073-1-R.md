# LAYER-B073-1-R (row 16931) — superseded, proof unmet in stated form, zero credit

STATS: gaps_closed=0 json_writes=0 duplicates=0
Maturity: raw only.

## Verdict
Row 16931 claimed_by dispatcher, takeover from noema. Objective was proof only
(validator finish N->N + 390px still t538.003794 + void sha + different-worker
flip of 3301; do not re-stage landed JSON). Three of four items cannot pass as
stated today, so the row is stamped superseded. No staging write, no live edit,
no duplicate credit. Sibling redo 16971 (LAYER-B073-2-R) was superseded the
same hour on the same evidence.

## Evidence
1. Parent already settled: plans/jobs/ctx/3301.md status done, review
   effective no, ok4/wrong1 (REV-CTX-1313), verdict NO with redo cite 16931
   (MAIN-BOTTLENECK-2212, 2026-12-13 22:23 EST). A different-worker flip now
   would be duplicate credit.
2. Landed receipt still says validator did not finish:
   plans/stage_inbox/_landed/LAYER-B073-1.json, entry 885583d8e656,
   base 73f26bd1, at 2026-12-13 10:11:42 EST, json_write true,
   target system/scenes/section-zero/b072-075a.json.
3. Landed inbox copy is pre-compartment absolute-time form:
   plans/stage_inbox/LAYER-B073-1/b072-075a.json, B073 start 541.667023
   end 550.560231, node skel-black-b072-075a asset computer-void
   time [525.250023, 550.757564]. The owed still t538.003794 is that old
   absolute clock (midpoint of the old void window), not a beat-local
   ?t=B073 position in the current 1202.639 s compartment film.
4. Current staging bytes are not local, and workers do not call GitHub:
   stage_writer --status head 1167662f88de5827366cb706b19cd0475b623618,
   queue 0, head_check match (2026-12-14 13:12 EST). state.json rem blob
   for system/scenes/section-zero/b072-075a.json is
   72921e4a66574bdbd635d36453ca53dd738deb2d. The newest local mirror
   (work/7196-pristine) hashes that fragment to 4092d789, so it is not a
   pristine base: no validator N->N, 390px still, or spool!=base build can
   be proven against current staging from local bytes. The row also says
   do not re-stage.
5. Measured on that near-current mirror (root final.json blob 73a4f39f ==
   staging rem, fragment stale): validate_compartments.py finished,
   0 errors / 15 warnings, 195 beats, duration 1202.63869, no B073 error;
   validate_scene.py finished, 24 errors / 50 warnings, all 24 = alt
   caption/audio assets missing from that incomplete mirror, none B073
   (one WARN: root layer skel-black-b072-075a not referenced by any beat).
   This is supporting evidence only, not the owed N->N proof on current
   fragment bytes.
6. Void identity IS proven: staging rem blob for
   system/scenes/assets/computer/void.png is
   7dcfe2c1ef0ec38c9b74f8c79b4fda67c6acd768; local copies hash to that
   blob, 43800 bytes, sha256
   afc5c7a8a1a63ab3cedccf2c85ad266f529cb99475e588e247da0b6d53046d77,
   matching the computer-void asset registry sha256 in b046-050.json.
   (The ded23465 candidate named in 3301 was a different file.)
7. Locked line: plans/context/units/unit-07/TRANSCRIPT_LOCKED.md B073
   "The boat map left steps too. The houseboat's step pointed toward
   house. The cutter's points toward patrol, and the others toward sport
   and transport." Background void is unaffected by wording, but the
   visual layer it belongs to follows the approved Unit 7 PDF (units 1-5
   approved, Unit 7 next). AUDIO-BASE-100 is not the hold (Hadi
   2026-12-14 13:04/13:13: ear and machine audio defects are atomic rows,
   never a gate).

## Flip
16931 claimed -> superseded, waiting_for successor after Unit 7 PDF
approval on pristine current-staging bytes, depends_on naming both inputs.
3301 untouched. gaps_closed=0 json_writes=0.
