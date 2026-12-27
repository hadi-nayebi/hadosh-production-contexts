# Unit 4 continuity audit (Dec 26, 2026)

Read-only prep the first Unit 4 build consumes. Evidence:
audit.py, known-bad.log, run.log, rerun.log (diff-empty), join.csv
1008 rows. No Blender, spec, pins or delivery touched.

## Method

The joined film runs Unit 3 into Unit 4. Compare Unit 3 GEN end
frame 4084 with Unit 4 source frame 1, drawn keys only (pres>0,
basis max>1e-3, finite), CAMERA excluded from the object census
and judged by active-camera role. Judged = common exact-name keys
with position, basis-ratio and object-colour deltas; named
unjudged = only-before VANISH plus only-after APPEAR, every one
named in join.csv and run.log. CONTINUOUS is pos_tol 0.0100 and
scale_tol 0.0500; the reference join is exact, so the thresholds
only separate exact from jumped.

Known-bad first, plants through classify()+judge() together:
planted boat jump JUMP-POSITION, sign vanishing VANISH, card
shrink JUMP-SCALE, shaft move+grow JUMP-POSITION+SCALE, grid
APPEAR, NaN and string NONFINITE, lowercase sign near-miss named
VANISH, extra Arrowhead.099 judged JUMP-POSITION. Locked
reference join Unit 2 end into Unit 3 start through the same
path: census source 945 judged 863 named_unjudged 82 difference
0, drawn_before 904 drawn_after 904, CONTINUOUS 863, jump_total
0, pos_max 0.0000, col_max 0.0000, camera delta 0.0000. Its
only-before 41 and only-after 41 are renamed counterparts and
new origin rigs, named in known-bad.log.

## Findings

Join census source 1008 judged 912 named_unjudged 96 difference
0; drawn_before 953 drawn_after 967 common 912 only_before 41
only_after 55. Verdicts CONTINUOUS 825, JUMP-POSITION 39,
JUMP-POSITION+SCALE 27, JUMP-SCALE 21, VANISH 41, APPEAR 55;
jump_total 87, pos_max 0.6778, col_max 0.0000.

- Camera and workshop are exact: camera_pos_delta 0.0000,
  camera_mat_delta 0.0000 (active camera name changes, pose does
  not), camera_step_before 0.0000, camera_step_after 0.0001;
  workshop keys 665 common 665 continuous 665; light_common 1
  light_continuous 1, Window wash. The join is staged as a
  continuous shot, not a cut.
- Sign vanishes whole: sign keys 12 common 0 vanish 12,
  including B007 | LANGUAGE MODELS and the Models family. This
  is the sign absence the sign audit already decided; at the
  join it reads as the sign popping out of a continuous shot.
- The arrow system resets inside that continuous shot: arrow
  keys 83 common 51 continuous 0 jump 51 vanish 18 appear 14.
  Every common shaft, head, length and leader jumps; worst
  Shaft | galleon pos 0.6778. Arrowheads vanish under boat
  names and appear renamed Arrowhead.002 onwards. Leader
  threads jump with the rest.
- Cards shrink at the join: card keys 79 common 79 continuous
  58 jump 21, all JUMP-SCALE at fixed position, ratio 0.8211 to
  0.9454 (Glaze, Rim and Word rows for the same boats).
- Grid representation swaps: grid keys 32 common 0 vanish 2
  appear 30. The Unit 3 origin grid leaves and tray divisions,
  Major axis and study rigs are already drawn at frame 1,
  before the speed grid's story moment.
- Pins and rigs jump with the arrows: rig jump 5, other jump
  10 (Map pin and Porcelain pin rows), near-miss keys 2
  continuous 2 (dictionary signatures, named).
- Object colour never changes across the join: col_max 0.0000
  over all common keys. Look continuity is exact where objects
  stay; the discontinuity is position, scale and presence.

## Decisions for U4-GEN-INPUTS

1. GEN starts from the Unit 3 end camera pose, workshop and
   light exactly; the GEN join check re-proves camera and
   workshop deltas 0.0000 against the Unit 3 end state.
2. Restore the sign family at its Unit 3 place, drawn from
   frame 1; no sign pop at the join (sign audit decision,
   join evidence here).
3. Arrow state at frame 1 either matches the Unit 3 end arrow
   state and animates to the Unit 4 tray state, or the reset
   is declared to Hadi as a unit-boundary cut. Silent reset
   inside an exact camera/workshop shot is not carried.
4. Card scale at frame 1 matches Unit 3 end scale, then
   settles to kit label scale on screen, or the shrink is
   declared with the arrow reset in decision 3.
5. Tray grid continuity declared: divisions drawn at frame 1
   are the tray grid continuing, or they build in after the
   join; speed-grid members still wait for their story moment.
6. Map pins and porcelain pins follow the arrow decision:
   they move with the arrows on screen, never jump alone.
7. GEN object names stay stable across the join; renamed
   counterparts (arrowheads) are one named family, not a
   vanish plus an appear.

## Named limits

- One frame each side of the join; motion either side is the
  camera-motion and motion-grammar audits' scope.
- Object colour only; material look is the material audit's
  scope. FONT geometry is not in the dump; label rows judge
  transform only.
- Renamed counterparts are named vanish/appear, not matched;
  a rename with a jump inside it is not measured here.
- Rotation-only change at fixed position and basis ratio
  would read CONTINUOUS; no such family is claimed judged.
- Drawn means pres>0 with basis max>1e-3; a drawn object held
  under that basis reads absent on that side.
