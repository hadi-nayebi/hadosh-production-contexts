# U4-C1-G11-FIX-REDO2 — rig definition unique, proof re-runnable

Redo of U4-C1-G11-FIX-REDO for REV-U4-C1-G11-FIX-REDO must-fixes one and two only.
Fill: `unit4-build/spec-g11-fill.json` (entries 18). Live spec untouched:
make_fill prints live spec drift vs basis as an empty list. H(t), offsets,
head_z key values and census are unchanged from the redo; the only fill
changes are the definition text, the head_z schema (below) and source/fix
strings naming this job. No Blender session.

## Must-fix 1: rig definition buildable uniquely

Single source: `geometry.DEFINITION`, embedded verbatim in the fill
`geometry` field by make_fill (check_rig asserts equality), with executable
form `geometry.validate_head_z` / `rig_channel_disposition` / `builder_keys`.
Summary (the DEFINITION text itself is the contract):

- q source vs double-keying, resolved read-not-keyed: Head location[0] is
  required exactly once, keyed, and is the q source; Length scale[0] is
  required exactly once, keyed, cross-checked evaluated-equal within
  1e-6 u at every integer frame in the span. Both stay in anim.json
  (never deleted), anim_problems exempts exactly them from double-keying
  and applies the q rules, the plan exposes them as input_only_anim, and
  build_unit L4_anim skips exactly them because the builder writes the
  replacement Length/Head x keys. A chunk scope dropping either refuses
  by name as missing q source. q evaluation: F-curve at integer frames,
  co/hl/hr/ipo, CONSTANT extrapolation outside the key range.
- Channel census per boat (channels+static, check-rig.log): rig_channels 5,
  input_only 2, scale_sources 1, static_rest 2 — Head location[0] and
  Length scale[0] keyed, Head location y/z static 0, Head scale[0]
  static 1, nothing else on the five rig objects.
- s_root / head_scale sources: Vector scale / Head scale, optional per
  index, keyed as-is by L4_anim, absent index = 1, static = its value;
  each must be uniform, finite and > 0 at every integer frame in the
  span, else refused by name. Here s_root absent = 1 and head_scale
  static x = 1, so both are 1 on every frame.
- Static-rest allowance is exact: Head location y/z = 0 and Length
  scale y/z = 1 static only; keyed/non-rest versions and every other
  rig anim channel (Vector location/rotation_euler/rotation_quaternion,
  Shaft/Arrowhead anything) refuse by name.
- Quaternion roll/up: root rotation_mode QUATERNION, quaternion =
  arrow_layer._aim_quat(u): local +X to u, up reference world +Z when
  |u.z| < 0.9 else world +Y, local Y = normalize(up x u), local Z = u x Y.
  Leader Head-local offsets rotate with exactly this roll; check-rig.log
  pins the three leader starts at f613 and shows a ninety-degree roll would
  move them 0.0184 u to 0.0198 u. Sign continuity in frame order (flip if dot
  with previous key < 0), LINEAR component interpolation normalised,
  handles at co, CONSTANT extrapolation.
- Builder key span: render.frame_start..frame_end (f1-1962), always the
  full unit span regardless of chunk scope. Seed frames (span ends,
  head_z keys, q-source keys, scale keys) plus midpoint subdivision
  until built Head origin is within 5e-5 u of H(t) at every integer
  frame. Rest pose is the span-end state; tray-seat gate does not apply
  to a head_z arrow.
- head_z schema exact: {interpolation, keys} and no other subkey
  (settled/fit/source provenance moved to the fill derived table);
  interpolation exactly 'linear'; keys [frame, z] with frame a JSON
  integer (float/bool refused), z finite, frames strictly increasing,
  covering the builder span or refused by name. Key values are identical
  to the redo fill; only frame type changed float to int.

