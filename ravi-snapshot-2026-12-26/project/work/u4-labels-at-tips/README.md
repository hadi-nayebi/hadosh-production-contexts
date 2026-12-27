# U4-LABELS-AT-TIPS — labels at arrow tips, houseboat below, no leader fan

Fill: `unit4-build/spec-rows-labels-tips-fill.json` (105 entries), applied
only to `spec-copy/` here, on top of the G11 fill
(`unit4-build/spec-g11-fill.json`, risen heads + CC card offsets; not
duplicated). Live `unit4-build/spec/` was not written by this job: sha
before/after (`live-spec-sha-before.txt`, `live-spec-sha-after.txt`)
differ only in `camera.json` (sibling C2 work during the job); every file
this fill binds (anim, layout, leaders, intended-differences) is
unchanged. Application after G11 + its kit tip_z change, then re-draft,
gate and stills. No Blender session: proof is gate geometry on evaluated
dumps (GEN C1 f1-680, GEN C2 f681-1298, static positions + v3
camera/presence f1299-1962 for unbuilt C3) with G11 risen heads.

## Census before (G11 design, labels on the front plane)

From `census.log` and `prove.log` (every card rect vs every Head/Map pin,
settled/moving gate classes, viewer-visible frames only):

- Labels sit far from their tips: centre-to-anchor distance at f680 and
  f1501 runs 60-153 px before (houseboat 60, speedboat 153, carrack 132,
  longship 83); gap from card to own anchor 16.6-68.3 px, except longship
  over its own pin: settled -0.6 px. That is the one settled
  label-over-head failure; the other 9 of 10 failing pairs are moving
  overlaps in the camera exit sweep f1881-1902 (galleon, yacht,
  hovercraft, cutter cards).
- Leader fan: 13 B039 fine leaders drawn f619-1962 (1355 frames with
  >=10 drawn, 1374 with >=5), each from a Map pin in the tip cluster to a
  front-plane label; at f1501 mean length 145 px, max 549 px
  (speedboat, whose pin stays at the tray datum). Early leaders (copper
  line, houseboat/carrack threads) draw only f1-17.
- Houseboat label before: centre (724,562) at f680, below the tray
  arrows already in the early stage, but 60 px from its tip with a fine
  leader to the pin.

## Design

Same Word/Rim/Glaze objects, matured (Hadi 18:38; ChatGPT U4 R2
`work/chatgpt-ref/stills/sheet-u4.png` shows the same arrangement):
each label centre moves into its arrow tip's depth plane, beside the tip
(anchor = pin XY, z = max(pin z, risen head z); speedboat anchor z is
its risen head, its pin stays at tray datum). Placement searched
(`design.py`, `design.log`): clearance >=10 px at f680 to every Head/Map
pin, >=6 px to placed labels, frame margin >=4 px, own-anchor gap
8-24 px (houseboat <=32 and below its anchor), no overlap in the camera
exit sweep f1855-1925, outward-from-hub preference. Scale multiplies by
the depth ratio (1.195-1.546 per boat) so screen size and cap px are
preserved at tip depth (unscaled cap would fall to 12.3-15.9 px, under
the 18 px floor; front-plane cap is 19.03 px). Ramp: 11 static boats
step at f21 while hidden (location keys are CONSTANT f1/f21, grow
entrance then happens at the tip); houseboat/speedboat ramp linearly
over their existing settle segment f526-613, so their early journey and
the G11 clearance there are untouched. The 13 fine leaders are removed:
with the label at the tip, the shaft hub->tip carries the association
(leader-only-when-needed); early threads/copper line f1-17 kept.

## Proof (from PROJ)

- `python3 work/u4-labels-at-tips/census.py` (`census.log`): census
  above, leader count runs before.
- `python3 work/u4-labels-at-tips/design.py` (`design.log`): placements,
  worst min_clear680 10.0, max centre-anchor dist 107 px (longship,
  pushed out by the exit-sweep constraint; own_gap 23.2).
