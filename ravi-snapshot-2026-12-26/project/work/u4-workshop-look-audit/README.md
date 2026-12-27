# U4-WORKSHOP-LOOK-AUDIT — Unit 4 workshop look vs locked Unit 3 (Dec 26, 2026)

Read-only prep the first Unit 4 build consumes. Rule (environment rung
of Hadi's decision ladder): the same environment has the same look
everywhere — workshop lighting, shadow method and softness, materials,
the permanent LANGUAGE MODELS sign. The workshop is one linked set
(`kit/workshop_set.blend`, linked into locked Unit 3 GEN); the Window
wash sun, the sign, set materials and the render preset are never
per-unit overrides (`kit/WORKSHOP_SET.md`).

Evidence: `audit.py`, `members.csv`, `known-bad.log`, `run.log`,
`rerun.log` (re-run diff-empty) beside this file.

## Known-bad first, PASS

Locked Unit 3 set members judged against the locked reference: PASS
639, no MOVED, ABSENT, SCALED or NONFINITE. Plants through
classify()+judge() together: moved member MOVED, hidden member
ABSENT, shrunk member SCALED, NaN member NONFINITE, extra member
EXTRA, lowercase `window wash` near-miss not judged, instance key
judged. Light plants: moved sun FAIL-ROTATION, shadow off
FAIL-SHADOW-OFF, energy drift FAIL-ENERGY, colour drift FAIL-COLOR,
NaN energy NONFINITE; contract sun PASS.

## Census

Every Unit 4 dump key classified: keys 1516, judged 717 (set members
and their instance keys), near-miss 18 named in `run.log` (radial
light rigs, highlights, boat/home lamp and window props), other 781
named unjudged, difference 0.

## Membership

Set file objects 639; Unit 4 objects in the set collections 664;
common 637, extra 27, missing 2.

- Missing from Unit 4: `Set rest | Back bench sign` and
  `Set rest | Ceramic tray` — the set's collection-instance rigs for
  sign and tray. Unit 4 carries local copies instead.
- Extra in the set collections (named in `run.log`): the lamp assembly
  (`B007 | Lamp`, `Lamp | fitting` family, `Lamp | spiral` family,
  `Lamp | opal glass`), `B007 | Amber spill`, `B007 | Google`,
  `B001 | LLM`, `B006 | Two possibilities`, `B006 | next step`, the
  `Echo |` fork family, `Glint` and the `Ray` family. The lamp
  assembly and spill are exactly what `kit/build_workshop_set.py`
  removes from the set; the rest are beat props living in set
  collections.
- Unit 4 source libraries: none. The workshop in the source is a
  local copy, not the linked set — a divergent route. GEN links
  `kit/workshop_set.blend`; it does not carry the local copy forward.

## Members judged

Verdicts over the common members: PASS 626, ABSENT 10, ANIMATED 1.
Static members sit exactly where locked Unit 3 has them: pos_dev max
0.0000, basis_ratio range 1.0000..1.0000. PASS drawn full 618; PASS
not drawn every frame 8, the CRT housing family at drawn 1949 (the
terminal leaves at the end, inside-the-computer beat — declare the
exit or keep it drawn). ANIMATED named 1: `Camera | Wide → Tray`
(the unit's own camera, not set look). ABSENT 10: the whole sign
family (`B007 | LANGUAGE MODELS`, `B007 | On the back bench`, the
`Models |` members) — the sign defect the sign audit already owns;
restoring it is in `U4-GEN-INPUTS`.

## Light rig and shadows

Lights 1: `Window wash`, type SUN, energy 2.8700, color 1.0, 0.9300,
0.8200, shadow True, rot 0.6879, 0.0, -1.1325, matrix_spread
0.000000, verdict PASS. Energy and colour channels are constant at
the contract values on every frame (min equals max in `run.log`).
No second light, no moved sun, shadows on: shadow direction and
softness match locked Unit 3 by construction.

## Render and materials

Scene engine CYCLES, view Standard, exposure 0.000, gamma 1.000,
world Atelier black. Cycles samples 3, adaptive False, denoise
False, max_bounces 0, transparent 5, device CPU, filter 1.5 — the
kit preset values. Set materials 70, used-by-common 55,
not-in-set 0: no common member carries a material outside the set.

## Decisions written into U4-GEN-INPUTS

Link the workshop set, never carry the local copy; sign restored
(sign audit decision stands); lamp assembly, spill, Google, LLM,
Echo, Glint and Ray extras are beat props or removed-from-set items,
never set overrides — each lands in its beat layer or is declared;
CRT housing exit at the end declared or kept drawn; sun, shadow,
materials and preset need no decision, they already match.

## Named limits

Dump presence, matrix, channels and inventory only: shader-level
material values, sun angle (not in the inventory dump; rotation,
energy, colour and shadow are), and rendered pixels are not judged.
Animated members are named, not frame-compared across units. The
reference is locked Unit 3 GEN c01 plus the set file it links.
