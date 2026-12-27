# U4-WORLD-AUDIT (Dec 26, 2026)

Read-only prep. Evidence: audit.py, settings.csv, known-bad.log,
run.log, rerun.log (re-run diff-empty). Source:
unit4-build/dump/dump-v3.json world + scene colour leaves.
Contract: locked Units 1-3 world/colour, identical in all three
reference dumps, plus kit/render_preset.py view Standard. The
preset apply/check covers view_transform only; look, exposure,
gamma, film transparency and the world itself are spec-proven,
not check-proven (same limit as the render-settings audit).

## Known-bad first
Plants through classify()+judge() together: NaN/inf/string/bool
world-node strength NONFINITE, strength drift FAIL-VALUE, muted
world node FAIL-MUTED-NODE, Filmic/AgX/lowercase/trailing-space
view transform FAIL-UNKNOWN-TRANSFORM, exposure and gamma drift
FAIL-EXPOSURE-DRIFT, NaN/string exposure NONFINITE, look change,
transparent film, nonzero/NaN world colour, nodes on, linked
world and a recorded node tree all FAIL by name; synonym keys
colour_space/display/transform land NEAR-MISS, named. Reference
dumps U1-GEN, U2 and U3-src: fail 0 in all 3 (their render_post
dict is absent, named unjudged, never PASS). KNOWN-BAD PASS,
plants 30, refs 3.

## Census
Source 21 = judged 17 + named unjudged 4, difference 0. The
universe is every leaf of dump world (name, lib, use_nodes,
colour channels, nodes, anim) plus scene colour leaves (world,
view_transform, look, exposure, gamma, film_transparent,
render_post switches) plus contract keys the dump does not
store, named unjudged 4: display_device, sequencer_colorspace,
world node mute and world node strength recording. Verdicts:
PASS 17, NAMED-UNJUDGED 4. Synonym count_outside 0.

## Findings for U4-GEN-INPUTS (decide before spec fill)
1. World and colour already match the locked units exactly:
   world Atelier, local, use_nodes False, colour black, nodes
   None, anim None; view Standard, look None, exposure 0.0,
   gamma 1.0, film not transparent, sequencer off, compositing
   on, single layer off. GEN declares every one of these
   explicitly; none is inherited silently.
2. No world lighting exists to carry: nodes off and colour
   black means the world contributes nothing; the one sun is
   the whole light (lighting audit). GEN keeps the world black
   and node-free, or declares a world node tree with strength
   and mute read from the built scene, since the dump extractor
   records neither mute nor strength.
3. Absent from the dump, GEN sets and proves at build:
   display device Rec709 and sequencer colours space; the
   preset does not set them, so the spec names them and the
   build check reads them back.
4. No silent look/exposure change: any GEN look other than
   None, exposure other than 0.0 or gamma other than 1.0 is a
   declared intended difference to Hadi, never a carry-over.

## Named limits
World node mute/strength are judged on plants only; live nodes
are None, so nothing depends on them, and decision 2 makes GEN
read them from the built scene if nodes ever appear. Display
device and sequencer colours space are not in any dump.
Reference render_post is absent in the locked dumps.
