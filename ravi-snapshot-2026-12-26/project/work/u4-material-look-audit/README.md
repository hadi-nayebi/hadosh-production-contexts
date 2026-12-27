# U4-MATERIAL-LOOK-AUDIT — evidence

Read-only prep the first Unit 4 build consumes. No Blender, spec, pins
or delivery touched. Reproduce (cwd PROJ): the audit script's
known-bad mode → known-bad.log; its Unit 4 mode → run.log +
materials.csv (1516 rows). Re-run CSV and log diff-empty (rerun.log).

## Sources (primary, re-derived)

- `unit4-build/dump/dump-v3.json` — every object, material slot and
  material (diffuse, node types, users, library, blend mode).
- `unit4-build/dump/v3.json` + channel/colour/presence files —
  drawn spans, object colour per frame, animated material look
  channels per frame.
- Standard: section_zero_standards decision ladder (environment look
  identical within the workshop; colour only to cut confusion; same
  kind never looks different in nearby scenes). Label and axis role
  colour is the label and boat-colour audits' scope, not judged here.

## Known-bad first

Plants through classify()+judge() together: default-grey boat FAIL-DEFAULT
(two name cases), mid-span object-colour jump and plain-material look
jump FAIL-JUMP, missing and null material FAIL-NO-MATERIAL, NaN
diffuse NONFINITE, undeclared animated look ANIMATED-OTHER, declared
boat-map animation PASS-ANIMATED-DECLARED, grey-diffuse emission
material GREY-DIFFUSE-NAMED, plain material PASS, drawn rig near-miss,
never-drawn named. Divergent duplicate material copies refuse by name.
Locked Unit 3 reference object colour: nonfinite 0. KNOWN-BAD PASS.

## Census

Keys 1516 = judged 1168 + near-miss 188 + never-drawn 160. Judged are
drawn MESH/CURVE/FONT keys (instance keys through their base object's
slots); near-miss are drawn rigs with no material surface. Verdicts:
PASS 1084, PASS-ANIMATED-DECLARED 80, GREY-DIFFUSE-NAMED 4. No
FAIL-NO-MATERIAL, no FAIL-DEFAULT, no FAIL-JUMP, no ANIMATED-OTHER,
no NONFINITE: every drawn renderable object carries a real material,
nothing sits in Blender default grey, and no colour jumps mid-span
outside the declared highlight families.

## Animated look

Look materials 81, animated 47, static 34. Animated families:
boat-map 20, grid-glow 26, b048-mix 1 — exactly the families the
boat-colour and origin-grid audits already own, plus the B048
deep-teal mix on B048 | Phosphor. Animated-declared keys 80 by
material family: Speed grid 54, Map 25, B048 1. Object colour never
animates while drawn and material alpha never fades (diffuse alpha
below 1: 0), consistent with the exit audit's FADE 0.

## Shared vs local, duplicate copies

Materials 224, local 224, linked 0, emission 224, blend HASHED on
all. Single-user materials 91, shared 133, max users 77. The source
carries every material as a local copy; nothing is linked. Duplicate
material bases 1, members 18 (the Speed grid Grid copies), divergent
0, series-divergent 0: the copies agree exactly, so they are one
material copied, not eighteen looks.

## Grey diffuse, named

Grey-diffuse materials 2: B001 | LLM | phosphor and B007 | Google |
phosphor, on keys B001 | LLM, B007 | Google and their instance keys
(GREY-DIFFUSE-NAMED 4). Diffuse is not the rendered colour on an
emission material, so this is named, not failed — but the grey is
Blender's default value sitting in the file, and GEN must set the
phosphor look explicitly instead of inheriting it.

## Decisions for U4-GEN-INPUTS

(1) GEN material check re-proves zero missing, default, jump and
undeclared-animated verdicts; any new animated look declares its
family before spec fill. (2) GEN links the workshop set and
generates boat-map and grid materials from the kit; the 224 local
copies are never carried forward, and the 18 identical Speed grid
Grid copies collapse to one shared material. (3) Phosphor emission
is set explicitly in GEN; default grey diffuse is never inherited.
(4) No material fade is introduced silently: exits stay scale/pop
unless a fade is declared per asset.

## Named limits

Emission node input colours are not stored except the look channels,
so rendered brightness and shader mix weighting are not judged.
FONT keys are judged for material presence, default and animation
only; label role colour is out of scope. Material slots are read
from the static dump; a slot swap mid-span would not be seen.
