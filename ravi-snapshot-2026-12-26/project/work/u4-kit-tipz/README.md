# U4-KIT-TIPZ — kit head_z head-origin datum rig

Implements `geometry.DEFINITION` from the G11 fill work
(`work/u4-c1-g11-fix-redo/geometry.py`, verbatim in `unit4-build/spec-g11-fill.json`,
gated by REV-U4-C1-G11-FIX-REDO2 right way) in the shared kit. No live spec edit:
the fill was applied only on `work/u4-kit-tipz/spec-copy` (copy of the reviewed
filled spec-copy). Live `unit4-build/spec/arrows.json` still carries no `head_z`.

## What landed

- `kit/arrow_layer.py`
  - `validate_head_z`: exact schema `{interpolation: 'linear', keys: [[int frame, z]]}`,
    no other subkey, frames strictly increasing and covering the builder span
    `[render.frame_start, render.frame_end]` (Unit 4 f1–1962, full span regardless
    of chunk scope); every other shape refused by name.
  - `_head_z_disposition`: Head `location[0]` q source + Length `scale[0]`
    cross-check required exactly once, keyed, evaluated-equal ≤1e-6 u every integer
    frame in span, both INPUT-ONLY; Vector scale = `s_root`, Head scale =
    `head_scale` (optional, at most once each, keyed as-is, absent index = 1,
    uniform finite >0 every frame); static-rest Head `location[1,2]=0` /
    Length `scale[1,2]=1` as-is; every other rig channel (root location/rotation,
    any Shaft/Arrowhead channel incl. `color`/`hide_render`) and near-miss rig
    owner spellings refused by name. Archive spellings owner `Head|houseboat`,
    index bool `True`, `keys=[]+value` all refuse by name (tests).
  - `plan_arrows(..., anim=None, span=None)`: `head_z` stripped before
    `arrow_seat.plan_arrow`/`arrow_pair.spec_problems` (`plan['spec']` without it,
    `plan['head_z']` validated keys, `plan['input_only_anim']` the q pair);
    `head_z` without anim+span refuses by name; history/tip `head_z` refuses by
    name; tray-seat axis refusal skipped for `head_z` (axis_z = H(span end).z).
    `plan_layer`/`_plan_multi` pass anim.json channels+static + render span and
    expose layer `input_only_anim`.
  - Builder keys: root at hub unkeyed, `rotation_mode='QUATERNION'`,
    `_aim_quat(u(t))` roll, sign continuity, LINEAR normalised quat + identical
    Length `scale[0]`/Head `location[0]` x keys, seed+midpoint subdivision to
    built Head ≤5e-5 u of H(t) every integer frame; rest pose = span-end state
    (`shaft_len`/`rest_pose`/`root_matrix`/`world_points` follow it; cone base
    at H, tip = H + s_root·head_scale·head_len·u). `geometry_problems` skips the
    tray-seat gate for `head_z`, built-vs-plan still judged. `ANIM_ALLOWED_HEAD_Z`
    has no root rotation; `anim_problems` judges `head_z` arrows by disposition
    only (q pair exempt from double-keying/rest exactly).
  - `head_len` is the existing plan head length, i.e. standard head × static
    overlap shrink (houseboat/speedboat/cutter 0.095931, canoe/kayak 0.126378,
    rest 0.153000 — printed in compare log).
- `kit/build_unit.py`: `L4_anim(sc, d, sets_out, ap=None)` skips exactly
  `input_only_anim` (replaced_by precedent; derives from the arrows plan when
  `ap` not passed, asserts every input-only channel was present); `main` passes
  `ap`. `kit/dryrun_build.py` passes its L2c state.
- `kit/test_arrow_layer.py`: head_z good-plan, independent built-Head model,
  fake build (QUATERNION root, builder keys exactly quat+Length x+Head x,
  identical LINEAR Length/Head keys), keyed uniform scale sources, and every
  review hostile plant + archive spelling refused by name.

Items without `head_z` take the unchanged code paths (plan keys, rest pose,
anim judge, build); frozen regression below.

## Proof (cwd ~/workspace/projects/section-zero-blender for every command)

1. Unit/hostile tests, plain Python first:
   `render-slot/cpulock --job U4-KIT-TIPZ -- nice -n 15 python3 kit/test_arrow_layer.py`
   → `ARROW LAYER TESTS PASS 276/276` (`test-arrow-layer.log`).
2. Dry-run builder on scoped spec copy with fill applied on the copy:
   `render-slot/cpulock --job U4-KIT-TIPZ -- nice -n 15 python3 kit/dryrun_build.py work/u4-kit-tipz/spec-copy --range 1-680`
   → `DRYRUN .../spec-chunk-0001-0680: PASS`, L2c_arrows ok, L4_anim ok
   (`dryrun-c1.log`). Scoped spec keeps render span f1–1962, 13 head_z items,
   65 Head/Length channels.
3. Frozen regression (no head_z): `render-slot/cpulock --job U4-KIT-TIPZ -- nice -n 15 python3 kit/dryrun_build.py --ci`
   → `DRYRUN SELFTEST PASS (0 failures)`, Unit 2 spec PASS, `DRYRUN CI PASS`
   (`dryrun-ci.log`), plus the pre-existing arrow-layer tests inside 276/276.
4. One Blender pass under the lock, scoped spec copy, Head dump every frame:
   `flock -w 21600 render-slot/blender.lock ~/workspace/tools/blender-4.3.2/blender -b --factory-startup --python work/u4-kit-tipz/blender_proof.py -- work/u4-kit-tipz/spec-copy work/u4-kit-tipz/u4-headz-proof.blend --range 1-680`
   (`blender-proof.log`), then
   `render-slot/cpulock --job U4-KIT-TIPZ -- nice -n 15 python3 work/u4-kit-tipz/compare_head.py`
   (`compare-head.log`): `BUILD OK`, arrows layer problems 0 at f1962, L4 skipped
   26 input-only channels, Head dump 1962 frames, Blender max err 4.178e-05 u
   (worst speedboat f216) ≤ 5e-5 PASS, matching the review rig check 4.18e-05.
   Composition verify rows in the build log are information-only pre-existing
   spec-copy vs v3 differences (570 bad, 0 missing), not arrows-layer problems.

## Census

13 head_z map arrows; per boat 5 rig channels (65 total): input-only q pair,
static Head location[1,2]=0, static Head scale[0]=1, so s_root = head_scale = 1
on every frame in Unit 4. Builder key counts and plan/Blender max errors per
boat are printed in `compare-head.log`.
