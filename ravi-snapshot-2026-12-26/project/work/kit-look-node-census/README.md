# KIT-LOOK-NODE-CENSUS — prepared look setups checked against the real libraries

Named limit closed: `kit/dryrun_build.py _prepared_look_setup` models a
library material's prepared look exposure from spec groups and cannot
see a library that lost its Combine Color (U3-LOOK-HONEY-EXPOSE /
U3-SHEEN-HEAD-EXPOSE limits). Real GEN `ensure_look_input` refused by
name, so no silent film — but only inside the admitted session.

## What landed

- `kit/blend_census.py`: new `material_node_trees(path)` (additive;
  `census()` untouched, diff vs `blend_census.py.pre` here is only the
  new function). Plain-Python SDNA read of every Material's node tree:
  nodes (idname, custom1, Attribute name/type from NodeShaderAttribute
  storage), inputs (name, socket idname, stored default, feeding node
  + output index). Linked materials declared (`library` set, tree
  None); unresolvable pointers, cycles, duplicate node names and
  double-linked inputs refuse by name.
- `kit/look_census.py`: judges every look group of a unit spec against
  the libraries that spec links (assets.json/sets.json library/path/
  asset fields — the fields build_unit reads), mirroring
  `ensure_look_input`/`exposed_param`: owner exactly once, node/input
  exist, colour group fed by Combine Color with per-component
  Attribute/Math-ADD exposure, scalar group direct or via Combine
  component 0, exposed prop == spec prop, VIEW_LAYER, ADD, finite
  rest, stale unanimated-component exposure named.
- `kit/test_look_census.py`: synthetic known-bads + live census.
- `kit/ci.py` + `kit/CI-TIERS.md`: `look-census` check, REPORT tier
  (nothing in front of Blender/draft; GEN read-back remains the gate).

## Proof (logs beside this file)

- from PROJ `python3 kit/look_census.py` — PASS (`live.log`):
  unit1 17 groups/0 multi, unit2 16/16, unit3 299 groups/274
  multi-component, 0 problems. Every multi-component group in every
  live spec is prepared per-component in its real library, incl.
  arrow-only fake-user honey/glow/sheen materials.
- from PROJ `python3 kit/test_look_census.py` — 27 PASS, FAILURES
  none (`test.log`). Brief known-bad first: scalar exposure for a
  3-component group named. Also: unlinked colour, lost Combine
  component exposure x3, wrong prop, non-VIEW_LAYER, non-ADD, NaN and
  bool rest, stale unanimated component, owner missing/twice, missing
  node/input, unlinked scalar, 6 malformed-param shapes.
- Consumer: `blend_census.census(u3_props)` still 282 materials /
  778 objects. `kit/test_ci_tiers.py` (`ci-tiers.log`) fails T1/T8/T12
  on pre-existing gaps only (photo-apply in CHECKS with no TIERS
  entry — present in `ci.py.pre`; 3 ops test files undiscovered,
  owner KIT-CI-TIERS-DISCOVERY-R2); look-census tier/MD row verified
  in sync manually.

## Limits

- Judges the libraries a spec declares in assets/sets; a material
  arriving only through a nested link inside another library is
  reported owner-missing by name, not silently passed (none live).
- Rest values are checked finite, not against spec key values: rest
  correctness is the GEN build's keying (value - rest), already
  proven per build; this census proves the setup shape exists.
- Node-group-internal look setups are out of scope: look owners are
  materials, judged at their top-level tree, as ensure_look_input does.
