# REV-U4-C1-G11-FIX-REDO2 — verdict: right way

Reviews U4-C1-G11-FIX-REDO2 (code-done 20:06 EST) against
REV-U4-C1-G11-FIX-REDO must-fixes 1–2 only. Evidence here: rerun logs,
probe.py/probe.log, sha-before/after. Heavy steps under cpulock
--job REV-U4-C1-G11-FIX-REDO2 -- nice -n 15. No Blender, no live edits
(fill/spec-copy restored byte-identical after the documented rerun order).

## Must-fix 1: rig definition buildable uniquely — covered

- Single source geometry.DEFINITION embedded verbatim in fill geometry
  (check_rig asserts; rerun identical). Executable form
  validate_head_z / rig_channel_disposition / builder_keys.
- q read-not-keyed: Head location[0] required exactly once keyed, Length
  scale[0] required exactly once keyed, evaluated-equal ≤1e-6 u every
  integer frame f1-1962; both input-only (stay in anim.json,
  anim_problems exempts exactly them, plan input_only_anim, L4_anim skips
  exactly them, builder writes replacements); scope dropping either
  refused by name. q evaluation pinned (_eval_tip_curve semantics,
  CONSTANT extrapolation). Census per boat 5 rig channels = 2 input-only
  + 1 scale source + 2 static-rest; my census: 65 rig channels over
  13 boats, count_outside 0 (probe.log; 5 bare-"Arrowhead" channels are
  the history-axis object, not a boat rig).
- Roll/up pinned to arrow_layer._aim_quat (+Z ref |u.z|<0.9 else +Y,
  Y=normalize(up×u), Z=u×Y — matches kit code read directly), sign
  continuity, LINEAR normalised quat, rotation_mode QUATERNION, root
  rotation_euler/quaternion anim refused. Leader starts f613 pinned,
  90° roll would move 0.0184–0.0198 u.
- s_root/head_scale sources (Vector/Head scale, absent=1, static=value,
  keyed evaluated like q), uniform finite >0 every frame else refused;
  live census s_root absent, head_scale static x=1.
- Builder span render f1-1962 regardless of chunk scope, seed+midpoint
  subdivision to built Head ≤5e-5 u every integer frame (rerun max
  4.18e-05 speedboat), rest pose span-end, tray-seat N/A stated.
- head_z schema exact {interpolation:'linear', keys [[int frame, z]]},
  bool/float frames refused, strictly increasing, covering span;
  provenance moved to fill derived. Census: 13 items, schema_outside 0.
- Kit-consumer completeness: ANIM_ALLOWED/rest_pose/anim_problems,
  plan_arrows strip + plan_layer anim/span passing, L4_anim skip,
  leaders/hide/look disposition all named in DEFINITION +
  kit_changes_needed; U4-KIT-TIPZ task carries ANIM_ALLOWED/rest_pose.
  Units/items without head_z byte-identical stated.

## Must-fix 2: proof re-runnable after make_fill — covered

- At code-done state prove_g11 / check_c2c3 / check_rig rerun rc0, logs
  byte-identical to builder logs. DESIGN PASS 325 pairs, worst settled
  10.0 / moving 8.9; BASELINE failing 12 flagged 1; C2C3 OK 28.4/35.0;
  RIG OK built Head max err 4.18e-05.
- Full documented order (refresh spec-copy arrows/anim/layout from
  spec-basis, then make_fill, prove, check_c2c3, check_rig) rerun rc0,
  every log byte-identical, fill + spec-copy + offsets sha256 identical
  before/after. FILL OK entries 18, census 1255 changed paths,
  undeclared [], live spec drift [] (live untouched).
- H(t)/offsets/head_z key values/census unchanged from redo numbers;
  only definition text, head_z schema (int frames), source strings.
- U4-KIT-TIPZ and U4-G11-APPLY repointed to head_z geometry + sha basis,
  both gated on REV-U4-C1-G11-FIX-REDO2 (register read directly).

## Own hostile plants (probe.log)

Refused by name: interpolation 'Linear', z string, frame bool, keys dict,
z NaN, last key 1961, path 'Location', Shaft color[3], root
rotation_quaternion, q source static, duplicate q index 0.0, s_root -1.
Accepted, archive (no live shape, census 0; downstream refuses by name or
identical effect): extra owner 'Head|houseboat' (not a rig owner;
L4_anim local_obj fails by name), static-rest index bool True (=1
everywhere downstream), static-rest keys=[]+value (definition says
no-keys static; L4 write_keys refuses [] by name — kit job treats []
as static or refuses). q keys h1/h2 AUTO accepted by design: definition
pins _eval_tip_curve semantics and q channels are never keyed.

## Archive

- code_done make_fill derived command alone refuses by name at code-done
  state ("spec-copy already filled; refresh first"); README rerun order
  states the refresh and the full order reproduces byte-identical.
  Dropped: refuses by name, no wrong data, documented precondition.
- Accepted unseen spellings above. Dropped: census 0 live shapes,
  downstream named refusal / identical effect; kit hostile tests land
  in U4-KIT-TIPZ.
