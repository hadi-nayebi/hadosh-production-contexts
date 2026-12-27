# U4-LABELS-AT-TIPS-REDO — placements stand, re-proved on exact geometry

Fill: `unit4-build/spec-rows-labels-tips-fill.json` (entries 105), applied
only to `spec-copy/` here, on a fresh copy of live spec plus the G11 redo
fill (`unit4-build/spec-g11-fill.json`). Live `unit4-build/spec/` untouched:
sha lists before/after identical. No Blender session.

## What changed vs the first job

Nothing in the placements. The first proof judged hybrid heads (GEN XY +
v3 raw head z); REV-U4-LABELS-AT-TIPS must-fix was that this is not the
declared kit geometry. The G11 redo chose the head-origin datum geometry
(`work/u4-c1-g11-fix-redo/geometry.py`), which matches the hybrid proof
points, so this redo re-proves the same placements on that exact geometry
and rebuilds the fill on the fresh basis. Census (`census.log`): derived
off/scale equal design.json for all 13 boats; Word channels vs the first
job's spec-copy differ only in source/fix strings (differing beyond
source/fix 0); layout/leaders identical; arrows now carry head_z items
13 and tip_z items 0, where the first basis carried tip_z.

## Exact geometry judged (`labels_exact.py`, `prove.log`)

Head origin H(t) per frame f1-1962: XY = hub + dir x q(t) x
(length - head_len), q from GEN Head XY radial distance (C1/C2 dumps,
static after), head_len from plan_arrows (0.153, canoe/kayak 0.1264,
houseboat/speedboat/cutter 0.0959), z = piecewise linear head_z keys read
from the G11 redo fill entries. Formula H XY vs GEN head XY max diff
0.000000 u; linear head_z vs v3 raw head z max diff 0.009828 u. Map pin
points, card rects, camera and drawn patterns as in the first job, so the
Head point is the only changed input.

## Proof (from PROJ)

- `python3 work/u4-labels-at-tips-redo/prove.py` (`prove.log`): PROVE OK
  placements stand. BEFORE total failing pairs 10, AFTER total failing
  pairs 0, AFTER worst settled 9.7, worst moving 0.6. Per label worst
  settled: runabout 9.7, canoe 9.9, kayak 9.9, carrack 10.0, houseboat
  10.0, speedboat 10.0, galleon 10.1, coracle 10.1, hovercraft 10.8,
  cutter 10.8, yacht 11.1, trireme 15.3, longship 22.8. Per label worst
  moving: speedboat 0.6, houseboat 3.7, cutter 7.7, coracle 8.2,
  hovercraft 8.2, trireme 8.8, canoe 10.0, kayak 10.0, carrack 10.0,
  runabout 10.3, yacht 10.7, galleon 10.2, longship 23.0.
- Hovercraft label vs own head: exact settled 19.8, moving 19.1; hybrid
  settled 19.8, moving 19.1; old declared tilt settled -2.2, moving
  -13.0 (the must-fix pair, now a known-bad).
- Exit sweep f1855-1925 worst 0.6 (speedboat vs Map pin longship),
  then 3.7, 7.7, 8.2, 8.2: no overlap in the sweep.
- Houseboat below: rect top 532, anchor y 508, below_by 24px, max head
  y 497.
- Label-label worst f>=21 is 0.0 (longship/speedboat, exit sweep);
  settled stage worst 6.1 (carrack/speedboat). The -0.8 hovercraft/
  speedboat overlap at f3 is the pre-existing opening flash, unchanged.
- Leaders: fine leaders before 13 after 0; kept copper line and
  houseboat/carrack threads. f1501 fine leaders drawn 13 mean length
  145px max 549px before; after 0 drawn.
- Known-bads in `prove.log`, all FAIL by name: BEFORE front-plane FAIL
  pairs 10; old declared tilt total failing pairs 6 (hovercraft own
  head -2.2 settled, houseboat pairs, trireme/yacht moving); planted
  houseboat-on-cutter-head worst settled -21.0; planted centre fan
  13 fine leaders mean 145px.
- `python3 work/u4-labels-at-tips-redo/make_fill.py` (`make-fill.log`):
  entries 105, census changed paths 93 (anim.json 78, layout.json 13,
  leaders.json 1, intended-differences.json 1), undeclared paths [].
- `python3 work/u4-labels-at-tips-redo/census.py` (`census.log`):
  CENSUS OK, entry ops replace_channel 78, set_layout_loc_xy 13,
  remove_leaders_item 13, add_difference 1.

## Fill contents and application

Same entry shape as the first fill, rebuilt on the fresh basis: apply
spec-g11-fill.json first (its kit head_z change included), then this fill;
was_sha256 binds post-G11 channels. Promote rule in the fill: back up
live spec first, hash-compare against `live-spec-sha-before.txt` here and
refuse on drift (rerun make_fill.py on a fresh copy instead), census
after apply.

## Named limits

- No Blender-evaluated labels-at-tips scene: rects vs Head/Map pin points
  (the gate G11 points); cone silhouettes, shadows and text rendering are
  judged at application build + gate + stills, owner the application job
  after the G11 kit head_z change. The exact tip point T = H + head_len
  along the axis is printed per boat in `prove.log` (anchor-tip and
  gap-tip columns) for that stills judgment; it is not a gate point.
- C3 frames use static GEN positions + v3 camera/presence; GEN C3 is not
  built. Settled geometry is static across the settled stage, so the
  margin is the exit sweep, judged every frame f1855-1925.
- Dry run on `spec-copy/` refuses before judging (`dryrun.log`: no
  depsgraph reference dump beside the copy, same as G11; kit does not
  read head_z yet). Dry-run PASS is an application-job criterion after
  the G11 kit change, not claimed here.
- Longship and carrack labels sit farther from their anchors than the
  rest (centre-anchor 107 and 90 at f680 in `prove.log`): exit-sweep and
  crowding constraints from the first design, unchanged; Hadi judges at
  application stills.
