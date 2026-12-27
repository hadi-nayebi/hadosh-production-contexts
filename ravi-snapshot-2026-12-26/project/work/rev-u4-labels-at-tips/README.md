# REV-U4-LABELS-AT-TIPS — verdict: shortcut (1 must-fix, inherited G11 geometry)

Reviews U4-LABELS-AT-TIPS (code-done 19:20 EST Dec 26 2026), fill
`unit4-build/spec-rows-labels-tips-fill.json` (105 entries), evidence
`work/u4-labels-at-tips/`. Independent probe `probe.py`/`probe.log` +
builder prove rerun (`prove-rerun.log`, byte-identical to builder
`prove.log`), heavy runs under cpulock --job REV-U4-LABELS-AT-TIPS.

## What holds (verified independently, on the builder's hybrid geometry)

- Census: 105 entries = 78 replace_channel (13 boats x location/scale
  xyz) + 13 set_layout_loc_xy + 13 remove_leaders_item + 1
  add_difference. Spec-copy leaders: live items 3 / more_items 13 ->
  copy 3 / 0; kept = copper line + houseboat/carrack threads (f1-17);
  13 B039 fine leaders removed, no fan at f1501 (before: 13 drawn,
  mean 145 px, max 549 px). Live spec hashes now == live-spec-sha-after
  (only camera.json sibling drift during the job, as declared).
- Clearances (hybrid heads): BEFORE 10 failing pairs (longship settled
  -0.6 over own pin; 9 moving exit-sweep), AFTER 0 failing, worst
  settled 9.7 px (runabout/coracle pin f1299), worst moving 0.6 px
  (speedboat/longship pin f1884, >0). Own-anchor gap 8.2-23.7 px,
  centre-anchor 30-107 px at f680/f1501.
- Houseboat below: rect [614,532,802,575] f680, top 532 vs anchor
  y 508, below max head y 497. Label-label settled worst 6.1 px
  (carrack/speedboat f603+), exit sweep touching 0.0 px f1887 (no
  overlap), opening-flash -0.8 px f3 pre-existing unchanged.
- Scale/cap: scale x1.195-1.546 = depth ratio; unscaled cap would be
  12.3-15.9 px (under 18 floor), scaled cap preserves front-plane
  19.03 px; rect heights 42-44 px preserved.
- Ramp: 11 boats CONSTANT location step f21 while scale ~1e-5 (drawn
  opening flash f1-16 shrinks to 0 by f17, grow entrance f604+ at tip;
  cutter single f21 key, first drawn f619). Houseboat/speedboat linear
  f526-613 settle segment, early journey untouched.
- Plants caught: builder known-bads (before-design 10 pairs,
  houseboat-on-cutter -21.0 settled, centre fan); my plant
  houseboat-at-cutter-offset worst settled -21.6 px.

## MUST-FIX 1 (a+c): labels proof inherits the G11 proof-geometry flaw

`labels_common.Basis.world()` judges Heads at GEN tray XY + v3 head Z,
and anchors are pin XY + max(pin z, risen head z) — exactly the hybrid
REV-U4-C1-G11-FIX (19:08, before this code-done 19:20) proved is NOT
the declared kit geometry (Vector root tilts hub->tip, Head inset by
plan head_len, q draw-on, tip_z = v3 head z). The fill's apply order
("after spec-g11-fill + kit tip_z change") therefore applies a PASS
that does not describe the build.

Judging the AFTER labels against declared-kit tilt heads (my probe,
same kit_pos formula as REV-U4-C1-G11-FIX, all f1-1962): 4 settled +
6 moving failing pairs. Most are the G11 houseboat-card pairs already
owned by the redo (houseboat vs longship settled -17.5 f187, vs own
head -10.7 f207, vs speedboat moving -20.9 f223 — label not yet
ramped), but one is labels-specific and new: hovercraft label vs its
own tilt head settled -2.2 px f1856 / moving -13.0 f1899 (hybrid:
+10.8/+8.2). Anchors also sit 0.076-0.202 u in XY from the tilt tip
at f680, so "label at its tip" placement/depth/scale were derived
from a datum the tilt build does not produce.

Redo scope (exactly this, after U4-C1-G11-FIX-REDO geometry lands and
passes its review; no redesign needed before that):
1. Re-prove on the redo's exact built geometry (head XY/Z per frame,
   stated tip_z interpolation, plan head_len, q): all 13 labels
   settled >=8 / moving >=0 vs every Head/Map pin, houseboat below,
   label-label, exit sweep.
2. If redo chooses tilt: re-anchor placements to the actual tip,
   re-search at least hovercraft (and any pair the re-proof fails),
   re-derive scale/depth, rerun make_fill + census (was_sha binds
   post-G11 channels; live drift refusal already in promote rule).
   If redo chooses Head-origin-at-proven-point (hybrid-matching),
   re-proof alone suffices and placements stand.
3. Application criteria unchanged: gate + stills on built scene
   (cone silhouettes/shadows), C3 built dump when it exists.
Lesson folded into section_zero_unit_upgrade card-clearance line
(dependent fills inherit the basis geometry flaw).

## Archive

- Longship 107 px / carrack 90 px centre-anchor (own-gap 23.2/10.3):
  exit-sweep + crowding forced; association by shaft; Hadi judges at
  application stills. Named limit accepted, dropped.
- Label-label 0.0 px touching f1887 exit sweep: moving, no overlap,
  frames judged; stills at application. Dropped.
- C3 f1299-1962 static positions + v3 camera: named limit, owner
  application/C3 build. Dropped.
