# U6-GEN-C1 — Unit 6 GEN chunk C1 (frames 1-702), as-is build

Built Dec 26 2026 evening EST. Spec complete GEN merged; dry run PASS.
Blend: unit6-build/gen/u6-gen-c1.blend (sha256 in summary.log).
Dump: unit6-build/dump-gen/gen (frames 1-702).
Draft: your_files/unit6-c1/Unit-06-C1-draft.mp4 (chunk alone; Unit 5 join later)
plus Unit-06-C1-still-f0359.png full-res still (busiest frame 359).
Draft frames: 234 in draft/u6/c01, every 3rd frame, 40%, Cycles samples 1.

## Minutes per stage
- Lock wait for build: 76 min (Unit 5 as-is full render queued ahead;
  two flock -w 1800 timeouts, re-queued, never killed; one runtime restart
  killed a waiter, verified no blend/dump, re-queued).
- Build: 93 s. Dump: 39 s. Compare: 3 s.
- Draft lock wait: 14 min. Draft render: 448 s. Still: 13 s. Assemble: 7 s.

## As-is skips (failing verify steps skipped + listed, build never stopped)
Plain kit/build_unit.py stops at builder verify; wrapper
work/u6-gen-c1/build_asis_u6.py records and skips only the failing verify
asserts, all layers unguarded. Skips: 3
1. Camera verify: 9 frames over rotation tol, first f1327, worst
   1.837e-03 rad f1406, in C1 0. (C3 range, not this chunk.)
2. verify_hide: hide_render listing differs at 5 sample frames — kit-built
   Arc | arc-0..3, Axis dash | axis-0, Glow run | house mean hidden in
   scene but undeclared in spec hide partition.
3. verify_layer (arrows): 24 problems at f2323 — 23 shaft floor-driver
   radial scale not uniform (e.g. canoe 4.31644..4.3183), house mean head
   geometry off plan by 0.0175 u.
Builder verify otherwise: composition bad 0 missing 0; facing 9 labels
worst 5.39e-04 rad; selftest FAIL 23/26 (information only).

## Compare vs v5g (compare_u6.py, intended-differences as declared)
FAIL, 173 failure entries: colour 58, matrix 40, presence-mismatch 54,
drawn-in-ref-not-in-gen 16, drawn-in-gen-not-in-ref 5.
Camera judged vs rig.mf9 intended path: worst 6.129398049115053e-07 PASS.
Main fault families (full list compare.log / compare-proof.json):
- Kit arrow Head | */Shaft | * matrix vs reference heads/shafts all 702
  frames (worst matrix 4.498) — replacement not declared in
  intended-differences in compare vocabulary.
- Pin | */Nucleus | * presence-mismatch all frames; Head | mean,
  Shaft | mean drawn-in-gen-not-in-ref; Mean/Step/House heads+shaft
  drawn-in-ref-not-in-gen (house heads absent in GEN = story order, but
  undeclared); Origin grid + z rulers drawn-in-gen-not-in-ref undeclared.
- Drum/label colour errors ~3.5e-04 over tol 1e-04; label #2 duplicate
  keys matrix/colour (Follow/ID/Role cutter+houseboat f664-692 area);
  drum presence off-by-one at entrances (f102/120/141, f698-699).

## Film checks
- Story order: PASS (story.log) — house, leaders, workshop sign absent
  in C1; drawn keys 199 of 562, busiest frame 359.
- Screen floors: cannot judge (rc 2) — unclassified U6 candidate names
  (Head | *, Arc | *, Home ** | detail/gold/line/rim, grid z rulers)
  in unit3-build/check_screen_floors.py patterns. Named gap, needs owner.
- film_gate record/deliver: NOT run — no draft/u6/chunks.json table and
  no draft/u6/compare.json pin exist. Named gap; draft files produced
  directly (draft_preset + manifest via draft_core.prep_chunk, manual
  assembly mirroring assemble_draft seq/encode). Compare FAIL would
  refuse delivery through film_gate in any case.

## Evidence
summary.log (python3 work/u6-gen-c1/summary.py), build-dump6.log,
compare.log, compare-proof.json, story.log, screen-floors.log,
draft2.log, assemble.log, dryrun.log — all in work/u6-gen-c1/.
