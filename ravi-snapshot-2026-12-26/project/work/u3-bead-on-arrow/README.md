# U3-BEAD-ON-ARROW — bead rides the built speedboat arrow; C6 rebuilt, compare PASS, draft drawn

Dec 26 2026, worker e07a5785. Skills: worker_build, section_zero_unit_upgrade, section_zero_standards.

## Cause (measured, work/u3-gen-c6/README.md)
C6 compare FAIL 26, all presence: `Shimmer bead | speedboat | rim/core` drawn in v6 f3926-3938,
not drawn in GEN. GEN bead world scale ~1e-5 at f3932 (v6 1.0), sitting at the hub.
Spec anim was correct (local x 0.0150708→0.708329 f3925-3939, scale 1e-5→1→1e-5).
Library/layout `matrix_parent_inverse` basis norm was 1e-5 (-61deg rotation, z 0.04) — the only
mpi-norm outlier in layout.json. Extraction reparented the bead off excluded `Vector | speedboat`
at frame 1, when that rig sat at uniform 1e-5 pop scale, preserving world exactly; the mpi
absorbed the pop scale. A spec-anim x1e5 compensation was rejected as a symptom patch.

## Decision (film)
The bead belongs to the built speedboat arrow: in v6 it rode `Vector | speedboat`, local x is
distance along the shaft, it turns with the arrow in the heading episode 3704-3849 (undrawn) and
sweeps drawn 3926-3938. GEN arrow axis is seated at hub height z 0.1442; v6 bead/shaft axis was
z 0.124, so merely normalising the mpi would sweep 0.0202 below the GEN shaft. Fix both: correct
the library mpi at source AND reparent onto built `Vector | speedboat` (identity mpi, basis/anim
untouched), so the centre rides the GEN shaft at the v6 along-distance.

## Changes
- `unit3-build/extract_u3_props.py`: reparent off an excluded parent whose basis is uniform pop
  scale (max norm <1e-3, near-uniform) normalises basis columns to rotation, carries orientation +
  translation into mpi, asserts det~1; otherwise world-preserved as before. Proof rows distinguish
  `pop-basis-normalised` from `world-preserved`.
- Library `unit3-build/assets/u3_props.blend` corrected in place (fix_library.py, blender.lock):
  mpi norms 9.999999e-06 → 1.0, translation unchanged. SHA 22a5d50d… → a81f68da…
- `unit3-build/spec/layout.json`: bead mpi refreshed from live library census; mpi-norm outliers: none.
- `unit3-build/spec/arrows.json`: declared `arrow_children[0]` bead rim → parent `Vector | speedboat`,
  identity mpi, reason recorded.
- `kit/arrow_layer.py`: `declared_arrow_children` validation, refuses by name (non-list, non-dict,
  unknown keys, empty/duplicate object, unknown arrow, parent not built arrow root, malformed/
  non-finite/bool mpi, pop-scale/sheared/reflected mpi basis, bad last row, missing reason).
- `kit/chunk_scope.py`: arrow children of skipped map arrows dropped + recorded; history kept;
  malformed entries stay for plan validation. (C1 zero-map scope works; C6 keeps the bead.)
- `kit/build_unit.py`: L6d reparents declared arrow children (child+parent must exist, child
  editable, parent took asserted, logged). `kit/dryrun_build.py`, `kit/preflight_build.py` updated.
- `unit3-build/spec/intended-differences.json`: `bead-on-arrow` span 3704-3939, rim+core,
  presence_judged true, geometry proof vs GEN shaft at v6 along-distance, tol 1e-3, known-bad
  pre-fix values recorded.
- `unit3-build/compare_gen_u3.py`: bead geometry judge on drawn frames; presence still fails if
  missing (presence-cover skips presence_judged entries).
- `kit/test_chunk_scope.py`: stale galleon-leader assertion (leader removed by Hadi story-order
  correction Dec 26 01:05) now asserts empty more_items + arrow-child scope drop by name.

## Evidence (this folder)
- before.log: bead_proof on pre-fix dump rc1 — worst axis dist 0.0202, along err 0.693088,
  basis err 0.99999, 370 fails.
- probe.py/probe.log: ALL PASS (honest + 10 hostile refusals + C1 drop / C6 keep).
- tests.log: test_arrow_layer rc0; check_u3_assets rc0 (kept 778, library 778, materials 282,
  collections 11, arrow-material preflight 41).
- test-chunk-scope.log: TEST chunk_scope PASS (0 failed).
- dry-c06.log / dry-c01.log: dry runs PASS all layers.
- compare-before.log: new compare on old broken dump still FAIL 26 presence rc1 (presence not covered).
- build-c06.log: L6d arrow children ['Shimmer bead | speedboat | rim']; BUILD OK.
  Composition bad 32 includes bead rim/core err 0.0202 at proof frames = declared hub-height lift
  vs layout-parent expectation (information only, same class as B033 camera children; compare judges).
- dump-c06.log: EVALDUMP OK gen keys 1651 channels 1241 not_evaluated 0.
  Blend fdbc8d35bdf12fe99c5b25ac605ef99b6cb1c5be0e776804b99587526d258733.
- proof-compare.log: BEAD PASS worst axis_dist 0.0, along_err 0.0, basis_err 2e-06;
  U3-COMPARE PASS fails 0 frames 3432-4084, bead judged 26, boat_arrow 7836, camera worst px 3.6e-05.
- pin-c06.log: pinned draft/u3/c06/compare.json, 5 inputs, honest PASS [3432,4084].
  (First pin attempt refused rc4: proof job label is U3-COMPARE, not U3-GEN-C6 — refused by name, nothing written.)
- draft-c06.log: 209 frames, step3/40%/samples1, draft-frames PASS.
- record-c06.log: every-frame-compare PASS; unit-gate PASS (G0/G8/G9/G10/G11 clear/FONT).

## Consequence: c01-c05 stale, honestly
Library, arrows.json, intended-differences.json and compare script changed, so c01-c05 draft
manifests (library input SHA) and compare pins are stale for later joined delivery. The bead is
undrawn in c01-c05 (scale anim 1e-5 until f3925), but provenance must not be falsified by editing
manifests: registered U3-REBIND-C01-BEAD … U3-REBIND-C05-BEAD (rebuild, re-dump, compare, re-pin,
redraw, re-record; c04 re-classify gate pairs; c05 photo-apply re-apply), added as dependencies of
DAILY-U3-C6. Delivered C5 files in ~/workspace/your_files/unit3-c5/ untouched (frozen for review).

## Limits
- C6 not delivered; DAILY-U3-C6 after REV-U3-GEN-C6 right way + rebinds + DAILY-U3-C5 delivered.
- Fleet-thread keep/drop (3246-3643) and Q4 overlapping arrows remain Hadi judgments; threads kept.
- U3-CHECK-SKELETON-LIVE ran concurrently touching kit/chunk_scope.py area; this job's edits verified
  intact after (grep counts + test_chunk_scope PASS + C6 build/dump/compare PASS on final code).