- `python3 work/u4-labels-at-tips/make_fill.py` (`make-fill.log`): fill
  built, G11 + fill applied to `spec-copy/`; census vs live+G11: 93
  changed paths (anim.json 78, layout.json 13, leaders.json 1,
  intended-differences.json 1), undeclared paths none
  (`spec-census-diff.json`).
- `python3 work/u4-labels-at-tips/prove.py` (`prove.log`): PROVE OK.
  AFTER total failing pairs 0 (before 10); worst settled 9.7 px
  (runabout), worst moving 0.6 px (speedboat, exit sweep); every card
  settled >=9.7 px from every Head/Map pin. Centre-to-anchor at f680
  and f1501: 30-107 px after (trireme 30, coracle 31, kayak 32,
  galleon 33, speedboat 35, hovercraft 37, yacht 49, houseboat 46,
  cutter 43, longship 107, carrack 90, runabout 61, canoe 67);
  own-anchor gap 8.2-23.7 px. Label-label worst f>=21 is 0.0 px
  (longship/speedboat, exit sweep f1887); settled stage worst 6.1 px
  (carrack/speedboat f603). The -0.8 px hovercraft/speedboat overlap at
  f3 is the pre-existing opening flash, unchanged before/after.
- Houseboat after: rect [614,532,802,575] at f680, rect top 532 vs
  anchor y 508 (below_by 24 px), centre_y 553, max head y 497: the
  label sits below its tip and below every head, as in the reference.
- Leaders after: fine leaders 13 -> 0; kept leaders are the 3 early
  items (copper line, houseboat/carrack threads, f1-17). No fan at
  f1501 or any frame f619-1962.
- Known-bads caught (`prove.log`): before front-plane design FAILs 10
  pairs with longship over own pin named; planted houseboat label on
  cutter head FAILs settled -21.0 px by name; planted centre fan (13
  fine leaders, mean 145 px at f1501) FAILs the no-fan rule.

## Fill contents and application

105 entries: 78 `replace_channel` (Word location/scale x/y/z per boat,
was_sha256 binds post-G11 channels for houseboat/speedboat), 13
`set_layout_loc_xy` rest locations, 13 `remove_leaders_item` (fine
leaders), 1 `add_difference` (labels-at-tips-no-fine-leaders). No kit
change beyond G11's tip_z: Word channels and leaders more_items are
existing builder routes. Promote rule in the fill: apply G11 first, back
up live spec, hash-compare against `live-spec-sha-before.txt` (expect
the camera.json sibling drift named above; rerun `make_fill.py` on a
fresh copy if any bound file drifted), census after apply.

## Named limits

- No Blender-evaluated labels-at-tips scene: rects are Rim bbox corners
  from the GEN blend/props library projected through evaluated cameras;
  cone silhouettes, shadows and text rendering are judged at application
  build + gate + stills. Must-fix classes: (a) viewer-visible — clearance
  proven on rects/points, silhouette not judged; (b) rule — >=8 px
  settled met with worst 9.7, leader rule met by removal; (c) downstream
  — apply order and intended-difference declared, owner is the
  application job after G11 (REV-U4-LABELS-AT-TIPS reviews this fill).
- C3 (f1299-1962) uses static GEN positions + v3 camera/presence; GEN C3
  is not built. Settled geometry is identical f680-f1855 (static camera),
  so the margin is the exit sweep, judged every frame f1855-1925.
- Dry run on `spec-copy/` refuses before judging (`dryrun.log`: no
  depsgraph reference dump beside the copy, same as G11; kit does not
  read tip_z yet). Dry-run PASS is an application-job criterion after
  the G11 kit change, not claimed here.
- Longship (107 px) and carrack (90 px) labels sit farther from their
  tips than the rest: the exit-sweep no-overlap constraint and label
  crowding at the top of the map force it; own-anchor gaps stay
  23.2/10.3 px and association is by the shaft. Stills at application
  are where Hadi judges whether that reads.
