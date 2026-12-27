# U3-UNIT-PIN-REPIN — code-done

Re-pinned the stale Unit 3 unit compare pin through the pin writer only; no hash hand-edited.

## What was stale

`draft/u3/compare.json` (pinned_by U3-NO-ZAXIS-LEADER, 01:37 EST) named
intended-differences `f2a4c5d4`; live is `ac13f071` after the GridRing ring +
leader-rig-ends declarations. c01–c05 chunk pins already carry `ac13f071` and
win over the unit pin, so nothing live refused; a future chunk without a chunk
pin would have refused by name.

## Action

From PROJ (`~/workspace/projects/section-zero-blender`), dry run then write,
both under cpulock:

- from PROJ `python3 draft/pin_compare.py u3 unit3-build/compare_gen_u3.py unit3-build/dump-gen gen v6 U3-COMPARE --by U3-UNIT-PIN-REPIN --note "unit pin re-pin after GridRing ring + leader-rig-ends intended-differences declarations (ac13f071); c01 dump, chunk pins unchanged"` — log `pin-dry.log`, rc 0, printed pin with intended `ac13f071`.
- Same command with `--write` — log `pin-write.log`: `pinned u3: 5 inputs, honest PASS frames [1, 842]`.

The writer traced the compare's reads itself (5 inputs); honest PASS is the
writer's own refusal gate, not a claim typed here.

## Proof

- from PROJ `python3 work/u3-unit-pin-repin/verify.py` — log `verify.log`,
  ALL OK (14 PASS): unit pin reads valid via `film_gate.read_pin("u3")`,
  pinned_by U3-UNIT-PIN-REPIN, intended pin == live `ac13f071d3e9`,
  `inputs_problem` none, script pin == live `e60ccf727541`; unit pin equals
  the c01 chunk pin except note/pinned_at/pinned_by (same dump-gen, same
  inputs); c01–c05 chunk pins all read valid with no input problem.
- Hostile, in the same verify: the old stale intended hash `f2a4c5d4…` in a
  pin copy is refused by name (`compare input
  unit3-build/spec/intended-differences.json edited since it was pinned…`);
  a non-hash input entry is refused by name.
- Boundary: `before-sha.log` / `after-sha.log` over unit pin, c01–c05 chunk
  pins, c01–c05 film-checks and intended-differences: only
  `draft/u3/compare.json` changed (`517fb2d3…` → `dff0dd4e…`). C3/C4 delivery
  boundary untouched; no scene/spec/dump file touched.

## Limits

- The unit pin still names the c01 dump (`unit3-build/dump-gen`, frames
  1–842), as before: it is the fallback for a chunk without its own pin, and
  chunk pins remain the contract for c01–c05. Not removed: film_gate's
  absence path refuses by name, but a fresh unit pin costs nothing and keeps
  a chunk-pin-less chunk judgeable against c01's blend only where that blend
  matches its manifest.
