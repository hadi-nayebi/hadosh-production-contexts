# Unit 6 GEN build inputs (U6-GEN-INPUTS)

What the Unit 6 GEN build consumes: inventory of every drawn item, chunk plan,
retime map, and only the must-fix findings that change what the build makes.
Evidence logs beside this file: `run.log` (inventory), `findings.log`, `map.log`,
`chunks.log`, `still.log`, `probe.log`, `probe_floor.log`, `census.log`, `rerun.log`, `scene-dump.log`,
`dump-wrapper.log`. Data: `inventory.json`, `findings.json`, `table.csv`,
`retime.json`, `chunks.json`, `still.json`, `scene-keys.json`.

## Reference, and its named limit

Hadi watched joined Units 1-6 on Dec 24, 2026; `watch-all/versions-upto.json`
carries Unit 6 as `unit6-ravi-v2/deliver/Unit-06-Ravi-v5b.mp4` (2346 f).
The last scene of that chain is
`unit6-ravi-v2/v5-prep/Direction-06-Ravi-v5g-baked.blend`,
SHA-256 `9a607a80c86ff9dd0c1cb03eacb0d2cb534e106aba83726fd71e528aef53a382`,
unchanged before and after every session here (`scene-dump.log`, `run.log`).

Named limit, not proven: that v5g frames equal v5b frames. v5b was rendered
with the homemade light renderer; the scene engine is CYCLES. The build must
not treat pixel equality with v5b as proven.

## Inventory (from the reference scene)

`inventory.py` over `scene-keys.json` (keys read with foreach_get under
blender.lock; `u6_scene_dump.py`): 11267 objects = 10766 Origin grid pieces +
1 camera + 500 scene items (MESH 384, FONT 48, CURVE 68), all 500 drawn at
some frame, in 173 families (`run.log`: "INVENTORY OK items=500 drawn=500
families=173"). Collections: Fleet thirteen tips 65, Gold mean and origin 4,
Three rotating drums 105, The pair 74, Grouped by use 70, A step from the
mean 29, Return and grow 24, Homes 124, Mean 13 boat vectors 5.

Construction as found: 0 constraints anywhere, 241 items with camera-facing
baked as per-frame rotation, 330 dense-baked items, 2 materials
(object-colour emission), no libraries (`findings.log` CONSTRUCTION).
Camera "Camera • continuous", lens 35, location 571 keys, rotation 357 keys.
Scene 1-2346 at 30 fps. Fonts Caveat Bold, Workshop Serif Bold, Bfont.

The standard evaluated every-frame dump was attempted first and failed:
`run_u6_dump.sh` stopped with "build-method dump missing" (`dump-wrapper.log`).
Measured cause: 11267 objects, 11243 actions, 49105 F-curves, 8117004 keys;
evaluating every F-curve on every frame is the cost. The replacement key dump
above is what this inventory rests on. The evaluated dump is still owed to the
spec-fill job, at a cost estimated from Unit 4 scaling at roughly forty-plus
minutes — that estimate is not yet checked.

## Chunk plan (GEN basis, 2323 f)

Existing `draft/CHUNKS.json` bounds carried through retime map B; each chunk
15-30 s, starting in voice silence (`chunks.log`, `chunks.json`):

| chunk | v5g | GEN | seconds | beats |
|---|---|---|---|---|
| U6-C1 | f1-674 | f1-702 | 23.40 | B057-B059.1 |
| U6-C2 | f675-1322 | f703-1319 | 20.57 | B060-B061 |
| U6-C3 | f1323-1870 | f1320-1835 | 17.20 | B062-B063 |
| U6-C4 | f1871-2346 | f1836-2323 | 16.27 | B064-B065 |

Contiguous 1-2323. Unit 7's start pose is GEN frame 2323, not v5g 2346.

## Retime map (`map.py`, `table.csv`, `retime.json`)

Map A, Cut 16 (2340 f) to v5g (2346 f): the v1 pause edits [[365,+17],
[1613,-11]] — insert after F365, remove F1614-1624. Map B, v5g to GEN
(2323 f): every silence measured against floor and ceiling by type
(sentence floor 0.70 s / idea ceiling 1.50 s, question 1.45-1.65 s,
mid-sentence floor n/a; MF-REV1). Four silences over the ceiling, cut to
ceiling from the middle of each silence, total cut 93 f; five sentence
silences under the floor get a voice-only room-tone insert to 0.70 s,
total insert 70 f (`findings.log`, `map.log`, `probe_floor.log`):

- f696-726 (31 f), silence f674-749 after "three.", 2.53s to 1.50s
- f1395-1447 (53 f), silence f1373-1470 after "houseboat.", 3.27s to 1.50s
- f2062-2064 (3 f), silence f2040-2087 after "on.", 1.60s to 1.50s
- f2224-2229 (6 f), silence f2202-2252, mid-sentence "The direction … we
  followed", 1.70s to 1.50s
- insert 9 f after f53, silence f48-59 after "limit.", 0.40s to 0.70s
- insert 9 f after f296, silence f291-302 after "patrol.", 0.40s to 0.70s
- insert 10 f after f502, silence f497-507 after "properties.", 0.37s to
  0.70s (fifth under-floor gap, found by measuring every silence; the old
  12 f minimum hid this 11 f gap, the review named the other four)
- insert 21 f after f1533, no pause after "apart." before "Where", to 0.70s
- insert 21 f after f2192, no pause after "cluster." before "The", to 0.70s

`table.csv` maps 419 rows (44 Cut 16 inventory rows, v5g families, word
onsets); copying frames verbatim is wrong on 412 of 419, and on 43 of 44
inventory rows. 57 rows are marked CANNOT PLACE by cut: they begin or end
inside the camera swing f1322-1474, where a plain cut would speed the swing
Hadi asked to slow. `still.py` shows the picture moves inside three of the
four cut windows (longest alpha/scale-still run 0 f, 1 f, 0 f; only the 3 f
cut fits a still run f2040-2055), so the rule for the build is: voice moves
earlier to the ceiling, moving picture keeps its speed and runs under the
next line, word-tied events after the gap shift with their words. Retime is
by keyframe remap on sparse keys (MF7), never a linear-warp re-bake, and the
final cut points are proven on the built dump.

Conflict recorded: Hadi's Dec 23 package kept the drum pause; his Dec 24
rule ("never go above" the researched value; the visual runs under the
narration) is later and governs. The drum roll keeps rolling under
"Try price," instead of holding in silence.

## Must-fix findings (each changes what the build makes)

MF1. One world frame. Grid #14 stays local at the local origin O (Hadi:
"Unit 6 grid local"), world Z-up, grid origin exactly the fleet arrows' hub;
while it is on, fleet arrows are drawn from O in local space. One static
FILM_FRAME parent empty replaces re-keying every object; no camera-derived
frame (FA-J11, RD-J11). As found the grid sits off the arrow hub and its Z
is far from world Z (frame audit).

