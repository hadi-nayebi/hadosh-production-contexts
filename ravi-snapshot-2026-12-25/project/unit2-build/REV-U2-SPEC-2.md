# REV-U2-SPEC-2 — verdict: shortcut (narrow)

Review 2026-12-25 05:58–06:00 EST. No Blender/ffmpeg/full CI; probes under
cpu.lock nice 15 (scratch/rev-u2-spec-2/probe.py).

## What holds (independently probed)
1. **P1 starts only.** Presence runs: baseline [1,1511], Datum [17,1511],
   Datum.001 [38,1511], Registration 2/4/8 [24/28/35,1511] — starts −24 f,
   exits stay visible to f1511 / hidden from f1512. Hide plan hidden runs end
   [1512,2748] for all six. extract_spec asserts P1 anim keys inside the
   f39–67 build window; roundtrip presence reference is start-only and its
   exit-shift −24 f known-bad FAILs.
2. **Builder consumes layers in code.** spec_eval.hide_layer_name finds
   u2-hide-render (U2 keyed 548) and u1-hide-render (U1 keyed 42, identical);
   two hide layers refuse. placeholder_problems catches all four stated
   shapes (fades-placeholder.json file, INDEX order entry, fades.json status
   PLACEHOLDER any case, intended-differences PLACEHOLDER id); authored
   fades and no-fades (Unit 1) pass; build_unit.main calls refuse_placeholder
   before CI. L5b_fades calls kit/fades.apply_spec + ensure_fade_material per
   distinct member material (14 materials over the 29 walnut members, none
   material-less), linked-unprepared fails, verify fails if a fades layer
   exists but was not applied.
3. **Completeness core.** validate_spec clean on the live spec; deleting an
   anim channel, a static channel, a look param, a layout object, a hide
   object, or the assets dictionary all FAIL. Counts 1,591 = 1,223 + 297 +
   71; proof file PASS 697 channels, completeness problems [].

## Why shortcut
- **Deleting a whole assets group still PASSes validate_spec.** The assets
  check iterates groups present in the spec (`for g, v in assets.groups`)
  and never asserts the group set equals the layout group set, so the
  docstring claim "assets groups match layout groups" is false for a missing
  group — the same iterate-what's-present hole as REV-U2-SPEC item 3, one
  level up (member deletion is caught, group deletion is not).
- Same shape, builder inputs unchecked by H: perturbing assets.procedural
  content, assets.library, or render.preset/layer all PASS validate_spec
  (procedural is type-checked only; preset/library never compared), though
  the builder links/renders from exactly those fields.

## Flags (no redo item)
- kit/selftest_checks.run(unit2 spec) FAILs 18/23 (U1-specific dash/camera
  known-bads); build_unit.main refuses unless it passes, so U2-GEN-BUILD
  must generalise it or it cannot build. Not in the REV-U2-SPEC redo scope.
- fades_applied_problems with an empty material_results dict passes; today
  every fade member has materials, so L5b cannot produce that state.

## Redo (U2-SPEC-3)
validate_spec asserts set equality both ways for assets groups vs layout
groups, and compares assets.library, assets.procedural and render.preset/
layer against their declared values; known-bads: delete a whole assets
group, perturb library/procedural/preset — all must FAIL. Nothing else
changes; round-trip PASS re-proven.
