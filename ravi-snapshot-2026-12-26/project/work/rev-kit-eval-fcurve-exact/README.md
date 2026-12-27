# REV-KIT-EVAL-FCURVE-EXACT — verdict: right way

No must-fix. Evidence beside this file: probe-rerun.log, selftest-rerun.log,
consumer-rerun.log, plants.py/log.

Critical list covered:
- Derived re-runs under cpulock from PROJ identical to builder: probe 17/17
  (diff vs proof-rerun.log = cpulock wait line only), selftest_sparse_keys
  PASS 58 checks incl. enumeration 2866 key sets / 19674 keys, consumer
  Unit 2 2748 + Unit 3 4084 frames 0 non-finite (diff clean).
- Threshold research (own): web search corroborates insert threshold
  BEZT_BINARYSEARCH_THRESH 0.01f as separate and the T39207 evaluation
  history; 4.3 fcurve.cc text itself not retrievable here either — builder's
  named limit stands (archived fcurve.c same function: exact 0.0001,
  0.001 too coarse T40332 / 0.00001 too fine T39207, eps 1e-8, cvalue 0.0f).
  Empirical Blender check not run: boundary forbids Blender beside the
  chunk 6 bead fix. Consequence bound: any window in that family fixes the
  NaN known-bad; snap scale 1e-4 frame is not viewer-visible.
- Own plants 24/24 PASS: window boundary exact at +f32(0.0001) (<=),
  interpolated at ±0.00011 (slope keys; flat handles round to key y in
  float32 — first plant draft error, corrected), CONSTANT exact/outside,
  LINEAR exact/mid, two keys in window (binary-search first mid wins,
  idx1 — Blender order), duplicate x finite, bool/string/np.bool_ f and
  coords NaN, np.float32/np.int64 accepted, missing ipo NaN, f32-overflow
  coord NaN, empty/single key.
- Composition bound 2e-6 -> 2e-4 judged right: dense scan around every
  remap key reproduced worst 1.658e-04 at d=1e-4 (builder 1.66e-04), under
  the new bound and over the old, basis written in the check. Consumer
  domain alignment owned by KIT-REMAP-EVAL-DOMAIN (scheduled, depends
  LOCK-U3, between units); aim-factor diff 1.66e-04 is not viewer-visible
  and Unit 1/2 rig landing/identity checks still pass in the selftest.
- Freeze/boundary: report-tier only; pins/manifests/delivery untouched;
  heavy steps under cpulock; no Blender.

Archive (rows appended, archive_report --check rc 0):
- Unsorted-keys wording overstates: some unsorted shapes evaluate a segment
  instead of NaN (plant INFO f=15 -> 1.524). No live consumer feeds
  unsorted keys (validate_keys/write_fcurve refuse them); Blender is
  undefined there too. Dropped.
- Unknown ipo spelling falls into the bezier path: validate_keys owns the
  interpolation vocabulary; pre-existing, outside boundary. Dropped.
- f32-overflow coord prints a RuntimeWarning before returning NaN:
  fail-closed, no live coord near float32 max. Dropped.
- 4.3 fcurve.cc text unretrieved (named limit above). Dropped: archived
  same-function source plus register statement; empirical confirmation
  would spend the Blender slot mid-unit for an invisible scale.