MF2. Grid windows follow the subject (FA-J13). As found the grid is drawn
f1-671 and f2220-2346 (`findings.log` GRID), leaving the fan with no grid
while it is the subject. It stays while the fan is the subject and leaves
when the subject changes. The house grid at f2220 is removed: the house
local map's first grid is at Unit 7's start, not the end of Unit 6.

MF3. Story order: the house fan is early. The 12 house arrows, home pins and
house mean point reach 10% alpha at f1762-1777, 5.0-5.5s before "house."
(f1927), during "As the copy grows, it still points the same way."
(`findings.log` STORY ORDER). Nothing of the house appears before the story
introduces it. Home drawings 1.2s before "cluster." is minor; move with MF3.

MF4. Leader lines removed. All 9 leaders sit over at most 7 word labels
(`findings.log` LEADERS), below the many-label stage where Hadi keeps
threads. Each word label sits anchored at its target in world space instead.
RD-A07B10 is therefore dropped, not carried: no leader/trace rod remains to
Stretch To (see census).

MF5. Labels rebuilt as kit text objects, world-placed, facing by constraint
(RD-U6-LABELS), not screen-pixel placed and not baked. Entrances unified:
10 word labels grow, 5 fade (Follow cutter, Follow houseboat, Voyage
"cruise ship", Destination "houseboat", Boatness) — the 5 grow from a small
dot along a true arc, full size at the apex, landing on their word, like the
other 10. Drum engraved words keep fading with the drums. All label exits
already fade; keep.

