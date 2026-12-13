# Unit 7 desc_v2 — fresh independent check (UPDF-CTX-U07-0513, row 12145, 2026-12-13 05:17 EST)

Checker did not build desc_v2.json (landed 05:14 EST, sha256 d82ae06fe57f…);
builder active — findings only, no PDF/desc rebuild. desc_v2 was still the
newest desc at check time (desc_v1 08:11 UTC, desc_v2 10:14 UTC; no desc_v3).

## Gates run (measured)
- `python3 context/transcript_check.py context/units/unit-07` → exit 0:
  "26 sentences, 20 panels desc_v2.json, 0 defects (TRANSCRIPT_LOCKED.md)".
- `python3 context/consolidation_check.py context/units/unit-07` → exit 1,
  1 defect: "STALE: keepout: desc_v2.json 20/20 panels missing keepout
  (balloon placement unmeasured)", version v1 (see defect 2).

## Measured numbers
- Panels: 20. Beats: 13, in locked order B066, B067, B068, B068.1, B071,
  B076, B073, B075.1, B072, B078, B081, B082, B079 — matches
  TRANSCRIPT_LOCKED.md table order exactly; every panel beat is in the
  desc `beats` map and every beat has ≥1 panel (2 panels ×7 beats,
  1 panel ×6 beats). All 13 beat files context/<beat>.md exist.
- Transcript sentence-for-sentence: 26 locked sentences, 0 dropped,
  0 extra (transcript_check exit 0). Balloon text list is byte-identical
  to desc_v1's 20 panels. 235 balloon words total; `words` field sums to
  235 and matches actual balloon word count on every panel.
- Balloons: max 2 per panel (panels 3, 12, 17, 18, 19, 20), max 17 words
  in one balloon — inside the ≤2-balloon rule.
- Moves: 20/20 panels have non-empty `moves` (291–717 chars each).
- Keepout: 0/20 panels have `keepout` — REGRESSED from desc_v1's 20/20.
- Timing: span 433.37–502.37 s (69.0 s); every `frame_t` inside its panel
  window (20/20); inter-panel gaps 0.0 s within a beat, 0.5 s between
  beats (12 gaps), no overlaps. Slowest panel P14/B075.1: 10 words in
  3.6 s = 2.78 words/s (unit median ≈3.7); fastest P6/B068 4.62 words/s.
- Status: 20/20 panels "new visual", audio_owed=true on 20/20;
  `film_frame_t` set on only 3/20 (P1, P2, P6), null on 17/20.
- `img` names p01.jpg…p20.jpg on 20/20, but no v2 image directory exists
  yet (render_v2/ holds spec_*.json + r16/r20 renders only); the same
  pNN.jpg names exist under panels_v1/ and groundtruth/v1/, so the desc
  alone does not say which generation of image a panel points at.

## Defects for the builder to merge
1. **Keepout dropped (blocking balloon placement):** desc_v2 lost the
   `keepout` field desc_v1 carried on 20/20 panels; consolidation_check
   exit 1 names it. Re-measure keepouts on the v2 renders before
   lettering — do not copy v1 keepouts, the v2 pictures differ.
2. **Consolidation is stale v1 in a v2 filename:** consolidation_v2.json
   is byte-identical to consolidation_v1.json (same sha256 271b77e09042…,
   internal `"version": "v1"`, score 84.5) and its evidence still
   describes desc_v1-era frames/fresh_check_v1. It must not be quoted as
   the v2 score; update items/evidence for desc_v2 or rename.
3. **Beat/panel status mismatch:** desc `beats.B066.status` = "built"
   while both B066 panels say "new visual" (and P1/P2 moves say the film
   picture is a flat 2D fan being replaced). One of the two is wrong;
   panels read as the honest one.
4. **Image pointer ambiguity:** `img: pNN.jpg` collides with v1 image
   names (panels_v1/, groundtruth/v1/newvis/) and no v2 panel-image dir
   exists yet. Point img at the v2 output path (or add a dir field) so a
   later build cannot silently letter v1 pictures.
5. **Clock still proposed, not measured:** clock_note says slots are
   proposed back-to-back at 5.0 syl/s from 433.12 s, no staging slots yet;
   17/20 panels have film_frame_t=null. Fine for a storyboard, but the
   consolidation clock item (done 0.5) cannot rise until slots exist.
6. **Weakest panel P14/B075.1:** the abstract rule line ("smaller
   directions sort things into kinds") gets the slowest, emptiest panel
   (3.6 s, halo pulse only per beats.B075.1.proposed). Curiosity
   PROPOSED row added to context/B075.1.md (UPDF-CTX-U07-0513).

## Not defects
- Transcript coverage, beat order/anchoring, balloon count, moves
  coverage, frame_t-in-window: all clean as measured above.
- No dropped or extra narration text vs TRANSCRIPT_LOCKED.md.

src: plans/context/units/unit-07/desc_v2.json; plans/context/units/unit-07/desc_v1.json; plans/context/units/unit-07/consolidation_v2.json; plans/context/units/unit-07/TRANSCRIPT_LOCKED.md
