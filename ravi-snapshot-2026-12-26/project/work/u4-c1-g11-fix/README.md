# U4-C1-G11-FIX — restore head rise + CC-1/CC-2 card offsets

Fill: `unit4-build/spec-g11-fill.json` (19 entries). Live `unit4-build/spec/`
untouched (sha before/after identical, `live-spec-sha-before.txt` /
`live-spec-sha-after.txt`); fill applied only to `spec-copy/` here.
Application after C2, with the kit change declared in the fill, then C1
re-draft + gate. No Blender session (slot busy): proof is gate geometry on
the evaluated GEN dump `unit4-build/dump-gen-c01` + v3 evaluated head heights.

## Intended design (decision)

Restore the head rise; do not clearance-search the houseboat card around
tray heads.

- Unit 4's third number is height: narration B037 "speedboat points above
  it / slower houseboat points below" (reference grid), NE-2 "only the
  speedboat arrow tip/card rises". In v3 every Head rises from z 0.124 to
  its speed height (houseboat 0.822, speedboat 2.333, longship 2.384 at
  f613; `prove.log`, `facts.log`). GEN kept the Unit 3 tray pattern:
  Head/Shaft z 0.144 on every C1 frame, while pins and cards already rise.
  That mismatch is the cause REV-U4-GEN-C1 named.
- Tray design is geometrically infeasible for G11, not just tight: the
  houseboat card is 189.1 px wide (rect f613 [629 540 818 583]) and the
  tray head row spans x 451.7–865.0, y 561.5–639.4 at f613 (`facts.log`).
  The card must cross that row in projection as it rises (rect y 637–679
  at f148 to y 448–490 at f180 in the search session), and no XY offset,
  constant or ramped, clears settled ≥8 px with moving ≥0: the best
  ramped search reached settled -0.04 / moving -15.61. A card route around
  the row end is a ~0.9 u detour that breaks the card's own spot/leader.
- With heads risen, houseboat already clears (worst settled 10.0 after a
  -0.011 y nudge, moving 32.8) and the remaining failures are exactly the
  CC-1 speedboat card pairs, fixed by the CC-1 clearance-searched offset
  (0.211, -0.093). Card z never moves (z is the speed height); offsets are
  XY only, smallest |offset| with settled ≥10 px, moving ≥8 px, frame
  margin ≥4 px (`prove_g11.py` search, `prove.log`).
- C2/C3 consistency: the same design holds unit-wide. Spec Word/Head/Map
  pin channels end by f633, so XY is static after C1; tip_z keys run
  f1–1962 from the v3 dump. Extrapolated C2/C3 judge (v3 camera f681–1962,
  static GEN XY, risen head z): worst houseboat pair 28.4 px, worst
  speedboat pair 35.0 px (`check_c2c3.py`, `check-c2c3.log`). C2/C3 spec
  today has the same tray heads, so the kit rise must land before C2/C3
  are judged/locked, not only in C1.

## Proof (from PROJ)

- `python3 work/u4-c1-g11-fix/prove_g11.py` (`prove.log`): baseline gate
  G11 FAIL, 12 failing pairs, 325 pairs judged — identical to
  `draft/u4/c01/film-checks.json`. Design (GEN head XY + v3 head Z, card
  offsets) gate G11 PASS, 325 pairs judged, clear, no flags. Judged by
  `gate_u4_gen.check` itself on translated dump matrices, not a replica
  (the replica only drives the offset search and matches the gate's
  -21.7 / -4.7 / -13.1 worst values at baseline).
- `python3 work/u4-c1-g11-fix/check_c2c3.py` (`check-c2c3.log`): C2C3 OK.
- `python3 work/u4-c1-g11-fix/make_fill.py` (`make-fill.log`): fill built,
  applied to `spec-copy/`; spec census vs live spec 1257 changed paths
  (anim.json 1241, arrows.json 13, layout.json 3), undeclared paths none
  (`spec-census-diff.json`). Dump census in `prove.log`: 19 objects
  changed (13 Head z-only, Word/Rim/Glaze houseboat+speedboat XY), nothing
  else.
