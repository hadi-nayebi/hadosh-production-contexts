# REV-U4-C1-G11-FIX — verdict: shortcut (1 must-fix)

Reviews U4-C1-G11-FIX fill + proof (`work/u4-c1-g11-fix/`,
`unit4-build/spec-g11-fill.json`). Independent probes:
`probe.py`/`probe.log`, `probe2.py`/`probe2.log` (gate_u4_gen.check itself
on translated dump-gen-c01 matrices, f1-680; heavy runs under cpulock).

## What holds (verified independently)

- Design direction is right: Unit 4's third number is height (B036
  "pointing straight up from the tray", B037 speedboat above / houseboat
  below; NE-2 "only the speedboat arrow tip/card rises", pin stays).
  GEN Head z is 0.1442 on every C1 frame for all 13 boats; v3 heads rise
  0.124 -> per-boat speed height (houseboat 0.822, speedboat 2.333,
  longship 2.384 at f613).
- Tray infeasibility: houseboat card 189.1 px wide at f613, tray head row
  x 451.7-865.0 / y 561.5-639.4; my constant-offset search (0.02 grid,
  +/-0.60 u) best settled -7.93 / moving -16.60 px. No constant XY route.
- Baseline gate G11 FAIL 12 pairs + 1 flag, identical pairs/values to
  builder. Hybrid design (GEN head XY + exact v3 head Z + offsets
  houseboat (0,-0.011), speedboat (0.211,-0.093)) PASS, 0 failing,
  0 flagged; worst settled 10.0 px, worst moving 8.9 px over all cards.
  Fitted tip_z as head z (linear interp) also PASS.
- Known-bads FAIL by name: rise-only 5, offset-only (tray) 8, half
  offset 2.
- tip_z fits: 13 boats, 16-22 keys f1-1962, max error vs v3 evaluated
  head z <= 0.009828 u (runabout f543), fit_max_err fields exact.
- Card offsets XY only: fill channel deltas exactly the offsets on
  co/hl/hr values, frame deltas 0, no z channel entry, layout loc delta
  z 0.0; Rim/Glaze are Word children; Word parent scale 1, no rotation,
  so channel delta = world delta.
- Census exact: spec-copy vs live-at-build = 13 arrows tip_z additions,
  4 anim channels (Word houseboat/speedboat location 0/1) key values +
  fix/source, 3 layout loc values; nothing else. Fill entries 19
  (13 set_arrows_item_field, 4 replace_channel, 2 set_layout_loc_xy);
  was_sha/was still match live spec; live tip_z absent.
- C2/C3 moved-card extrapolation reproduced: houseboat worst 28.4 px,
  speedboat 35.0 px (f681-1962, static XY, v3 camera). Spec Word/Head/
  Map pin channels end by f633/f626/f626.

## MUST-FIX 1 (a+c): proof geometry is not the declared build geometry

The proof judges Head points at GEN tray XY with v3 head Z. The fill's
declared kit change builds something else: Vector root tilts hub->tip,
tip = (hub.xy + dir*length, tip_z(t)), Head location x =
q(t) * (|tip-hub| - head_len). Under that geometry the Head origin moves
outward in XY (f613 shift vs GEN: houseboat 0.0266 u, speedboat
0.0663 u, longship 0.1027 u, galleon 0.0520 u) and its z sits below
tip_z (f613 houseboat 0.756 vs v3 head 0.822; speedboat 2.240 vs 2.333;
longship 2.240 vs 2.384), because tip_z values are v3 HEAD z used as TIP
z. Judged by gate_u4_gen.check with plan head_len (incl. overlap shrink
0.0959 houseboat/speedboat/cutter) and q from GEN head radius:

- DECLARED-KIT-GEOM fitted tip_z + offsets: G11 FAIL 5 pairs —
  houseboat vs longship settled -17.5 f187 / moving -20.2 f183;
  houseboat vs houseboat -10.7 f207 / -16.7 f235; houseboat vs speedboat
  moving -20.9 f223; houseboat vs cutter settled 4.8 f207 / moving
  -11.7 f213; trireme vs hovercraft settled -5.6 f633 (a new pair).
- Correcting tip_z so Head z equals fitted v3 head z still FAILs 4 pairs
  (houseboat vs longship -11.3, vs houseboat -3.8, vs speedboat moving
  -18.9, vs cutter settled 5.5): the XY shift alone breaks it.

So application as declared rebuilds the defect the fill claims to fix
(viewer sees the houseboat card over heads f183-238; downstream kit/
compare work would be built on a PASS that does not describe the build).
Also unspecified in the declaration: tip_z key interpolation (the RDP
fit assumes linear; kit must state and proof must use the same).

Redo scope (exactly this): choose one geometry and prove THAT —
e.g. kit places Head origin at the proven point (XY datum + z), or
re-derive tip track / re-search offsets under the tilt geometry — with
plan head_len, q(t), stated tip_z interpolation, gate G11 PASS all
pairs settled >=8 / moving >=0 (search target moving >=8 as before),
known-bads still FAIL, C2/C3 moved-card extrapolation redone on the
same geometry. Lesson written to section_zero_unit_upgrade card
clearance line.

## Archive

- make_fill census allowed-prefixes (any anim channel / map_arrows item
  field / Word layout) are broader than the 19 entries; exact census
  above shows only declared paths, so no wrong data passed. Tighten in
  redo or leave; disposition lesson (same skill line covers proof
  geometry; census prefix noted here).
- README ramped-offset search best (-0.04/-15.61) has no stored log;
  constant-offset infeasibility independently confirmed. Dropped.
- Houseboat location-x replace_channel is a zero-delta entry; harmless.
  Dropped.

## Application criteria (after redo passes review)

1. Live spec has drifted since sha-before (DECISIONS-APPLIED.json,
   camera.json, intended-differences.json — DOF decisions); promote
   rule will refuse: rerun make_fill on a fresh copy, re-census.
2. Kit arrow_layer change + intended-differences boat-head-lift row +
   compare_gen_u4 risen expectations in the same job; tail at hub
   (G9: Shaft origin == hub every drawn frame), ANIM_ALLOWED/rest_pose/
   anim_problems for the risen rig, leaders ride Head.
3. Built-scene proof: dump gate G11 PASS + G9 PASS on C1, dry-run PASS,
   stills for cone silhouette/shadows/leader ends (named limit stands).
4. C2/C3: rise lands before C2/C3 judged/locked; gate all cards on the
   built C2/C3 dump (extrapolation covered only the two moved cards).
