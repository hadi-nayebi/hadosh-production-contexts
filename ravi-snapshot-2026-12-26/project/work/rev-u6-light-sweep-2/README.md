# REV-U6-LIGHT-SWEEP-2 — verdict: right way (0 must-fix)

Declarations redo closes the REV-U6-LIGHT-SWEEP must-fix exactly; glow
geometry/timing/path/length/peak stand, endpoint alpha 0.0015 only.

## Critical list covered

- Real product, live spec: 28 `Light on *` entries kind
  `removed_v6/must_not_draw_gen`, channel presence, spans short GEN
  1841-1872 (14) / long GEN 1872-1898 (14); 2 `Glow run | *` gen_only
  presence, spans = drawn_runs (step original 1843-1871, house mean
  1873-1894). Census in `probe.log`: 30 entries, inert 0. Consumer
  `unit6-build/compare_u6.py` accepts the combined kind (vocabulary
  check + removed bucket, lines 254-255/313-314 read this review) and
  its gen_only alpha>0 rule.
- Alpha (independent probe from spec color_keys, `probe.log`): both runs
  min/endpoints 0.0015 > 0 every in-span frame, peaks 0.691225 /
  0.780097 unchanged, max per-frame step 0.15. Invisible endpoint lift,
  axis-dash precedent; no pop reintroduced.
- Reruns under cpulock `--job REV-U6-LIGHT-SWEEP-2`: builder check PASS
  (`check-rerun.log`, glow=2 removed=28 gen_only=2 inert=0 hostile=7,
  incl. both inert-entry plants refused by name); dryrun 1836-2323 PASS
  (`dryrun-rerun.log`, L2c_arrows ok). check.py drift-guards its bucket
  predicates against compare_u6 source fragments — consumer coverage,
  not a count.
- Spelling/shape: census above (count outside claimed kinds 0); unseen
  plants `removed_v6/must_not_draw_gen ` (padded), `GEN_ONLY`, `gen-only`
  route to no bucket and compare's exact-vocabulary check refuses them
  by name (`probe.log`). Builder hostile 5 + inert 2 refused by name.
- Story order / Hadi flag: moment unchanged from v5g retime; flicker-vs-
  sweep remains Hadi's call on the C4 draft, flagged in builder README.
  Nothing new in front of Blender/delivery; no live files touched.

## MUST-FIX

None.

## ARCHIVE

- Dryrun dereferenced-path count 839 on rerun vs 837 claimed at build:
  live spec moved under parallel work since; PASS is the product, count
  is prose nothing reads. Dropped (review-archive.jsonl).