- Known-bads caught (`prove.log`): rise without card offset FAILs 5
  speedboat pairs; card offset without rise FAILs 8 houseboat pairs; half
  card offset FAILs 2 speedboat pairs. Both halves of the design are
  necessary; neither alone passes.

## Clearance table, 12 failing pairs (px, settled / moving, before -> after)

From `prove.log` (worst frame per class):

| card vs point | settled | moving |
|---|---|---|
| houseboat vs Head canoe | 63.4 -> 64.4 | -17.2 -> 79.8 |
| houseboat vs Head carrack | -21.6 -> 81.7 | -13.4 -> 81.7 |
| houseboat vs Head galleon | -16.4 -> 82.6 | -20.9 -> 82.6 |
| houseboat vs Head houseboat | 9.6 -> 10.0 | -10.4 -> 56.3 |
| houseboat vs Head kayak | 65.9 -> 67.0 | -19.0 -> 80.9 |
| houseboat vs Head longship | 39.1 -> 61.1 | -19.8 -> 78.4 |
| houseboat vs Head speedboat | 18.7 -> 19.2 | -9.9 -> 60.2 |
| houseboat vs Head trireme | -21.7 -> 73.7 | -4.3 -> 83.8 |
| speedboat vs Map pin galleon | -1.8 -> 60.1 | -2.3 -> 59.1 |
| speedboat vs Map pin houseboat | 4.1 -> 59.8 | 5.6 -> 61.5 |
| speedboat vs Map pin hovercraft | 1.3 -> 26.2 | -13.1 -> 8.9 |
| speedboat vs Map pin yacht | -4.7 -> 10.0 | -8.7 -> 10.0 |

All 12 pairs reach ≥8 px in both classes after the fix; worst settled
10.0 px, worst moving 8.9 px over all 325 judged pairs.

## Fill contents and application

`unit4-build/spec-g11-fill.json`: 13 `set_arrows_item_field` tip_z entries
(sparse keys f1–1962, fit tolerance 0.01 u against v3 evaluated z, settled
z per boat in `make-fill.log`), 4 `replace_channel` Word location x/y
channels shifted by the offsets, 2 `set_layout_loc_xy` rest locations.
Kit change declared in the fill (`kit_changes_needed`): arrow_layer tilts
the Vector root hub->tip (tip XY = hub+dir*length, tip z = tip_z(t)),
Length/Head x scale with |tip-hub|, tail stays at hub (G9 unchanged);
intended-differences boat-head-lift row and compare expectations updated
in the same application job. Promote rule in the fill: back up live spec,
hash-compare against `live-spec-sha-before.txt`, refuse on drift (rerun
`make_fill.py` on a fresh copy), census after apply.

## Named limits

- No Blender-evaluated risen scene: head points are GEN XY + v3 Z from
  evaluated dumps; shaft/head cone geometry under the tilt, leader thread
  ends, and shadows are judged only at application build + gate + stills.
  Must-fix classes: (a) viewer-visible — G11 pairs proven on points/rects,
  cone silhouette not judged; (b) rule — CC-1/CC-2 ≥8 px met with margin;
  (c) downstream — kit/compare changes declared, owner is the application
  job after C2 (REV-U4-C1-G11-FIX reviews this fill first).
- Dry run on `spec-copy/` refuses before judging (`dryrun.log`: no
  depsgraph reference dump beside the copy), and the kit does not read
  tip_z yet; dry-run PASS is an application-job criterion after the kit
  change, not claimed here.
- C2/C3 extrapolation uses v3 camera/drawn patterns and static XY; GEN
  C2/C3 presence is not built yet. Worst extrapolated pair 28.4 px leaves
  margin for that difference.
