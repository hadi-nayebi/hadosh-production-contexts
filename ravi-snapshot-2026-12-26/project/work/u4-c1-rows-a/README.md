# U4-C1-ROWS-A: Unit 4 C1 rows OG-4 OG-6 NE-7 BC-1 BC-2 NE-2

Fill: `unit4-build/spec-rows-A-fill.json` (512 rows). U4-SPEC-MERGE applies it with its own `apply_rows_a`. This job never writes `spec/`.
All values are read from the v3 Blender-evaluated dump, the current spec, the Unit 3 GEN spec, and word frames re-proved from the take WAVs (`rows_a_lib.word_frames`: onset residual 0 or 1 frame). Logs: `build.log`, `check-live.log`, `check-probes.log`, `consumer-proof.log`, `census.log`, `gap-diff.log`.

## Values
- **BC-1 / NE-7.** Focus enters on the boat's word and eases over 20 frames (AUTO_CLAMPED; Unit 3 GEN precedent for this asset). Speedboat: focus at the join → context by 21; focus from 216 ('speedboat') to 535 (B039 onset), context by 555. Houseboat: focus from 277 ('houseboat') to 338 (B038 onset), context by 358. Both start at the Unit 3 join value (focus). Keyed materials: edge and line on both boats, plus the arrow sheen materials named in `arrows.json` (shaft pieces and head), so the arrow follows focus. That adds 150 look params.
- **BC-2.** Each tablet's keys are its boat's focus keys: full cream = focus, the v3 dim tablet colour = not focus. Shared boats join at cream (the Unit 3 end) and dim by 21. The cutter stays dim.
- **OG-4.** The pulse glow peaks at word + 4 (kit PEAK_AFTER_WORD): f189 on 'speed' 185, and f447 on 'Speed' 443. The whole pulse (glow keys, ring scale keys, hide runs) moves rigidly by -39 and -23 from the current spec.
- **OG-6.** One grid size factor of 0.459 for the 38 speed-grid lines (the Parallel lines plus the two principal axis lines), set as a static delta_scale along each line plus a pitch delta_location in the parent. That brings the worst graphics-safe margin over every C1 pose from -408.1 px to 0.21 px. The ring's in-plane radius scales by the same factor.
- **NE-2.** `Map pin | speedboat` z: the keyed channel becomes a static value of 0.0350, equal to Unit 3 GEN's static z. Layout z matches. The card lift (RD-J28) belongs to ROWS-B and is already merged.

## Proof
- `check_rows_a.py`: every row FAILs on the current spec and PASSes with the fill (6/6).
- `--probes`: 18/18 known-bad mutants and hostile inputs caught.
- `consumer_proof.py`: the merge's own applier produces the same spec as the check's applier, and all rows pass on it.
- Rule 11 dry run: the gap list for the spec with the fill overlaid is identical to the current spec's, both full and over C1 (`gap-diff.log`). The fill adds no gap.

## Named limits (rule 12)
- **OG-6 dissolve not met.** The prop lines are Emission-only, so their ends are hard. The fill keeps them inside the safe frame, but the end-dissolve needs the kit grid fade on these lines. Owner: U4-KIT-GRID-AXES.
- **OG-6 factor is static for the whole unit.** In C2 the B045 axis heads and depth cues sit at the old axis ends, and the C2 camera differs. C2 must use the same factor or its own keys. Owner: U4-C2-ROWS.
- **BC-1/BC-2 keys after C1 are the v3 keys, carried unchanged.** The first v3 key after C1 now ramps from the C1 end state. C2 colour/tablet keys need remapping. Owner: U4-C2-ROWS.
- **The sheen arrow materials are missing from u4_props.blend.** This gap already exists: L2c reports it before this fill. The new sheen look params need those materials. Owner: U4-SPEC-MERGE.
- **B039 brighten dropped.** BC-2 removes the v3 all-tablets brighten on "every vessel" (B039). Taste call for Hadi on the draft.
- **Not mine:** the pin x-rotation in v3 may be camera-tuned. The SO-1 rise now lands under "The speedboat points above it".
