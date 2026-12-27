# U4-C1-ROWS-B: C1 decision rows (fill for U4-SPEC-MERGE)

Fill: `unit4-build/spec-rows-B-fill.json` (spec/ never written). Built by
`python3 work/u4-c1-rows-b/build_rows_b.py` (log build.log), proved by
`python3 work/u4-c1-rows-b/check_rows_b.py` (log check.log), hostile probes by
`python3 work/u4-c1-rows-b/probe_rows_b.py` (log probes.log). All from PROJ under cpulock.

Entry shape: `{row, target, op, select, value, reason}`; op `replace_channel` replaces the anim.json channel
with the same owner/path/index (appends if absent); op `requires_kit` is a value the merge must hold until the
named kit change lands (field `kit_change`).

Evaluation route: the spec route (kit/spec_eval) agrees with the v3 Blender dump on the judged objects,
model_agreement 1.68e-07 (check.log), before it judges the fill.

## Done as spec keys (v3 FAIL, fill PASS, check.log)
- MG-3: root Z squash removed; Spindle | inlay scale/location Z keyed 58->87 from the hub, Arrowhead rides the
  tip and grows from the dot (kit arrows.draw_on grammar). v3 FAIL (head squashed), fill PASS.
- AR-4: head uniform scale 0.708333 to kit head_dims (0.153, 0.1224); head/shaft 12.000 -> 8.500; tip fixed
  (|d| 8.0e-08). v3 exit 501-515 kept.
- CC-1 route easing (REFV5-2): Word | speedboat interior keys removed, AUTO_CLAMPED at f13 and f25; second
  difference 0.0631 @f17 (v3, also refv5_2_v3.log) -> 0.0076 @f24 (limit 0.02).
- RD-J28: delta_location 216 per-frame keys per channel -> sparse zero/extremum/zero per bump.
- SO-5 (spec level only): exit {frame 3, frames 14, mode fade} per leaders.json item (with the tray labels'
  f3-17 shrink). Needs kit change before merge: LEADER_ITEM_KEYS += exit; leader_rig validate/build key
  fades.key_fade exit on sz_fade (leader scale keys are refused P3).

Probes (probes.log): missing file, empty file, empty entries, bad op, identity mismatch all rc 2; dropping each
row's entries (or restoring the 1.0 head) gives rc 1. PROBES ALL OK.

## Not done (named limits)
- NE-1: axes are children of the kit grid instance (leave 94) and the principal axis lines are part of the
  kit grid mesh (Major axis not in layout); SIZE/EARLIER/RECENT tags exit f23-37. Keeping axes to ~f1300 needs a
  kit grid route (principal lines leave separately from the lines) or a re-parent of the axis arrows; pulse
  word frames not located in this job.
- CC-1 landing clearance search, CC-2 offsets, CO-6 pin parenting: depend on the merged Unit 3 boats_map
  re-placement (U4-SPEC-MERGE) and the kit arrow rig names (pins would parent to arrow rig objects that are not
  layout objects); not computed here.
- No builder dry run (kit/dryrun_build) on an overlaid copy was run.