MF6. Pops get proper entrances/exits. Mean shaft edge and Mean tip edge pop
out at f1357 at full alpha; Outside hull pops in f1738 and out f2098 (gone
with MF4's leaders). Light-sweep segments pop in/out f1883-1927
(`findings.log` POPS, 23): rebuild as one travelling sweep with fades, or
confirm with Hadi that the flicker is intended (Hadi call below).

MF7. Pauses to floor and ceiling and sparse-key retime (RD-U6-TIME): map B
above, applied by keyframe remap; swing and drum roll keep speed under
narration; floor inserts are voice-only room tone, picture holds.

MF8. Drums in world space (B11, RD-B11, FA-J24): one empty per drum, sparse
keys, placed from scene geometry — not screen pixels at the cluster depth.
Drum cards clear the arrow balls by >=8px; as found longship/speedboat pins
sit inside drum 2's rect by 5-6 px over f145-766 (frame audit).

MF9. Camera as a sparse rig (RD-U6-CAM, FA-J25): Track To on a target empty
plus pivot empty, sparse keys, retime by moving keys — not per-frame baked.
Camera at least 25deg off the arrow axis; as found it sits on the axis and
cones read end-on as balls.

MF10. Camera-facing by constraint (RD-U6-FACING): Damped Track/Track To to
camera, rotation only, world-fixed position — replacing 241 baked facings.

MF11. Arrows truly 3D (REDO-B13, RD-J4J12): round shaft, cone head about
twice the old size, world sizes as a constant per-class factor on sparse
scale keys (proven against B13 evaluated sizes), shafts parented to Hub
empties with Stretch To the head and sparse visibility keys. Overlap shrink
stays stable; exits per asset as found (fleet fade, house mean shrink).

MF12. Line width and subject sizes (FA-J26, RD-J26, FA-J14, RD-SUBJREF):
every line at least 1.5px on screen, by driver radius=max(base,
k*Distance(camera,obj)) or a shared GN group; subject-frame sizes the same
way. Removes the baked key bulk (RD-J26 names 122k baked keys).

MF13. Dashed axes as GN dashes (DASH-IN-U6): dash/gap constant on screen,
more dashes as the camera nears, no long breaks, solid floor as MF12.
As found: 60 baked axis pieces f323-671.

MF14. Alpha-0 hiding (ALPHA0-HIDE): objects at alpha 0 for a whole span are
hidden from render, so stacked alpha-0 layers cannot exhaust transparent
bounces and render black in Cycles (house shafts as found). Prove on the
built picture, not by spelling list.

MF15. Music: clean bed, no chimes. One continuous run, volume only, voice
moves, music does not. The bed in-point is recomputed from Unit 5's GEN
final length. Measured by the Unit 5 audio build (Ravi 14:33 correction):
Unit 6 music starts at clean-recording sample 8257864 and at 2346 f ends at
250.239 s, inside the 262.032 s recording; GEN Unit 6 is 2323 f (23 f
shorter than v5g: 93 f ceiling cuts, 70 f floor inserts), so the same
continuous bed ends at 249.472 s with 12.560 s headroom (`census.log`
MUSIC, computed from `retime.json`). Fade ends on GEN frame 2323.

MF16. One encode route (RD-ENC): drafts, finals and splices all call the
same encode args; splices only between same-encode segments or re-encode
the join once. No LANGUAGE MODELS sign in Unit 6: it is all computer space,
no workshop set, no libraries — the sign must not be added.

## Superseded-job census

Ravi closed 21 pre-GEN Unit 6 fix jobs as superseded by this job.
`census.py` refuses if any is missing, not superseded by U6-GEN-INPUTS, or
not named here: CENSUS superseded 21 carried 20 dropped 1 unjudged 0
(`census.log`). Carried: B11, FA-J11, FA-J13, FA-J14, FA-J24, FA-J25,
FA-J26, RD-J4J12, RD-J11, RD-J26, RD-ENC, RD-U6-CAM, RD-U6-FACING,
RD-U6-LABELS, RD-U6-TIME, DASH-IN-U6, RD-B11, RD-SUBJREF, ALPHA0-HIDE,
REDO-B13 — each named at its must-fix above. Dropped with reason:
RD-A07B10 (MF4 removes the rods it would have constrained).

## Hadi calls / archive

- Light-sweep pops f1883-1927: intended sweep or defect? Recommendation:
  one travelling sweep with fades (MF6) unless he wants the flicker.
- Drum pause: Dec 23 keep vs Dec 24 ceiling — applied the ceiling (MF7);
  he sees it in the C2 draft.
- Archive: "boatness" label 1.93s before its Unit 6 word is fine — Unit 5
  already introduces "Boatness." Axes 1.13s before "axes?" likewise already
  introduced. Neither changes the build.
- Side finding for the parent, not this build: Unit 4's dump script chose
  Unit 4 v3 as watched, but `versions-upto.json` shows the Dec 24 watch
  carried Unit 4 v5. Likely a UTC-mtime misreading; not fixed here.

## Proof

`probe.py`: 11/11 hostile shapes refused by name (wrong blend, wrong frame
range, dump without full keys, count mismatch, pauses not summing, malformed
pauses, cut longer than its silence, voice of wrong length, inventory from
another reference) plus a good minimal dump accepted (`probe.log`).
Rerun of inventory/findings/map is byte-identical (`rerun.log`).
