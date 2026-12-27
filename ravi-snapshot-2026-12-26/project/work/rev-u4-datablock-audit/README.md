# REV-U4-DATABLOCK-AUDIT — verdict: right way (Dec 26, 2026)

No must-fix. Evidence beside this file: census.log (re-derived census +
reviewer plants), known-bad-rerun.log, run-rerun.log.

Critical list covered:
- Known-bad and live re-runs from a scratch copy diff-empty, datablocks.csv
  byte-identical: zero-user drawn/still ZERO-USER, NaN/inf/bool/string/
  fractional/negative users NONFINITE, unknown/lowercase/plural family
  UNKNOWN-FAMILY, duplicate DUPLICATE-NAME, linked LINKED, packed-string
  and NaN-drawn NONFINITE, packed image and no-users text PASS — all
  through classify()+judge(). Reference Unit 3 source 2090 judged 2090
  PASS 2090 zero_user 0 linked 0 packed 5 shared_names 6.
- Census re-derived from datablocks.csv: rows 1811, families ACTION 427
  CAMERA 1 COLLECTION 18 CURVE 49 FONT 91 IMAGE 1 LIGHT 1 MATERIAL 224
  MESH 988 TEXT 5 VECTORFONT 5 WORLD 1, verdicts PASS 1811, users0 0,
  lib_nonlocal 0, packed 5, users_none 24 (TEXT 5 COLLECTION 18 WORLD 1),
  users_one 1604, users_max 311, users_ne_refs 44 all MATERIAL,
  shared_names 6 (12 rows), duplicate family+name 0. Every family
  reconciles with dump counts (curves 140 = CURVE 49 + FONT 91).
- Decisions (1)-(5) verified in U4-GEN-INPUTS task text; depends_on
  includes U4-DATABLOCK-AUDIT.
- Unseen-spelling census: dump data kinds MESH 1022 FONT 102 CURVE 49
  CAMERA 1 LIGHT 1 outside claimed FAMILIES count_outside 0; CSV families
  outside claimed 0. Reviewer plants the builder did not contain: Mesh /
  trailing-space MESH / NODEGROUP / ARMATURE UNKNOWN-FAMILY, users 0.0
  and -0.0 ZERO-USER, lib LOCAL/empty LINKED, packed int NONFINITE,
  family list UNKNOWN-FAMILY, lib list NONFINITE.

Archive (3 rows, archive_report.py --check rc 0, lesson folded into
worker_research same hour): (1) users=None/lib=None PASS for any family,
live users_none exactly TEXT/COLLECTION/WORLD; (2) fractional refs,
drawn>refs, whitespace name PASS, live integral/duplicate 0;
(3) loader hardcodes lib=local for VECTORFONT/TEXT, dropped because
libraries 0 live. Named limits accepted on builder evidence (fake-user
flag not in dump, zero_user 0; drawn basis from reviewed inventory CSV;
library records by name only, libraries 0). SKILL GAP line
"audit judge: printed dimension never judged" now x4, owned elsewhere.
