# U4-GATE-ZAX-FIX — code-done 2026-12-26 14:31 EST (redo of U4-COMPARE-GATE-AUDIO, ZAX only)

Source of the must-fix: work/rev-u4-compare-gate-audio/README.md MUST-FIX 1.

## Cause and consequence
Cause: one pattern `Z_PAT=(?i)spindle|speed axis` grouped the scene's story Z axis (`Spindle | inlay`,
B036 | Speed axis) with the kit grid spindle, and the spec flag `z_axis` (which in kit/origin_grid and
kit/grid_asset governs only the KIT grid's own Z axis) was applied to both. Consequence: with the live,
approved `spec/sets.json grid.instance.z_axis = false` the gate FAILed the correct film (story Z from
f58) and PASSed a film with no Z at all. The old selftest never ran the live declaration (fixture z_axis=True).

## Fix (unit4-build/gate_u4_gen.py)
- `KIT_Z_PAT = ^GridZ\b | ^Origin grid |…| z spindle$ | \| z[+-] ruler$` — names copied from
  kit/grid_asset.py (MESH_SPINDLE 'GridZ | spindle', '<name> | z spindle' collection instancer,
  '<name> | z+/z- ruler'); any object type (the instancer is an EMPTY that draws). z+/z- `end`
  empties excluded (never render).
- Story Z = Z_PAT match that is not kit Z, MESH/CURVE/FONT (in v3: `Spindle | inlay`; the
  `B036 | Speed axis` key is an EMPTY parent and was already filtered before).
- ZAX now: kit Z drawn while z_axis false → FAIL by name; story Z drawn before intro (f58, derived
  from v3) → FAIL by name; with z_axis true kit Z before intro → FAIL; range covering
  intro..intro+30 with nothing (story, or kit when z_axis true) drawn → FAIL.
- Selftest fixture now uses z_axis False (= live) and asserts live sets.json z_axis equals it
  (config() itself still refuses the live spec by name: boats_map.json `boats` is still a
  TODO_DUMP string — pre-existing, out of scope). Two undrawn kit keys added to the real-v3 slice
  so plants use real key paths.

## Evidence
`render-slot/cpulock --job U4-GATE-ZAX-FIX -- nice -n 15 python3 unit4-build/gate_u4_gen.py --selftest`
→ rc 0, `SELFTEST PASS (48/48)` (was 41/41), log selftest.log. ZAX rows:
- z_axis false: real v3 c01 slice (f1-680), story Z from f58, kit Z undrawn → PASS ("first drawn f58")
- z_axis false: story Z planted f41-57 → FAIL "story Z drawn before the intro f58 on f41-57 (Spindle | inlay)"
- z_axis false: GridZ | spindle planted from f1 → FAIL "kit grid Z drawn while spec z_axis false on f1-680 (GridZ | spindle)"
- z_axis false: kit z spindle instancer from f58 → FAIL; Z never drawn → FAIL "not drawn in f58-88"
- z_axis true: real v3 → PASS; story Z f41 → FAIL; kit spindle from f58 only (story hidden) → PASS;
  kit spindle from f1 → FAIL; Z never drawn → FAIL
- live sets.json grid z_axis False = fixture z_axis False → ok

Known-bad on the old code (old_gate_probe.py = gate_u4_gen.py.before with HERE pointed at unit4-build;
old-selftest.log): "z_axis false with Z drawn: ZAX FAIL ... Z objects drawn on f58-680 (Spindle | inlay)"
(the correct film failing) and "z_axis false, Z hidden: ZAX PASS" (no-Z film passing). Both inverted now.

## Sound note (unit4-build/spec-sound-fill.json)
`post_compare_retime` prose: `[[P,-9]] (P in f97-133…) -> 1953 frames, 3,124,800 samples` →
`[[119,-9],[1290,-3]] (approved, U4-GEN-INPUTS-2) -> 1950 frames, 3,120,000 samples` (pairs copied
from the review README; 1950×1600 = 3,120,000). Value fields untouched; JSON parses.

## Hashes
gate_u4_gen.py before 3a14ac13… → after 313eb2a1…; spec-sound-fill.json after b9835ed0…
Diff: gate.diff. Backups: gate_u4_gen.py.before, spec-sound-fill.json.before.

## Limits
- No real GEN Unit 4 dump exists yet; judged on the real v3 reference slice (as the review asked).
- Kit Z names come from kit/grid_asset.py as of today; if the kit renames them, KIT_Z_PAT must follow.
- No Blender, nothing else touched.
