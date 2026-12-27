# REV-U4-CONSTRAINT-AUDIT — verdict: right way (Dec 26, 2026)

No must-fix. Critical list covered:
- Known-bad + live re-runs from a scratch copy diff-empty
  (known-bad-rerun.log, run-rerun.log), constraints.csv
  byte-identical: missing/named-absent target FAIL-MISSING-TARGET,
  NaN/bool influence, string mute, short record, not-list NONFINITE,
  MUTED-DRAWN/MUTED, CAMERA-CONSTRAINT, unknown/lowercase type
  FAIL-UNKNOWN-TYPE, FAIL-INFLUENCE-RANGE, ZERO-INFLUENCE, clean
  and targetless PRESENT, PASS-NONE, synonym near-miss named — all
  through classify()+judge().
- Census re-derived (census.py/census.log): objects 1376 distinct
  1376, constraints key present 1376 all lists, nonempty 0; CSV
  rows 1376 PASS-NONE 1376, classes drawn 1250 never-drawn 125
  camera 1, names in dump order; types match README. Extractor is
  real: unit1-inventory/inv_method/dump_build.py line 180 writes
  [type,name,target,influence,mute] from o.constraints, and the
  same field on Unit 3 dump-v9 holds 7 constraints on 4 EMPTY
  leader/tether rigs (re-derived row by row), so U4 empty lists
  are measured, not stubbed. GEN layout nonempty_constraints 0
  re-run in known-bad.
- Fcurve census: object 1120 + data 2 = 1122 paths, constraint
  paths 0, path heads enumerated; no drivers/nla keys in dump.
- Decisions (1)-(5) verified in U4-GEN-INPUTS task text; its
  depends_on includes U4-CONSTRAINT-AUDIT.
- Unseen-spelling census: synonym names outside SYN
  (track|follow|stretch|constraint) count_outside 21
  (B037 | Pivot + 20 Oiled floorboard), every one constraints []
  by the census, so no constraint hides behind the name pattern.
  Reviewer plants the builder did not contain (plants.py/log):
  muted-zero MUTED-DRAWN, camera-muted CAMERA-CONSTRAINT,
  negative-tiny influence FAIL-INFLUENCE-RANGE, empty-string
  target FAIL-MISSING-TARGET, extra-field/tuple NONFINITE,
  trailing-space type FAIL-UNKNOWN-TYPE, mute int NONFINITE,
  worst-of-two FAIL-MISSING-TARGET.

Archive (3 rows, lesson folded into worker_research):
(1) SYN regex misses pivot/floor/clamp/damped/locked/solver
names (live count_outside 21, all constraint-free; census of the
constraints field is authoritative, name pattern only names
near-misses). (2) TARGETLESS set omits ARMATURE/CAMERA_SOLVER/
FOLLOW_TRACK, whose extractor target is None, so they read
FAIL-MISSING-TARGET — fail closed by name, live constraints 0;
lowercase camera type reads PRESENT (dump types are exact
uppercase, census count_outside 0). (3) drawn=-1 (missing drawn
basis) classifies drawn and muted reads MUTED not MUTED-DRAWN;
live owners_missing_drawn 0.
Named limits accepted on builder evidence (bone/pose constraints
not dumped, armature_objects 0; settings beyond the five fields
not dumped, GEN declaration names them; drawn basis from reviewed
inventory CSV; reference drawn preset, no muted reference
constraint).
