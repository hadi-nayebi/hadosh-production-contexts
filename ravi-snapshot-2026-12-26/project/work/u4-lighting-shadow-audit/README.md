# U4-LIGHTING-SHADOW-AUDIT — Unit 4 lights and shadows (Dec 26, 2026)

Read-only prep the first Unit 4 build consumes. Rules (environment
rung of Hadi's decision ladder): workshop lighting and shadow look
identical everywhere the workshop appears; one sun on contract
(Window wash, energy 2.8700, colour 1.0, 0.93, 0.82, shadow on,
fixed rotation); no silent light animation. Annotation geometry
casts no shadow (kit leader and grid builders set shadow off).

Evidence: `audit.py`, `emissive.csv`, `known-bad.log`, `run.log`,
`rerun.log` (re-run diff-empty) beside this file.

## Known-bad first, PASS

Locked Unit 3 GEN reference through the same code path: keys 1582,
lights 1, verdict PASS, energy 2.8700..2.8700, matrix_spread
0.000000. Plants through classify()+judge() together: second light
FAIL-SECOND-LIGHT, no light FAIL-NO-LIGHT, animated energy
FAIL-ANIMATED-ENERGY, animated colour FAIL-ANIMATED-COLOR, animated
rotation FAIL-ANIMATED-ROTATION, shadow off FAIL-SHADOW-OFF, point
type FAIL-TYPE, hidden FAIL-HIDDEN, data anim FAIL-ANIMATED, energy
drift FAIL-ENERGY, NaN NONFINITE; lowercase window wash near-miss
named not judged, Glowworm other named, lamp and glint emissive
judged.

## Census

Every Unit 4 dump key classified: keys 1516, judged 44 (light 1,
emissive 43), near-miss 98 named in `run.log` (highlight rods,
sunlit canopy, window joinery, shadow recess), other 1374 named
unjudged, difference 0, named unjudged 1472.

## The light rig

Lights 1, verdict PASS. Window wash, type SUN, energy
2.8700..2.8700 and colour constant on every frame, shadow True,
rot 0.6879, 0.0, -1.1325, pos -6.0, -3.0, 9.0, matrix_spread
0.000000, data_anim False, object_anim False, constraints 0,
hide_render False, users 1, lib local. No second light, no fill, no
animated sun: shadow direction matches locked Unit 3 by
construction. The sun is a local copy, like the rest of the set;
GEN links the set (workshop audit decision stands). Sun angle is
not in the inventory dump (size 0.0000 stored), so softness is
proved by the linked set, not by this audit.

## Emissive-as-light props

Emissive rows 43, drawn>0 19, drawn0 24, animated-material rows 2.
Never drawn: the whole lamp assembly, Glint and the Ray family
(drawn0 24) — removed-from-set items the workshop audit already
decided never to carry. Drawn emissive look: Home Lamp family
drawn 604 and 601, f1213..f1816 and f1216..f1816, shadow_vis
False; Radial light pair drawn 54 and 53 with animated passing
light materials (the grid pulse the origin-grid audit owns); Sash
glint family, CRT pilot light and Garden light drawn 1962,
f1..f1962. None of these is LIGHT data. Materials 224,
emission-node 224, animated-emission 81, look mat channels 537:
every material carries the kit diffuse-plus-emission shape, and
with max_bounces 0 and light_tree False in `run.log` cycles,
emission cannot light neighbouring surfaces — it is look, never a
second light source, unless GEN changes those render terms.

## Shadow setup

Inventory objects 1376, shadow_vis true 924, false 452. Shadow
false families in `run.log`: B039 62, B037 48, Drop 42, Ink 31,
B045 14, Filament 13, Glaze 13, Head 13, Length 13, Rim 13, Shaft
13, Clear plate 11 — ink, arrows, cards, grids and register
annotation, the kit shadow-off grammar. Shadow_catcher only
Window wash, holdout 0, hide_render 18, camera_vis false only
Window wash. Common names vs u3-source 999, shadow diffs 77,
u3true-u4false 75, u3false-u4true 2. The 75 are annotation
families (Porcelain pin 27, Ink 16, Glaze 12, Rim 12, Focus ring
4, Arrowhead 2) plus Fleet Houseboat and Fleet Speedboat: boat
shapes cast no shadow in the Unit 4 source. The 2 reverse are
Leader thread carrack and Leader thread houseboat: leader threads
cast in the source, against the kit annotation grammar.

## World and ambient

World Atelier, color 0.0, 0.0, 0.0, use_nodes False, anim False,
exposure 0.000, gamma 1.000. No ambient term, no world animation.
Camera & light collection excluded in neither view layer
(excluded False, False in `run.log`).

## Decisions written into U4-GEN-INPUTS

(1) GEN carries exactly the linked set's one sun and proves energy
and colour channels constant on contract, rotation fixed, shadow
on; no second or fill light, no animated sun term, ever silently.
(2) Emissive props are look-only, never LIGHT data: lamp assembly,
Glint and Ray never carried (drawn0 24); Home Lamp, pilot light,
garden light, sash glints and radial passing light declared
look-only; if GEN changes max_bounces or light_tree, emissive
lighting is re-judged before spec fill. (3) Shadow grammar declared
per family in GEN: annotation, ink, card, grid and arrow families
shadow-off; set, props and boat shapes cast — Fleet Houseboat and
Fleet Speedboat shadow restored or declared shadowless, Leader
thread pair shadow off like every kit leader. (4) World stays
black, nodeless and unanimated; exposure and gamma stay on
contract; sun angle proved through the linked set.

## Named limits

Dump channels, inventory flags and material node types only: sun
angle, static emission strength values, light linking beyond
collection exclusion, and rendered shadow pixels are not judged.
Material colour and animated glow values are the material and
origin-grid audits' scope. The shadow-diff reference is the Unit 3
source inventory, not a GEN inventory (none exists); the light
reference is locked Unit 3 GEN.
