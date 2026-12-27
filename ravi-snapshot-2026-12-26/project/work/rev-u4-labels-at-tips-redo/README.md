# REV-U4-LABELS-AT-TIPS-REDO — verdict: right way

Reviews U4-LABELS-AT-TIPS-REDO (code-done 19:45 EST Dec 26 2026), fill
`unit4-build/spec-rows-labels-tips-fill.json` (105 entries), evidence
`work/u4-labels-at-tips-redo/`. Heavy runs under
cpulock --job REV-U4-LABELS-AT-TIPS-REDO. No Blender, no live edits.

## Critical list covered

- Exact geometry (the must-fix): my probe recomputes H(t) independently
  from spec-copy `arrows.json` head_z keys (13 items, linear, tip_z 0)
  + boats_map angles + plan_arrows head_len (0.153 / canoe,kayak 0.1264
  / houseboat,speedboat,cutter 0.0959), q from GEN Head XY radial /
  (length-head_len), perp max 0.000000 u. My H vs builder
  `labels_exact.H` max diff 0.000000 u f1-1962 (`probe.log`). Formula
  H XY vs GEN head XY 0.000000 u; linear head_z vs v3 raw max
  0.009828 u (prove rerun, byte-identical to builder `prove.log`).
- Clearances on my H: AFTER failing 0, worst settled 9.7 px (runabout),
  worst moving 0.6 px (speedboat); per-label table in `probe.log`
  matches builder. Hovercraft vs own head exact settled 19.8@f1299,
  moving 19.1@f1879 (tilt known-bad -2.2 / -13.0). BEFORE 10 failing.
  Exit sweep worst 0.6, label-label f>=21 worst 0.0 touching (no
  overlap), settled 6.1; houseboat rect top 532 vs anchor 508
  (below_by 24 px, max head y 497).
- Placements stand legitimately: derived off/scale == design.json
  13/13; census rerun byte-identical (differing beyond source/fix 0,
  layout/leaders identical, arrows head_z 13 / tip_z 0). Fill census
  105 = 78 replace_channel + 13 set_layout_loc_xy +
  13 remove_leaders_item + 1 add_difference; changed paths 93,
  undeclared []. Leaders copy 3 items / 0 more_items (copper line +
  houseboat/carrack threads kept; 13 fine leaders removed, no f1501
  fan: before 13 drawn mean 145 px max 549 px).
- Live spec untouched: drift vs builder after-sha [] at review time.
- Known-bads FAIL by name in rerun: before front-plane 10, tilt 6
  (hovercraft own head -2.2 settled), planted houseboat-on-cutter
  -21.0, planted centre fan. My unseen plants: yacht label on own
  exact head settled -21.3 (2 failing); op spelling
  `remove_leader_item` outside claimed set; smoothstep head_z
  interpolation (not the declared linear) still 0 failing, so the
  verdict does not hinge on interpolation shape.

## Named limits accepted (builder-named, owner application job)

Cone silhouette/tip-under-card and stills, C3 static positions, kit
head_z dry-run refusal (kit does not read head_z yet — my probe had to
strip it for plan_arrows), longship/carrack centre-anchor distance.
Application remains gated on U4-C1-G11-FIX-REDO review + kit head_z
change + gate/stills; this verdict covers the re-proof on the exact
declared head-origin geometry, which was the redo scope.

No must-fix, no archive items beyond the named limits above.
