# Unit 7 desc_v2 + consolidation_v2 — fresh independent check (UPDFCTX-U07-0613, row 12449, 2026-12-13 06:24 EST)

Checker did not build desc_v2.json / consolidation_v2.json (both landed
06:12–06:13 EST today; desc sha256 a63044553faf…, consolidation sha256
c9dd6d42fe13…). Builder active — findings only, no PDF rebuild, no edit
to desc/consolidation. Parent run CTXREV-0613-1213 (row 12414).

## Gates run (measured, this run)
- `python3 context/transcript_check.py context/units/unit-07` → exit 0:
  "26 sentences, 20 panels desc_v2.json, 0 defects (TRANSCRIPT_LOCKED.md)".
- `python3 context/consolidation_check.py context/units/unit-07` → exit 1,
  1 defect: "STALE: keepout: desc_v2.json 20/20 panels missing keepout
  (balloon placement unmeasured)", version v2.

## Transcript, sentence-for-sentence (independent of the gate)
- 13 locked beats in locked order B066, B067, B068, B068.1, B071, B076,
  B073, B075.1, B072, B078, B081, B082, B079 — desc `beats` order matches
  TRANSCRIPT_LOCKED.md table order exactly.
- Every beat: desc `beats.<beat>.text` is byte-identical to the locked
  narration, and the panel balloons of that beat joined in order are
  byte-identical to it too (13/13 both ways). 26 sentences, 0 dropped,
  0 extra. 235 balloon words; `words` field sums to 235 and matches the
  actual balloon word count.
- Balloons ≤2/panel holds: counts 1×14 panels, 2×6 panels (P3, P12, P17,
  P18, P19, P20); max 17 words in one balloon (P9, P11, P18).
- Moves non-empty 20/20 (291–717 chars). Timing span 433.37–502.37 s
  (69.0 s); frame_t inside its panel window 20/20; no overlaps (gaps
  0.0 s within a beat, 0.5 s between beats). Slowest P14/B075.1
  2.78 words/s, fastest P6/B068 4.62 words/s. Status "new visual" 20/20,
  audio_owed=true 20/20, film_frame_t set only P1/P2/P6, null 17/20.

## Consolidation_v2: copied-forward defect — half fixed, score still wrong
Fixed since the 05:30-era copy (desc_check_0513.md defect 2):
consolidation_v2.json is no longer byte-identical to v1 (sha256 above vs
v1 271b77e09042…), internal `"version": "v2"`, items updated
(frames 0.9→0.6, fresh_check 1.0→0.0 "pending v2 fresh check",
comic 0.95→0.9), `changes`/`left` rewritten for v2.
Still copied forward, builder must fix before quoting any score:
1. **raw/total do not recompute.** Stated raw=total=84.5 (the v1 number).
   Weights×done from its own items: frames 15×0.6=9, words 10×1.0=10,
   fresh_check 14×0.0=0, description 15×0.85=12.75, clock 10×0.5=5,
   comic 15×0.9=13.5, collage 10×1.0=10, noema 5×0.0=0,
   transcript 5×1.0=5, approval 1×0.0=0 → **65.25**, weights sum 100.
   84.5 must not be quoted as the v2 score; 65.25 is below the 80 gate
   until fresh_check (14 pts) and the rest land.
2. **gate/cover_note/eta_final_est are v1 text** contradicting v2 items:
   gate says "3 staging frames + 17 NEW VISUALS; visual_gate.py passed
   (fresh_check_v1.md)" while frames evidence says all 20 panels are
   Blender redraws, no panel is a player frame, and fresh_check done=0.0;
   cover_note says "film frames only for B066/B068 · 17 NEW VISUAL";
   eta says "v2 after Hadi's visual stamp…" although this is v2.
   Rewrite all three from the v2 items.

## Other defects for the builder to merge
3. **Keepout present but empty (blocking balloon placement):** every
   panel carries `keepout: []` — field present 20/20, measured boxes
   0/20 (desc_v1 carried 1–4 boxes/panel). consolidation_check exit 1
   names it. Measure keepouts on the v2 renders before lettering; do
   not copy v1 boxes, the v2 pictures differ.
4. **Beat/panel status mismatch (unchanged from 0513):**
   `beats.B066.status` = "built" while P1/P2 say "new visual" and the
   consolidation frames evidence says B066–B068 staging is a flat 2D
   fan being redrawn. Panels read as the honest one; flip the beat.
5. **Image pointer ambiguity (unchanged from 0513):** `img: p01.jpg…
   p20.jpg` on 20/20, but render_v2/ holds rNN.png/cNN.jpg (no pNN.jpg)
   and pNN.jpg names exist under panels_v1/. Point img at the v2 output
   path (or add a dir field) so a build cannot silently letter v1
   pictures.
6. **Clock still proposed, not measured:** clock_note slots are proposed
   back-to-back at 5.0 syl/s from 433.12 s, no staging slots for the
   locked order; consolidation clock done=0.5 cannot rise until takes
   land (row 10628 in its evidence).

## Curiosity
Weakest landing now: P15/B072 "trace back to one origin" — the unit's
hinge gets one 2.6 s panel after the kinds rule, with nothing keeping
the shared origin in mind through P10–P14. PROPOSED row added to
context/B072.md (UPDFCTX-U07-0613), not a counted gap.

src: plans/context/units/unit-07/desc_v2.json; plans/context/units/unit-07/consolidation_v2.json; plans/context/units/unit-07/consolidation_v1.json; plans/context/units/unit-07/TRANSCRIPT_LOCKED.md; plans/context/units/unit-07/desc_check_0513.md
