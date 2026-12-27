# U4-CARD-CLEARANCE-AUDIT: G11 classes A/B/C over the Unit 4 dump

Run Dec 26, 2026 ~08:50 EST. Read-only: no Blender, spec, pins or
delivery. Same geometry as `unit3-build/gate_u3_gen.py` G11 (Rim |
<boat> mesh-bbox rect projected through the dump camera vs Map pin /
Head origins, own pin exempt, own head checked; drawn = pres>0,
colour alpha>0.05, max world scale>0.01; moving = card centre speed
>2 px/frame; clear 8 px), plus the A/B/C classification of
U3-CARD-CLEARANCE-C4: A settled/sustained pixel overlap while the
layout is read, B transient fly-over, C clearance only. Resting frame
= speed <=2 px/frame and no moving frame within 15 frames (C4 bounce
apex). Class A = overlap on a resting frame or one overlap run of
>=30 frames (1 s sustained occlusion; C4 fly-over runs were 1-2
frames). Drawn frames behind the camera plane are named in the
census, not judged (the gate's own skip).

## Known-bad first (`known-bad.log`, KNOWN-BAD PASS)

Unit 3 C4 GEN f2189-2948 through the same code path reproduces the
reviewed classification exactly: 276 pairs judged, **A 0, B 19, C 5**,
clear 252, worst resting gap 21.2 px (speedboat card vs hovercraft
pin), including the landing-bounce pair as B.

## Census (Unit 4 dump v3, f1-1962, `run.log`)

Head / Map pin / Word sets agree: 13 boats (the Unit 3 twelve plus
cutter). Rim objects 14 = 13 boat cards + `Rim | slip` (brush-jar
rim, parent Brush pot; not a card). Other card/tag-named objects
named, out of G11 scope: `B004 | Prompt card` (EMPTY, never drawn),
axis `Tag | SIZE/EARLIER/RECENT/SPEED/02`. Glaze faces sit inside
their Rim XY extents, so the Rim rect covers the card. Every card is
drawn and judged; no pair unclassifiable, no refusals. Cards go
behind the camera at the end (per-card spans in `run.log`, earliest
runabout f1914-1962), named, not judged.

## Result: 325 pairs judged, A 4, B 36, C 3, clear 282 (`pairs.csv`)

**Class A (4, all the speedboat card, early camera dolly):** sustained
overlap while the Z axis / speed grid are introduced, resting gaps
positive at f109, so the settled layout is clear but the card covers
the points for over a second of dolly:
- vs yacht head overlap f136-216, worst -12.2 px f154, resting 12.3
- vs yacht pin overlap f139-215 (plus f61-62), worst -8.7, resting 16.4
- vs hovercraft head overlap f154-214 (plus f56-57), worst -2.6, resting 34.7
- vs galleon pin overlap f182-222, worst -2.3, resting 33.2
The other early speedboat pairs are B (hovercraft pin f52-59,
houseboat pin f17-20). GEN inputs must decide before spec fill:
move/delay the speedboat card, or declare the sustained cover.

**Class B (36):** 34 in the end camera rush f1881-1919 (cards at
rest in the world, camera passes through the tray layout toward the
register; speeds 26 px/frame and up, runs under 30 frames) plus the
2 early brief pairs above. Stands for Hadi's fly-over judgment, as
Unit 3 C4 class B.

**Class C (3):** galleon card vs carrack pin 0.7 px f1906 while
moving; plus two settled-clearance pairs the gate FAILs settled
(gap <8 px resting, pixels clear): longship card vs own head 5.1 px
f602-1858, houseboat card vs own head 5.0 px f84-137. Worst resting
gap overall 5.0 px. GEN inputs: own-head clearance is a layout
decision, not a fly-over.

## Named limits

Bbox rects (stricter than silhouette), head/pin object origins,
material alpha beyond object colour not read, card-vs-card and
leader threads not judged (G11 boundary), behind-camera frames
named not judged, sustained-A threshold 30 frames (a 29-frame slow
overlap would class B; no live pair sits at 27-29 frames: B runs
max 26, A runs min 41, from `pairs.csv`).

## Evidence

- `audit.py`; `known-bad.log` (Unit 3 C4, KNOWN-BAD PASS);
  `run.log` + `pairs.csv` (325 rows); `rerun.log` byte-identical
  log and csv on re-run.
- Commands from PROJ: `render-slot/cpulock --job
  U4-CARD-CLEARANCE-AUDIT -- nice -n 15 python3
  work/u4-card-clearance-audit/audit.py --known-bad` and the same
  with `--u4 --csv work/u4-card-clearance-audit/pairs.csv`.
