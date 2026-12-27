# U3-LOOK-HONEY-EXPOSE — cause and proof

## Verdict: the library was never wrong; the dry-run fake was

Brief premise: `Map | canoe | head honey W4b` Body inputs[0] exposed as one
scalar in `unit3-build/assets/u3_props.blend`, look.json animates RGB 0/1/2.
Measured in Blender (read-only, blender.lock, no save —
`probe_library.py` / `probe-library.log`): both honey materials (canoe,
hovercraft), the galleon glow and the speedboat sheen head already carry
per-component exposure exactly as the kit contract wants:

- Body/Bounce Color input ← `Look colour | Body|0` (ShaderNodeCombineColor)
- each component ← `Look add | look|<mat>|Body|0|<idx>` (Math ADD) with
  rest 0.234551 / 0.205079 / 0.162029 = frame-1 key values, Attribute
  (VIEW_LAYER) prop `look|<mat>|Body|0|<idx>`; socket alpha 1.0.
- Prepared by U3-ASSETS-ARROW-MATERIALS (`unit3-build/add_arrow_materials.py`,
  proof `unit3-build/proof/u3-arrow-materials.json`: 81 look inputs,
  library SHA after = 22a5d50d…, still the live SHA).

v6 animated the colour directly: look.json honey rows are the v6 node-tree
action keys per RGB component (Body 45 keys/component, Bounce 49, values
vary: Body R 0.235→0.440, Bounce R up to 1.480). Spec-side is already the
exact per-component form; no spec edit, no library edit.

## Root cause of the L5_look assert

Honey/glow/sheen materials are arrow-only: fake user in the library, no
layout object user. The real builder links them in L2c
(`build_unit.L2c_link_arrow_materials`) from the assets library, prepared.
The dry run seeded look setups only for materials with a layout user
("sourceless" owners seed nothing), so honey arrived via the fake
`libraries.load` as a bare FakeMaterial whose sockets default to
scalar-Attribute-linked — `ensure_look_input` then correctly refused a
colour group on a scalar exposure. A hand-model divergence, not a film
defect: the real C3 build would not have hit it.

Fix landed concurrently by sibling job U3-SHEEN-HEAD-EXPOSE (same class,
sheen head / C4): `kit/dryrun_build.py` `_prepared_look_setup` +
`state['look_groups']`, so a material linked through the fake
libraries.load carries its prepared per-component exposure.
I did not edit dryrun_build.py (one writer); I verified the result.

## Proof (this folder)

- `dryrun-before.log`: C3 1303-2188 FAIL, L5_look scalar assert (reproduced).
- `probe-library.log`: real library exposure, both honey + glow + sheen.
- `probe-dryrun-fake.log`: fake L2c link now yields CombineColor;
  builder's `ensure_look_input` returns components [0,1,2] for canoe
  honey and galleon glow, Body and Bounce.
- `dryrun-after.log`: C3 1303-2188 **PASS, all layers ok** (L5_look ok).
- `dryrun-1-842.log`, `dryrun-843-1302.log`: C1/C2 dry runs PASS.
- Library SHA before == after == 22a5d50d61e920bb…: **no library change,
  no re-pin, C1/C2 builds unaffected** (nothing they bind to moved).

## Limits

- Hovercraft honey is scoped out of C3 look params (its arrow is a later
  chunk); its library exposure is verified above, and the same fake fix
  covers it when its chunk scopes it in (sheen/C4 dry run is the sibling
  job's proof).
- The dry run models prepared exposure from spec groups; it cannot see a
  library that lost its Combine Color. The real-library probe above is
  the evidence for honey/glow/sheen; a census of node setups would be a
  between-units job, not this one.
