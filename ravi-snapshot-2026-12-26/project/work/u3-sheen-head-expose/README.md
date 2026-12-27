# U3-SHEEN-HEAD-EXPOSE — root cause was the dry-run fake, not the library

Brief premise corrected by measurement: `Map | speedboat | line | sheen head`
in `unit3-build/assets/u3_props.blend` already exposes Body inputs[0] AND
Bounce inputs[0] per component through Combine Color (prepared by
U3-ASSETS-ARROW-MATERIALS, proof unit3-build/proof/u3-arrow-materials.json).
Blender probe (probe_library.py, no save, blender.lock): both inputs linked
from `Look colour | Body|0` / `Look colour | Bounce|0` (ShaderNodeCombineColor),
components Attribute(View Layer, look|...|Body|0|0..2) + ADD(rest
0.2345505803823471 / 0.20507873594760895 / 0.16202937066555023), matching
spec/look.json v6 rows (13 keys/component, f1 values = rest, CONSTANT extend).
Library SHA-256 unchanged before/after: 22a5d50d61e920bb15d918f03f2ca8647043e231e3ad4af12096e3df2b3059b7.
No library edit, so nothing stales: no u3_props SHA change, c01/c02 pins and
manifests untouched. No spec edit. leaders/sets/intended-differences/compare untouched.

Real cause: arrow-only materials have no layout user, so kit/dryrun_build.py
seed() never seeded them; they arrive via libraries.load in L2c
(L2c_link_arrow_materials) as bare FakeMaterials whose sockets read as one
scalar Attribute, and L5_look rightly refused the 3-component group. Same
class as U3-LOOK-HONEY-EXPOSE (canoe/hovercraft honey, galleon glow, sheen
shaft bands — all 28 arrow-only materials).

Fix in kit/dryrun_build.py only:
1. `_prepared_look_setup`: models the prepared library exposure (scalar =
   ADD(Attribute prop, rest); colour = ADD per component into Combine Color),
   applied in `_LibrariesLoad._linked_id` to materials whose owner has look
   groups (seed() records state['look_groups']). Census cannot read node
   trees; like the existing scalar seeding this models the asset-session
   obligation — the GEN session's ensure_look_input read-back against the
   real library is the evidence, probe-verified above.
2. Sourceless-owner guard: arrow/leader materials declared in
   arrows.json/leaders.json are sourced from the assets library
   (L2c_link_arrow_materials), not sourceless.

Proof (logs beside this file):
- dryrun-before.log: c04 FAIL L5_look scalar assert (reproduced).
- dryrun-2189-2948.log PASS, dryrun-2949-3461.log PASS,
  dryrun-3462-4084.log PASS, dryrun-1303-2188.log PASS (honey chunk too).
  Commands from PROJ: `python3 kit/dryrun_build.py unit3-build/spec --range 2189-2948` etc under cpulock.
- dryrun-selftest.log: DRYRUN SELFTEST PASS (0 failures).
- probe-known-bad.log: honest prepared PASS; bare scalar socket FAILs by
  name ('one scalar'); wrong-prop prepared setup FAILs by name.
- probe-library.log + lib-sha.txt: real library per-component, SHA unchanged.

Named limit: dry run still cannot judge a genuinely scalar/unprepared
library material (census reads no node trees); that refusal happens in the
real GEN session via ensure_look_input, as before for layout materials.
Queue time: cpulock waits up to 640 s (other workers), work itself minutes.
