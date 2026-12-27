# U4-DUMP-ACCEPT — constant-Fac clear-copy waiver + unreadable judging (Dec 26, 2026)

Unit 4 dump acceptance now PASSes. The 45 `Clear plate | *` copies never reach the
picture: Mix Fac is constant 0.0 (unlinked, unkeyed), Image 1 is the ViewLayer
Render Layers node, and ViewLayer excludes `Dissolve | linked surfaces`.

## What changed

- `unit1-inventory/inv_method/dump_build.py` (additive): inventory now records
  `scene.render_post` (use_compositing/use_sequencer/use_single_layer),
  `scene.view_layer_collections` (per-layer exclude/hide_render tree), and
  `scene.compositor_nodes.detail` (node counts/names/mute, Mix blend/use_alpha/
  use_clamp, Fac default + link state, RLayers scene/layer, links by socket
  INDEX — Mix has two inputs both named "Image"). Re-ran inventory only on the
  Unit 4 reference under `render-slot/blender.lock`, read-only, hash
  `e6ecc3aa…4901` before/after; diff vs the previous inventory is additive-only
  (`inventory-diff.log`; one pre-existing pointer-address string differs).
  New `unit4-build/dump/dump-v3.json` installed.
- `unit2-build/check_dump.py`: two exact clear-copy shapes, never mixed.
  Keyed (Unit 2): `dissolves`+`background` props, Fac F-curve with change
  intervals, out-of-dump boundary as before. Constant (Unit 4):
  `background`+`lesson` props, Fac default exactly 0 from the bound inventory
  detail record, no tree F-curves/drivers/NLA, exact 4-node wiring
  (ViewLayer→Mix Image 1, Under the prints→Mix Image 2, Mix→Composite),
  no muted node, render_post exact, ViewLayer excludes exactly the Dissolve
  collection. Same S1/S5–S8 source enumeration (scene anim incl. scene-level
  owner, handlers, sequencer, groups) as the keyed shape. Fac > 0, Fac keyed,
  Fac linked, swapped wiring, shape/props mismatch, extra node, missing
  detail record all refuse by name.
- Unreadable channels judged against `ch.f32` itself: channel in header,
  error `KeyError@f<N>` for its own object, finite before N, NaN from N to the
  last frame, no NaN/inf anywhere else. Non-empty set passes only under
  `--allow-unreadable N` exact (named waiver). Unit 4: 10 channels, NaN
  f1865–1962; listed in `unit4-build/dump/v3-acceptance.json` as a boundary —
  spec fill must not read those channels from f1865 on.
- `unit4-build/run_u4_dump.sh` acceptance line carries
  `--exclude-clear-copies 45 --allow-unreadable 10`.

## Proof (re-run right before code-done; logs beside this file)

- from PROJ `python3 unit2-build/check_dump.py --selftest` — PASS 94/94, incl.
  23 constant-shape known-bads and 9 unreadable known-bads (`selftest.log`,
  `final-proof.log`). Edited files parse under Blender's Python 3.11.
- from PROJ `python3 unit2-build/check_dump.py unit4-build/dump v3 --frames 1962 --sha e6ecc3aafe98557c0d0aa69472a14cc98b487729cd687cd3354fb0f38dc24901 --inv unit4-build/dump/dump-v3.json --exclude-clear-copies 45 --allow-unreadable 10`
  — `CHECK_DUMP v3 PASS`, boundary constant-fac-0, 0 out-of-dump frames,
  unreadable 10 (`acceptance.log`, `regressions.log`). Without
  `--allow-unreadable` it FAILs naming all 10.
- Regressions: Unit 2 keyed acceptance PASS (297 copies, 326 out-of-dump
  frames), Unit 3 v6 PASS (`regressions.log`).
- Known-bad catalogue over the constant-shape inventory
  (`probe_catalogue.py`): first run found crashes on malformed records
  (unhashable names, mixed-type sorts, layer KeyError) — fixed to refuse by
  name, plus duplicate-object / visible-not-recorded / groups-not-recorded /
  anim-shape tightening. Remaining catalogue survivors are fields this check
  does not consume (inventory `frames` — judged in `check()`; prop VALUES and
  collection lib spelling — presence/shape only; node fields irrelevant to
  the proven wiring, e.g. RLayers blend_type; action name) or equivalent
  mutants (node/object order swaps). Not-applicable shapes: boundary_and_span,
  timestamp_value, matrix_improper, extent_vs_origin (no spans/timestamps/
  matrices/extents in this record).

## Named limits

- Constant shape unproven item: Python side effects outside frame/render
  handlers (text modules, add-ons, driver-namespace functions) — same named
  limit family as the keyed shape, written into the acceptance JSON.
- Header `unreadable` missing now refuses by name (old fd-/wd- proof dumps
  predate the field and would refuse; current dump scripts always write it).
- Inventory detail is only as bound as the inventory itself (existing waiver
  family: produced by the committed `dump_build.py` from the reference;
  reviewer re-runs it).
