# REV-U4-DRIVER-AUDIT verdict: right way (Dec 26, 2026)

No must-fix. Critical list covered:
- Known-bad and live re-runs from a scratch copy diff-empty
  (logs identical, slots.csv/actions.csv byte-identical):
  muted/NaN/bool/missing-target/unknown+lowercase type/NLA
  missing+unlisted/reversed span/NaN influence/muted strip/
  extra-key/empty-anim plants by name through judge() (which
  calls classify()); action orphan/duplicate/users plants.
  Reference Unit 3 source slots 4026 judged 4026 drivers 0
  nla_tracks 0 actions 325 orphan 0.
- Extractor verified in source: dump_build.py anim() writes
  drivers/nla keys only when non-empty; anim() call sites are
  scene, compositor/world/material node trees, world, material,
  object, object data, shape keys -- exactly the audit's slot
  universe (world-nodes absent live, node_groups empty).
- Census re-derived independently (census.py/log): every anim
  dict anywhere in the Unit 4 dump is 427, all keyset
  action/action_lib/fcurves, drivers-or-nla keys anywhere 0;
  actions 427, duplicate names 0, users set {1}, action_lib
  local 427. CSVs: slots 3210 PASS-NONE 2783 PASS-ACTION 426
  EMPTY-ACTION 1, drivers/nla sums 0; actions 427
  PASS-ASSIGNED 427.
- Decisions (1)-(5) verified in U4-GEN-INPUTS task text; its
  depends_on includes U4-DRIVER-AUDIT.
- Unseen-spelling census: synonym names (driven/fcurve/
  keyframe/animat) outside builder SYN count_outside 0.
  Reviewer plants builder did not contain: titlecase driver
  type and hyphen var type FAIL-UNKNOWN-TYPE, singular driver
  anim key NONFINITE, NLA dict track NONFINITE, action users
  float NONFINITE, negative users FAIL-USERS.

Archive: 2 rows, lesson folded into worker_research same hour
-- (1) present-flag verdicts do not judge declared-driver
fields (empty expr/no vars/influence 2/negative idx
DRIVER-PRESENT; action_lib int and string fcurves
PASS-ACTION; live drivers/NLA 0, action_lib local 427,
fcurve content named as channel audit's read); (2) assignment
counts slot actions only (NLA-strip-only action ORPHAN,
duplicate listed names collapse; live nla 0, dup names 0).
Named limits accepted on builder evidence (mute/blend/
influence not dumped, live 0, GEN decision 5 reads built
scene; node groups/texts/images/fonts outside slot census,
node_groups empty).
