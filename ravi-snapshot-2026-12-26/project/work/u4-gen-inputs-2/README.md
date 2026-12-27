# U4-GEN-INPUTS-2 — redo of U4-GEN-INPUTS (REV-U4-GEN-INPUTS must-fix one and two) + Z-axis decision

Edited rows in work/u4-gen-inputs/items_c1.py (Z-AXIS, PA-1, MU), items_c23.py (PA-3), items_taste.py (U4-47);
write_decisions.py header (job id, retimed chunks). Regenerated unit4-build/GEN-INPUTS-DECISIONS.md +
gen-inputs-decisions.json; validator PASS (validate.log). unit4-build/assets/groups.json first note updated
(Z decided). Pre-edit copies: before/. All commands from PROJ.

## GEN edit list (new 1962-basis edits only)
`python3 work/u4-gen-inputs-2/retime_plan.py` -> retime_plan.log (uses kit/retime_scene.py order_from_pauses).
Edits [[119, -9], [1290, -3]]: n_orig 1962, n_new 1950, seconds 65.0.
Chunks: C1 build 1-680 -> retimed 1-671; C2 build 681-1298 -> retimed 672-1286; C3 build 1299-1962 -> retimed 1287-1950.
Voice cuts: samples 190400-204800 (14400 samples) and 2064000-2068800 (4800 samples); voice samples removed 19200.
Bed: in-point 8574735, length samples 3120000, one continuous run. Unit 5 in-point shift -19200 samples = -0.4 s.
Route: build + compare on the 1962 basis vs v3 unchanged; then kit/retime_scene.py with that pause list on a COPY
of each built chunk blend; drafts/assembly from the copy. No render.json scene_props.
Known-bad: appending the old-basis edit [1685, 28] gives n_new 1978 (retime_plan-known-bad.log), i.e. a double apply.

## PA-1 cut point P=119 (drop 120-128): strict stillness NOT provable in v3
`python3 work/u4-gen-inputs-2/cut_jump.py 96 133` -> cut_jump.log; `movers.py 120 129` -> pa1-movers.log.
v3 has no strictly still span in f97-133: camera constant from f98 (cam 0), flips 0, colour 0, but visible objects
move every frame. Speed-grid members (SO-1 delays them to the B037 onset in GEN) are reported apart.
Smallest non-grid jump between kept frames: P=119: nongrid max_px 1.06 (Ink | SPEEDBOAT label drift),
max_rel_scale 0.010 (Arrowhead.003). Lower P picks up the B038 card growth; higher P the B038 Plumb line and the rise.
The GEN dump must re-prove strict stillness for this cut with the same scripts; otherwise P is re-picked inside
f97-133 (dropped frames before the speed grid) from the GEN dump before the retime.
Voice window: samples 190400-204800 max -240.0 dBFS (pa1-measure.log).
Known-bad: `cut_jump.py 113 124 --plant` (move of visible non-grid Porcelain pin.089) -> max_px 10.96 for P=115..124 (cut_jump-known-bad.log).

## PA-3 measured on the 1962 basis: gap 1.70 s -> trim to 1.60 s at P=1290
`python3 work/u4-gen-inputs-2/measure_pause.py 43.3` -> pa3-measure.log: at -38 dBFS offset 42.47 s, onset 44.17 s, gap 1.70 s;
at -35 dBFS gap 1.71 s; the stricter readings (gap 1.59 s at -40 dBFS) end on an isolated click at 42.58 s, not speech.
Cut window strictly still in v3: pa3-still.log f1291-f1294 movers 0, flips 0, cam 0; cut_jump-pa3.log P=1290 max_px 0.00.
Voice window samples 2064000-2068800 max -240.0 dBFS.

## U4-47
No edit: the B047 pause is already in the 1962 basis (1962-basis frame 1673 -> retimed 1661; old-basis number 1685).
Rev census after the redo: count_outside 0 (rev-census-after.log).

## Z-AXIS (coordinator decision)
Single Z = v3 story asset 'B036 | Speed axis' (first drawn f58 at the hub); kit grid z_axis false.
