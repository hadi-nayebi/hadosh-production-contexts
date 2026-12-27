# U4-GRID-ARROW-WORLD-AUDIT

Read-only grid/arrow world-frame audit over `unit4-build/dump` v3
(f1-1962), prep the first Unit 4 build consumes. Hadi rejected Dec 24
Units 3-6 because grids did not share one world frame with arrows
(slanted, off the arrow hub, misaligned, jumping). Standard: one Z,
one XY plane; a grid sits exactly on its arrows' hub, axes parallel
to world axes, never tilts or jumps; grids on screen together share
one world transform.

Method: census first. Every dump key matching the broad
grid/arrow/axis pattern is classified by anchored patterns
(grid 70, axis 6, arrow 42, leader 17, origin 4 = 139 rows in
objects.csv) or named a near-miss with a reason (24: card Head
points, story lines/ticks, Speed heading label, clear plate never
drawn); an unclassified match refuses by name. Drawn = pres>0 and
max world basis norm > 1e-3. Per drawn frame from the dump world
matrix: slant (basis axis angle to nearest world axis, flag
> 0.5 deg), hub XY distance (grid references vs median drawn Vector
origin, flag > 0.005 u; Z offset reported separately as seat lift),
shaft-line-to-hub and head-perp-to-shaft-line distances, origin
second difference (flag > 0.01 u/frame^2), shared basis deviation
and plane Z spread among co-drawn grid objects.

## Known-bad first (known-bad.log)

Planted 2-degree slant flagged (2.0000 deg), planted 0.05 u hub
offset flagged, planted one-frame 0.05 u jump flagged (2nd diff
0.1000); a smooth quadratic lift stays clear (0.000724). Locked
Unit 3 C1 grid/axis pair (dump-gen) passes: slant 0.0000 deg,
settled hub XY 0.000000 u, jump 0.000000. KNOWN-BAD PASS.

## Unit 4 result (run.log, objects.csv 139 rows)

The Dec 24 defect class is absent in the Unit 4 source:

- Slant: worst 0.0000 deg over every grid/axis/origin object on
  every drawn frame. No grid tilts; bases are identity or
  axis-permuted/sign-flipped by construction (parallel, not slanted).
- Hub: Vector origins share one hub exactly (XY spread 0.000000 u;
  hub (0.1, -0.58), z 0.124 rising to 1.384). Every grid reference
  (Grid empties, Major axes, Size/History axis, B037 Pivot,
  Principal measures, Spindle, Speed axis, Origin) is on the hub in
  XY exactly (max 0.000000 u). Z offsets are seat lift only: early
  grid -0.0380..-0.0340 u under the hub, speed grid +-0.0010 u.
- Arrows: all 13 shaft axis lines pass through the hub exactly
  (max 0.000000 u) and every paired arrowhead lies on its shaft line
  exactly (perp max 0.000000 u; pairing by key order, proven by the
  perp distance). Vector elevation above the grid plane reaches
  51.504 deg (speedboat) settled: arrows tilt up out of the tray
  plane as speed is added, by story design.
- Shared transform: co-drawn grid |basis| deviation max 0.000000.
  Plane origin Z spread max 0.0340 u at f77: during f77-93 the old
  tray grid (z 0.086) and the entering speed grid (z 0.12) are
  co-drawn on different planes. Decide before spec fill: one plane
  during the handover, or declare the step.
- Divisions/parallel lines: offsets regular (Size division widest
  -1.4880..1.4880 spacing 0.1860..0.3720; B037 Parallel to size
  -2.0510..2.0510 spacing 0.2930..0.5860; cross-axis offset
  0.000000). The doubled spacing at the centre is the hub gap.
- Jumps: no landing snap in grid/axis/arrow origins except exit
  motion. Size divisions are static to f88 then collapse to the hub
  f89-93 (worst 2nd diff 0.165332 u/frame^2 at f89, outermost
  divisions): a 5-frame shrink exit with a velocity discontinuity
  at f89, while the speed grid enters. Arrowhead jump flags are
  highlight/head motion (Arrowhead 0.015291 at f86, Arrowhead.001
  0.048876 at f1376, Arrowhead.014 0.035347 at f1503,
  Arrowhead.013 0.010514 at f215). Decide before spec fill: pace
  the division exit to the narration (grid timing standard) instead
  of the 5-frame snap, or declare it.

Re-run: objects.csv byte-identical; run/rerun logs differ only in
the csv path line.

## Named limits

Origin/basis only: shader reveal/dissolve, GN line geometry inside
the grid mesh, and material alpha are not in the dump matrix, so a
grid whose lines draw slanted inside an axis-aligned object would
not be caught here (Unit 3 GEN grid is one such mesh; its basis and
hub pass). Leader threads judged for jumps only. Hub = median
Vector origin; all Vector origins coincide, so median = each.
Thresholds are named in audit.py (slant 0.5 deg, hub 0.005 u,
jump 0.01 u/frame^2); worst values are reported regardless, and
the passing margins are exact zeros, not near-threshold.
