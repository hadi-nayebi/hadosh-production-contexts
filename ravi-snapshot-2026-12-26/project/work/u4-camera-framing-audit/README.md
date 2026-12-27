# U4-CAMERA-FRAMING-AUDIT: drawn-object extent vs frame, Unit 4 dump

Run Dec 26, 2026 ~09:05 EST. Read-only: no Blender, spec, pins or
delivery. Census: every drawn object (pres>0, max world basis norm
>1e-3, the story-order audit definition). Judged per drawn frame:
8 local bbox corners (MESH geom-v3 evaluated bbox; CURVE spline
points from the blend, bbox expanded by bevel_depth) through the
dump world matrix and camera (lens/sensor from dump channels, shift
0, depth<=0.1 behind plane). margin_px = min distance from the
projected corner rect to the 1280x720 frame edges. OUT margin<0;
TIGHT inside frame but inside the 5% graphics-safe area (64x36 px,
the G7 label-inframe margin); PARTIAL corners on both sides of the
camera plane; BEHIND all corners behind (named, not judged).

## Known-bad first (`known-bad.log`, KNOWN-BAD PASS)

Unit 3 boats_map XY points f1376-4084 through the v6 camera
reproduce the C4-C6 prep worst margin exactly: **208.1919 px,
trireme f1376 (707.5, 208.2)**. That prep number was boat points,
not object extents; this audit judges extents. Planted off-frame
bbox classes OUT, centred clear, behind BEHIND, same code path.

## Census (`run.log`, `objects.csv` 1356 rows)

Keys 1516, drawn keys 1356, rows 1356, difference 0. Judged 1008
(MESH + CURVE with stored geometry); unjudged named: 186 EMPTY
rigs (incl. Head/Map pin/Tag/Word, whose visible members are the
judged Rim/Glaze or unjudged FONT), 160 FONT (Blender generates
text geometry; dump stores no splines/bbox, extract refuses
'curve has no splines' — origin margin in CSV is a signal only),
1 CAMERA, 1 LIGHT. No refusals. Drawn frames with colour
alpha<=0.05: 0.

## Result (`run.log`, `summary.log` derived from `objects.csv`)

Judged objects ever OUT 743, TIGHT 505, PARTIAL 275, BEHIND 281;
252 never flagged. First OUT: 613 in f1-680, 2 in f681-1298, 0 in
f1299-1846, 128 in the B048 end rush f1847-1962. 580 judged
objects are OUT from f1: the workshop set extends beyond the
frame by design; confirm in GEN inputs, do not chase. Huge
negative margins are bbox corners passing near the camera plane;
the spans are the signal, not the magnitude.

Story decisions for U4-GEN-INPUTS, before spec fill:
1. **Speed grid crosses the edge.** 29 of 36 `B037 | Parallel`
   grid lines OUT (worst -344.1 px f190, spans from f87-1801);
   `Principal measure.001` OUT f101-144, worst -59.0 px f114.
   Grid standard: lines dissolve to nothing inside the frame.
   GEN grid instance must prove the dissolve happens inside the
   frame (shader fade is not in the bbox), or resize/replace.
2. **Tight settled framing.** `B037 | Parallel to size.001`
   margin 3.5 px f190, tight f102-1801; `Photo | rim` 22.7 px
   f719, tight f715-782. Inside frame, inside graphics-safe:
   accept or reframe, declared.
3. **End rush exits.** Boat cards OUT only from f1869-1919 then
   partial/behind (Rim | slip is set, out from f1); register
   indicators OUT f1873-1902; arrowheads out in the rush. No
   boat card leaves frame before the B048 camera rush. Declare
   exit-by-camera or hold framing.
4. **Shutter** blades OUT f696-707, worst -432.2 px: shutter
   covering the frame at the photo beat; declare.
5. **Labels not proven.** 160 FONT unjudged (Ink 80, Print 72,
   Cover 4, B001/B007 2 each); 120 origins outside frame at worst,
   102 with behind-camera spans, mostly the end rush. Label
   framing must be judged in the GEN build with declared rects
   (G7 check_label_inframe), not assumed from this dump.

Leaders clear (worst margin 160.0 px), boat models clear (97.4 px).

## Named limits

Bbox corners stricter than silhouette. Shader fades/reveals not
read (grid dissolve, curve bevel_factor draw-on: full spline bbox
overstates during reveal). Mesh evaluated bbox is static (shape
keys/modifiers at dump frame). Material alpha beyond object colour
not read. FONT extent unjudged (above). Behind/partial frames have
no margin. Beat grouping by inventory takes_v2 onsets.

## Evidence

- `audit.py`, `summary.py`; `known-bad.log` PASS; `run.log` +
  `objects.csv` (1356 rows); `summary.log`; `rerun.log` and csv
  byte-identical on re-run (diff empty).
- Commands from PROJ: `render-slot/cpulock --job
  U4-CAMERA-FRAMING-AUDIT -- nice -n 15 python3
  work/u4-camera-framing-audit/audit.py --known-bad`, same with
  `--u4 --csv work/u4-camera-framing-audit/objects.csv`, and
  `nice -n 15 python3 work/u4-camera-framing-audit/summary.py`.
