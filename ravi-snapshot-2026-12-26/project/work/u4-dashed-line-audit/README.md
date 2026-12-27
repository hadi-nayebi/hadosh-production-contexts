# Unit 4 dashed/solid line audit

Read-only prep the first Unit 4 build consumes. Rule: dash/gap
length constant on screen, more dashes as the camera nears, no
long breaks; a solid line never below about 1.5 px. Kit reference
grid line 1.5 px, principal 2.6 px, screen-constant.

## Known-bad first (known-bad.log)

Plants through classify()+judge together: extra family members
refused by name, lowercase drop classified, furniture named
near-miss. Planted thin solid 0.8px FAIL-THIN; kit 1.5 px and
2.6 px PASS. Planted stretched dash and long break FAIL-DASH;
screen-constant dash PASS. Locked Unit 3 reference through the
same width code: Leader thread settled min 2.06 px PASS, Major
axis 2.92 px PASS, Size division 0.80 px FAIL-THIN (source
division objects are thin in the locked unit too; the GEN grid
replaces them with the screen-constant kit grid).

## Census (run.log, lines.csv)

Census keys 1516, rows 1516, difference 0. Classes: grid-line 67,
leader-thread 3, named-line 78, drop-dash 62, curve-stroke 98,
line-rig 18 named unjudged (EMPTY rigs), near-miss-line-like 180
named (furniture families, arrow Shafts, Indicator/Rail members),
other 1010. Verdicts PASS 181, FAIL-THIN 67,
UNJUDGED-never-drawn-at-scale 48 (curve strokes held at zero
scale every frame: Echo/Ray/B004/B005 families).

## Findings

- Grid lines in the source are far under the floor: grid-line
  judged 67, FAIL-THIN 62, PASS 5, settled-min range
  0.10..3.25 px. Parallel and division families are the thin
  ones (worst 0.10 px). GEN must build the grid with the kit
  screen-constant width (1.5 px line / 2.6 px principal), never
  carry the source ribbon widths; prove settled width at build.
- Leader threads PASS (settled-min range 2.02..2.19 px).
- Named lines PASS 66 of 67; Filament trireme is the one
  FAIL-THIN. Focus ring curve strokes FAIL-THIN at 0.98 px.
- Drop-dash: 62 segment objects, 11 boat groups, every group
  PASS settled: dash px median 6.1..9.1 across groups, range
  ratio 1.10 within each group, gap median close to dash (no
  long break). Baked segments hold screen length over their
  short drawn life; if GEN retimes or moves the camera there,
  rebuild as one screen-constant dashed object, not more baked
  segments.
- Near-miss line-like 180 named in lines.csv (floorboards, legs,
  sash, shafts, indicators): furniture/arrow parts, not lines
  under the rule; Shaft and Indicator/Rail members are judged
  by the arrow/grid audits, not here.

## Limits

Width is cross dimension projected at the object origin, not a
rendered pixel measure; shader/GN line geometry inside a grid
mesh is not in the dump. Alpha fade is not judged. Curve width
uses bevel_depth and mean basis scale. Dash constancy is judged
settled (length-axis scale at least 90% of max); draw-on stretch
is entrance motion, named not judged.