Rig proof from PROJ `python3 work/u4-c1-g11-fix-redo/check_rig.py`
(`check-rig.log`): q from the Head location[0] channel vs GEN radial q
max diff 1.79e-07 (houseboat, worst boat), Length/Head pair max err
2.22e-16, builder keys from 126 to 166 per boat, built Head max err overall
4.18e-05 u (speedboat) against tol 5e-05, RIG OK. Hostile shapes refused
by name in the same log: extra subkey, float frame, non-linear,
uncovered span, duplicate frame, missing q source, Length != Head,
root rotation_euler anim, non-uniform root scale, zero head_scale,
duplicate/keyed Head location[1].

## Must-fix 2: proof re-runnable after make_fill

geometry.plan()/load() and check_c2c3 now read spec-basis (unfilled), so
the proof reproduces at the code-done state with spec-copy filled.
Rerun order, executed in that order for the stored logs: refresh
spec-copy arrows/anim/layout from spec-basis, then from PROJ
`python3 work/u4-c1-g11-fix-redo/make_fill.py` (`make-fill.log`), then
`python3 work/u4-c1-g11-fix-redo/prove_g11.py` (`prove.log`), then
`python3 work/u4-c1-g11-fix-redo/check_c2c3.py` (`check-c2c3.log`), then
`python3 work/u4-c1-g11-fix-redo/check_rig.py` (`check-rig.log`).
prove_g11 also asserts its searched offsets equal stored offsets.json,
the offsets the fill was built from.

## The one geometry (unchanged)

Head-origin datum: hub is the plan tail; dir is the boats_map story
angle; head_len is plan_arrows head_len (houseboat, speedboat and cutter
head_len 0.0959; canoe and kayak 0.1264; the rest 0.1530); q(t) as
above; head_z(t) linear keys fitted to v3 evaluated Head z, fit max err
overall 0.009828 u; H(t) = hub XY + dir*q(t)*(length-head_len), z =
head_z(t); tip = H + s_root*head_scale*head_len*u, settled f613
houseboat tip_z 0.893, speedboat 2.424, longship 2.532 in prove.log.

## Proof numbers (rerun after make_fill)

- prove.log: BASELINE G11 FAIL, failing 12, flagged 1, 325 pairs judged.
  DESIGN G11 PASS, 325 pairs judged, clear, failing 0, flagged 0.
  DESIGN worst settled 10.0, worst moving 8.9. Offsets houseboat
  (0.0, -0.011) and speedboat (0.211, -0.093). Census changed count 19
  objects. Known-bads FAIL by name: rise-only failing 5, offset-only-tray
  failing 8, half-offset failing 2, old-declared-tilt failing 5.
- check-c2c3.log: houseboat worst C2C3 pair 28.4, speedboat worst 35.0,
  C2C3 OK.
- make-fill.log: FILL OK entries 18, spec census changed paths 1255
  (arrows head_z 13, anim fix/source 6, anim key value 1233, layout loc
  3), undeclared changed paths empty, live spec drift vs basis empty.
- Dry run on spec-copy still refuses before judging (`dryrun.log`, from
  the redo: no depsgraph reference dump beside the copy) and the kit does
  not read head_z yet; dry-run PASS is an application criterion after
  the kit change, not claimed here.

## Downstream

U4-KIT-TIPZ and U4-G11-APPLY are repointed in the register to this
head_z geometry and the redo sha basis
(`live-spec-sha-before.txt`), gated on REV-U4-C1-G11-FIX-REDO2 passing
(register edit only, this job). Promote rule in the fill unchanged:
back up live spec first, hash-compare against the sha basis and refuse
on drift, verify after apply by identity against spec-copy at zero
differing paths plus the chunk dry run.

## Named limits

- No Blender-evaluated risen scene: Head origins are the declared
  formula on evaluated dump positions, rig keying simulated exactly as
  declared; cone silhouette, leader ends and shadows are judged at
  application build, gate and stills. Owner: U4-G11-APPLY.
- C2/C3 extrapolation uses v3 camera and drawn patterns and static XY;
  GEN C2/C3 presence is not built yet. Owner: U4-G11-APPLY gates all
  cards on the built C2/C3 dump.
- geometry.py validators are the definition's executable form, not kit
  code; U4-KIT-TIPZ implements the same rules in arrow_layer/build_unit
  and lands the hostile shapes in kit/test_arrow_layer.py.
