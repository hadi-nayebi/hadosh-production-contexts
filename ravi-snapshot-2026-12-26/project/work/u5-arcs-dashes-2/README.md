# U5-ARCS-DASHES-2 — consumer declarations for bend-piece names

Redo of U5-ARCS-DASHES MF1 (work/rev-u5-arcs-dashes/README.md). Picture proven
there; this job only declares the built names to the two consumers. No Blender
session. Backups of every edited file in before/.

## Screen-floors (unit3-build/check_screen_floors.py)

- HEAD: Mean head. LINE: Common run, Glow run per boat, Mean shaft (tube/cone
  meshes, judged on width/head size). EXCLUDED with reason: Arc per boat (GN
  tube, radius = tip shaft radius, judged as Shaft per boat; empty base mesh),
  Dash per boat (GN screen-dash, driver holds width at max(width_px, floor),
  width_px 2 declared; empty base mesh). Landed Axis dash was already excluded
  by U6-SCREEN-FLOORS-CLASSIFY.
- SCAN widened narrowly (glow run, common run, arc |, mean shaft/head phrases)
  so the names are candidates at all; classify patterns alone never reached
  scope(). Glow pattern also covers the Unit 6 glow names step original and
  house mean, which the widened scan now candidates in the Unit 6 GEN dump
  (scope there: 67 judged, 143 excluded, no refusal).
- Patterns stay narrow: Arc | other, Dash | other, Glow run | other,
  Common run x, Mean shaftx all classify None; scope refuses a planted
  Dash | other by name (probe.log).
- Width verdicts: Common run measured on the v7 centreline/camera proxy
  (common_width.py; GEN is the same segment rigidly rotated, rig refit
  deviation named): v7 radius 0.0003351 read 0.703 px minimum, under the
  1.5 px solid-line floor, so spec radius lifted to 0.0007631 = 1.6 px at
  worst in-picture depth; after lift minimum width 1.6 px, 0 of 342 frames
  below 1.5 px (common-width.log). Glow/Arc widths equal the tip shaft
  diameter and read under the floor at far exit frames for the thinnest
  boats (v7 tube measurement, census.log family spans); they are judged as
  Shaft/Glow lines by the gate, not hidden — unit-wide shaft floor sizing is
  a named limit below, not this declarations job.

## Compare declarations (unit5-build/spec/intended-differences.json)

76 entries in compare vocabulary: 32 gen_only (Arc 1814-2155, Dash 1715-1942
per boat; landed Axis dash 3219-3380), 44 removed_v6/must_not_draw_gen
(Arc segment 32 per boat 1814-2155, Glow run outside 1613-1654 per boat,
Mean shaft edge, Mean tip edge, Arrow base Mean head, Mean head before
entrance). Spans from census.py (ref drawn = presence and scale over 1e-3,
retimed v7 to GEN; census.log).
Alpha-true: dash alpha endpoints and landed alpha start lifted 0 to 0.0015
in spec/arrows.json (32 endpoints) and extract_arcs_u5.py, so gen_only
alpha>0 holds on every span frame; probe alpha minimum 0.0015. Common radius
lift also bound in extract_arcs_u5.py so a rerun cannot revert it.

## Probe (probe.py, probe.log)

75 PASS, PROBE PASS: all six families classify for every boat, scope judges
16 and excludes 27 of the built bend names, planted unclassified name refused
by name; entries validate and route (gen_only 32 objects, removed 30 objects,
inert 0; inert intended plant detected); gen_only absent/undrawn/alpha-0/
drawn-outside plants and removed GEN-drawn plant all fail by name.
test_screen_floors.py ALL PASS (test-screen-floors.log). Dry run of the bend
chunk range 1599-2178 passes (dryrun-c4.log).

## Named limits

- Mean head GEN drawn 3356-3380 while ref no longer compare-draws it (exit
  thinning carried as alpha): presence tail for the Unit 5 compare design.
- Same-name Common/Glow/Mean matrix and colour judging has no compare
  vocabulary entry form; Unit 5 compare design owns it.
- V7 dash/landed rods were pruned before the v7 dump, so no names exist to
  declare removed; arc segments 0-31 were never compare-drawn.
- Glow/Arc far-frame widths under the 1.5 px floor for thinnest boats:
  judged by the gate as lines; floor sizing is unit-wide work.
- Chunk spec copies regenerate from live spec on dry run; photo-fix chunk
  copies remain that job's named limit.
