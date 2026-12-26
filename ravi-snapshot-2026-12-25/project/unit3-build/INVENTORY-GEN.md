# Unit 3 GEN inventory (INV-U3-GEN, 2026-12-25 13:32 EST)

Research only, no Blender (Unit 2 render running). Sources: `unit3-inventory/logs/inventory_u3.json`
(66 rows, 728 animated intervals, 0 uncovered), `inventory_summary.json` (score 93/100, blink/overshoot/
exit-drift 0), `pauses_u3.json` (beats B021–B035+), `unit3-ravi-v3/CHANGES.md` (v3–v5; v6 delivered
Dec 24 ~18:19 EST), `origin-grid/stability/FRAME-AUDIT.md`, memory topic Dec 24–25.

## Current state
- Reference for rebuild: `unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend`;
  delivered `unit3-ravi-v3/deliver/Unit-03-Ravi-v6.mp4`, 4,084 frames, 136.13 s, 30 fps.
  (Inventory rows use pre-retime frames to 4145; v2d retime cut it to 4,084 — spec extraction must
  dump v6, not reuse inventory frames blindly.)
- Scene scale (inventory dump): 1,619 objects, 1,586 F-curves, 0 drivers.
- Renderer: homemade fast compositor over cached Cycles backdrop plates — divergent, a defect.
  GEN = full Cycles, kit render preset, one production method film-wide. Lean Cycles benchmark
  Dec 25 00:01: ~12.2 s/frame ≈ 13.9 h for 4,084 frames (pre-GEN scene; re-benchmark GEN blend,
  two-pass preview as Unit 2).
- Already at standard in v6 (keep, do not redo): label style B (axis caps 16 px, boat names 20 px
  lowercase ink-on-cream, readouts ≥24 px), SPEED axis violet #5B2A86, doubled 3D arrowheads with
  overlap shrink (canoe/kayak ×0.904, houseboat/speedboat ×0.612 — heads overlap in world space,
  no camera move fixes it; thinner-only heads still Hadi's call), clean music + separate shutter,
  B033 photo print re-exposed with B labels, item-19 pulse on "both" (f2893–2895 peak).
- LANGUAGE MODELS sign: workshop backdrop is cached plates in v6; GEN links
  `kit/assets/workshop_set.blend` (sign permanent) — verify sign visible in every workshop frame.

## Items / animations (66 rows; frames pre-retime, from inventory_u3.json)
Counts by category: Boats 10, Still 9, Highlight 8, Dim 7, Projections 5, Arrows 4, Grid 3,
Number 3, Camera 2, Labels 2, Unit 2 props 2, Prop 2, Photo 2, Number line 1, Pins 1, Label 1,
Guide 4. Verdicts: Keep 45, Keep but adjust 21.
Key beats: [8]→[8,−5] readout grows (16–43); Unit 2 props/plaques shrink away (72–96); camera
tilts top-down→30° tray view (84–169) with SIZE/smaller tags, grid + both axes, origin dot;
paper prints stand up into 3D boats (86–169); galleon selected, c.1600 ticket unfolds, dashed
guide, EARLIER/RECENT halves tint, yacht joins same-size column, runabout same-era row
(194–1312); camera rises (1314–1385), three arrows draw from centre (1385–1448); 7.4 s still
(1449–1660); canoe/kayak arrive, tethers, arrows (1700–1989); projections to both axes
(2014–2503); five 3D boats shrink to paper word tags, seven new vessel words arrive at arrow
tips (2462–2599); canoe/hovercraft opposite pair, pulse on "both"; photo viewfinder/flash/
shutter + thumbnail (2956–3067); houseboat/speedboat pair, projections, [6,2] readout grows
in place, arrow+tag slide [6,2]→[7,2]→[7,4]→back (3257–3893); closing hold into Unit 4 SPEED.
Full row table: `unit3-inventory/logs/inventory_u3.json`.

## Pacing vs narration
- 66 visual events / 136 s ≈ 4.9 per 10 s (Unit 1 reference denser; Unit 3 is a slower tray
  lesson — acceptable, but stills dominate: 9 Still rows).
- Longest stills: 1449–1660 (7.4 s, "two numbers start to point in a direction"), 3068–3256,
  3318–3505, 3894–end. Flag for preview daily; do not retime without Hadi (pauses already
  audited: B022/B024/B027 gaps LONG vs researched bounds, trims were applied in retime;
  B021/B025 SHORT kept — camera landing / hold).
- Emphasis on named word: pulse on "both" fixed in v5; SIZE/EARLIER/RECENT pulses present.
  GEN compare must judge these spans, not exempt them (Unit 2 compare lesson).

## Hadi Dec 24 screenshot faults touching Unit 3 (FRAME-AUDIT)
1. History-axis heads (EARLIER/RECENT, f≈600–620): cone base 0.24 u, 17× rod width, sunk
   ~0.10 u below tray — the "umbrella"/teardrop. Cause: arrow upgrade applied to every
   `Arrowhead*` incl. already-large axis heads, scaled about axis with no lift.
2. Boat arrowheads dip 0.024 u below tray surface.
3. `B035 | Copper line` tether ends at hard-coded world point, not the moved speedboat word —
   ends in empty tray (f3757–3800). `HOUSE_LEADER_END` same fragile pattern.
4. `Leader thread | carrack` (and houseboat) cast shadows → double line; copper line doesn't.
5. Grid itself: `Grid • size and history` is world-axis aligned, tails on hub (0.000) — the
   Unit 3 grid was NOT one of the slanted ones. Keep world-space construction; GEN grid =
   one master `kit/assets/grid.blend` instanced at the tray origin, per-grid timing/size.
6. Camera-placed groups: audit found 3 in U3 (of 24 film-wide) — GEN places everything at
   real 3D locations, only camera moves (text cards face camera, rotation only).
7. Frozen picture 6:26–6:32 in joined film was Units 5–6 area, not U3; U3 stills above are
   narration holds, flagged not defects.

## GEN rebuild plan (Unit 2 pattern, one unit at a time)
1. Dump v6 evaluated state (admitted Blender session after Unit 2 render): objects, channels,
   provenance fail-closed; acceptance check with known-bads.
2. Spec extraction: declarative spec for kit/build_unit.py; intended-differences declared
   (renderer change, axis-head size/lift, boat-head lift, tether live anchor, thread shadows
   off, sign from linked set, hide_render absence not 1e-4 scale, fades via kit/fades.py).
3. Assets: extract props to library .blend(s); link workshop_set + dictionary + grid master;
   label rescale declared exactly (Unit 2 lesson).
4. Build GEN from empty; builder verify (composition, camera, fades evaluated); inventory
   recheck derived mechanically from builder-consumed spec files (INV-U2-RECHECK-5 pattern).
5. Compare GEN vs v6 dump every frame, mapped spans judged (time-shifted/per-member),
   identity/provenance fail-closed; gate hash-bound, rerun live pre-render.
6. Benchmark GEN blend (Cycles preset); two-pass render (odd frames = 15 fps preview +
   joined Units 1–3 to Hadi, even frames complete); stutter scan flags: label flights,
   arrow draws, camera tilt/rise.
7. Audio: sample-identical shipped mix (clean music continuous, shutter separate);
   BT.709 encode; loudness −14.5 LUFS.
Open for Hadi (not blocking build): houseboat/speedboat thinner-only heads vs ×0.612 shrink;
7.4 s still accept or prose line (A/B if changed).
