# U4-ASSETS — Unit 4 props library (Dec 26, 2026)

Output: `unit4-build/assets/u4_props.blend` (Unit 3 pattern: group collections + animated root `U4 | props`,
rest geometry/materials, no actions, linked never appended). Contract for U4-SPEC-FILL:
`unit4-build/assets/groups.json` (groups + animated_root verbatim into spec/assets.json; notes = decisions to make).
Census: `unit4-build/assets/u4-props-census.json` (every v3 object, group + reason).

Tools: `unit4-build/classify_u4_props.py` (plain, dump → groups/census), `unit4-build/extract_u4_props.py`
(one admitted Blender session on v3), `unit4-build/check_u4_assets.py` (plain census check + known-bad probes),
`unit4-build/smoke_u4_assets.py` (Blender link smoke, kit L2 style). Logs here: census.log, check.log,
extract.log, smoke.log, sha-after.log.

Numbers (all printed in census.log unless noted):
- dump objects 1376 = in u4_props 459 + excluded kit_built 141 + linked set 636 + dictionary rigged_assets 39
  + camera 1 + deleted leftover 100; unjudged 0.
- excluded: boat arrow rigs 13 (with shafts/heads), v3 grid parts, fine leader roots 13 + other leaders/tether.
- clear plate copies not carried 33 (view layer the composite never shows).
- prepared: fade properties 459, fade materials 127, look inputs 131 (look params 391 on look materials 79),
  arrow leader materials 15 (arrow only fake user 2).
- v3 SHA-256 unchanged before/after (sha-after.log, extract proof asserts it).
- smoke: props_in_shot 459, overrides 456, plain_linked 3 (smoke.log).

Open decisions (groups.json notes): Z axis twice risk ("B036 | Speed axis" vs kit grid z_axis spindle at the same hub);
camera-parented B040 / B040 | Photograph / Flash need layout re-parent to the built camera.
