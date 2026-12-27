# U6-SPEC-MERGE — staged full spec into live Unit 6 spec

Merged `unit6-build/spec-pending/spec-full-2323/` (GEN 1-2323) into live
`unit6-build/spec/` per `work/u6-spec-fill-c2/README.md` merge step and the
`work/rev-u6-spec-fill-c2/README.md` corrections. Pre-merge live spec is
backed up in `live-spec-before/` beside this file. No Blender.

Ownership split with U6-ARROWS (running in parallel): this merge owns
`spec/*` except `arrows.json`, the `spec-pending/` pending copies and
`intended-differences.json`; U6-ARROWS owns `spec/arrows.json` and appends
arrow colour channels to `spec/anim.json`. Its arrow channels had already
landed in live anim before the copy and were preserved across it
(arrow_channels=137, arrow_static=87 in check.log; anim_channels=1543,
anim_scope=[1, 2323] after its rerun, so no clobber either way).

## What landed

- Staged spec jsons copied byte-equal (INDEX, assets, camera, layout, look,
  photo, render, sets, sound, u6-hide-render), excluding proof.json and
  spec-hub-fill.json; hub fill at `unit6-build/spec-hub-fill.json`
  (content unchanged). layout_objects=243.
- TODO-FILL.tsv from staged with the kit_route row dropped (merge.log
  rows 35 -> 34, owners all live; U6-ARROWS then rewrote TODO to its
  remaining rows, todo_rows=5 in check.log, owners U6-ARCS and
  U6-ARROW-EXTRAS registered scheduled).
- Facing declaration copied to `spec/u6-facing.json` where L6e reads
  `spec/*-facing.json`, and to `spec-pending/u6-facing.json`, with the
  pending status/owner text cleaned. facing_labels=9; the kit
  `asset_place.facing_plan` accepts it (check.log). Pending arrows copied
  byte-equal to `spec-pending/u6-arrows-pending.json`.
- Camera rig preserved verbatim (asserted against pre-merge live; rig
  covers GEN 1-1319, C3/C4 extension owner U6-CAM-RIG-C34).
- FONT-ROT channels preserved: font_rot_live_channels=156,
  keys_lt_1319_preserved=156 (only the last pre-1319 key's right handle
  re-aims at the full-scope next key; co/ipo unchanged), differing=0.
- intended-differences unioned, never replaced: live_before=82 preserved,
  staged-only entries added (Boatness, Destination, house fan/pins/mean),
  axis_entries=63 from the axis-dash fill already present, rotation
  entries declared for the merged facing list. intended_entries=94,
  rotation_entries=9.

Rotation entries are the 9 facing labels, not the old overlay's
old_overlay_rotation=11: engraved_old=7 of those (Follow, Use, Voyage
labels) are classified engraved at full scope with rotation keyed in anim,
so a rotation-intended declaration would make compare judge their keyed
screen-parallel rotation against the camera and fail
rotation-not-facing-camera, while Common origin, Destination, House and
the Drum engraved pair would stay undeclared. Consumer set is the facing
list actually merged; spans run first-drawn to GEN 2323.

## Dryruns (all four chunk ranges, live spec)

Every layer ok except L4_anim, L4b_hide and L6e_facing, in every range
(1-702, 703-1319, 1320-1835, 1836-2323): `Average glint` and
`Common origin` have no editable object because the props blend still
holds objects=136 against the layout_objects=243 declaration. Single
root cause, owner U6-PROPS-LIB-2. L2c_arrows ok and L6e_facing now
actually runs (not vacuous) — it fails only on the missing props object.
Note the full-scope declarations make even the C1/C2 ranges fail this
way until the props re-extract lands; the as-is build will skip those
layers and list them.

## Remaining gaps for the as-is build

- Props library objects=136 vs layout_objects=243: L4_anim, L4b_hide and
  L6e_facing cannot build; owner U6-PROPS-LIB-2.
- Camera rig ends GEN 1319; C3/C4 camera is the held dolly until
  U6-CAM-RIG-C34 extends the fit.
- pending_arcs=48 not built (no kit curve layer), owner U6-ARCS.
- pending_light_sweep=28 declared pending only, owner U6-LIGHT-SWEEP;
  mean edge fade and arrow extras owner U6-ARROW-EXTRAS.
- Axis-dash GN and facing constraint Blender proofs owed at the GEN
  build (verify_facing in session); no Blender in this job.

## Evidence (cwd PROJ = ~/workspace/projects/section-zero-blender)

- `python3 work/u6-spec-merge/merge_spec.py` -> merge.log, MERGE OK
- `python3 work/u6-spec-merge/check_merge.py` -> check.log
- `render-slot/cpulock --job U6-SPEC-MERGE -- nice -n 15 python3 kit/dryrun_build.py unit6-build/spec --range 1-702` -> dryrun-1-702.log
- same with `--range 703-1319` -> dryrun-703-1319.log
- same with `--range 1320-1835` -> dryrun-1320-1835.log
- same with `--range 1836-2323` -> dryrun-1836-2323.log
