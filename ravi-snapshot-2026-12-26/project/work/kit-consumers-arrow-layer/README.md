# KIT-CONSUMERS-ARROW-LAYER

Report-tier only (pipeline freeze inside Unit 3): nothing new in front of Blender,
drafts or delivery. Chunk pins/manifests/delivery files untouched. selftest_checks
stays information-only in builds (KIT-SELFTEST-CHECKS-OFF-BLENDER).

## Cause
Two blindnesses, one shape: a consumer the scan/selftest did not know about.
1. `unit3-build/spec/consumers.py` (the task's "kit/consumers.py"; no such kit file
   exists — the live skeleton consumer scan is the spec copy) had no `AL`
   (arrow_layer) alias and no staged roots for the whole layers `plan_layer`
   loads by name, so boats_map, sets.grid, arrows defaults/placement/episodes,
   leaders more_items/defaults and the hide layer were invisible to skeleton pins.
   Scanner gaps under it: `x or {}` chains dropped, `for i, e in enumerate(items)`
   unbound, module string-tuples (`LEADER_LISTS`) not loop constants.
2. `kit/selftest_checks.py` owner resolution / hide listing did not know the
   objects the arrow layer builds, so on the merged Unit 3 spec 63 anim-owner
   rows + 67 hide rows naming arrow/leader rig objects read unknown
   (builder_resolution problems; hide partition extra 67).

## Change
- `unit3-build/spec/consumers.py`: AL alias; STAGED generalised to
  {param: (layer, path, optional-root)} + declared guarded/schema-union optional
  prefixes (boats length `in`-guard, material.shaft str-or-list element, hide
  objects[*] two-schema union); staged plan_arrows(arrows/boats_map/SCOPE),
  plan_grid(sets), plan_leaders(leaders), validate_leader_spec over more_items,
  hide_plan over the discovered *-hide-render layer (+assets/sets; dash is an
  external file, no root). Scanner: BoolOp `or` chains, enumerate binding,
  module-constant loop keys.
- `unit3-build/spec/check_skeleton.py` (one hunk): an optional (.get) read
  through a None container is not a shape failure (layout delta=None exposed by
  the BoolOp fix); required reads still fail. NOTE: U3-CHECK-SKELETON-LIVE
  started 05:11 editing check_skeleton copies — Ravi to reconcile this hunk
  with that worker; it is not in pre/ (copied after the edit, deleted).
- `kit/selftest_checks.py`: `_arrow_built(spec_dir, layout)` from the builders'
  own naming functions (arrow_layer.arrow_names map+history,
  leader_rig.leader_object_names items+more_items); declared-but-malformed
  (entry without id, duplicate built name, leaders without arrows, built name
  in layout, unreadable/wrong-shape layers) = named problems in chk_hide and
  chk_owner_resolution, never a silent empty set; no arrows.json = empty
  (Unit 1/2). Hide partition = layout + arrow-built. Layers carry arrow_built.
- `kit/check_expect.py` builder_resolution: layers['arrow_built'] = created
  editable names (exactly once); malformed/duplicate/colliding-with-created
  refused by name; counted as its own class.

## Proof (logs beside this file; pre-edit copies in pre/)
- before.log: from PROJ `python3 -c "import sys; sys.path.insert(0,'unit3-build/spec'); import consumers; print(len(consumers.consumed()))"`
  basis live merged spec scan: 330 reads, boats_map/hide/SCOPE/sets.grid = [].
- probe.py / probe.log / probe-rerun.log (identical): from PROJ
  `python3 work/kit-consumers-arrow-layer/probe.py` (under cpulock) ALL PASS —
  474 consumed reads; named reads present (boats angle_deg, grid z_axis/origin,
  defaults seat hub_z, placement start, overlap_episodes, material.shaft,
  more_items enter.mode, leaders defaults, hide objects/always_visible, SCOPE
  range); check_skeleton.consumer_problems live spec = []; arrow_built 79 names,
  builder_resolution anim/hide problems 0 (was 63+67), total 0; chk_hide passes;
  known-bads each refused by name (no-id entry, duplicate id, leaders without
  arrows, built name in layout, malformed/duplicate/colliding arrow_built,
  hide partition extra unknown name); no-arrows spec = empty, no problem.
- selftest-u3-before.log: 21/24 (camera, hide partition extra 67, owner
  resolution). selftest-u3-after.log: 22/24 — hide passes; remaining camera
  rig and owner-resolution placement problems (6: B033/Flash parent, History
  axis/Origin/Shimmer/Size axis parentinv) are pre-existing, not arrow names,
  information-only. Command from PROJ `python3 kit/selftest_checks.py unit3-build/spec`.
- consumers.log: from PROJ `python3 kit/selftest_checks.py` (Unit 1, CI
  build-checks) PASS 30/30. Its check_skeleton full run crashes in mutants()
  (leaders more_items[0], emptied by story-order leader removal) — pre-existing,
  owner U3-CHECK-SKELETON-LIVE running; not this job.
- test-arrow-layer.log: from PROJ `python3 kit/test_arrow_layer.py` PASS 149/149.

## Named limits
- Hub (`Hub | tray`) and grid instance objects are arrow-layer-built but not in
  arrow_built: no anim/hide row names them today; task named arrow_names +
  leader_object_names only.
- Chunk spec copies of consumers.py/check_skeleton.py were not touched
  (boundary: no chunk files); they go stale against the merged spec copy until
  a chunk-spec refresh or U3-CHECK-SKELETON-LIVE's copy decision.
- Freeze-pending literals grow with the new maximal reads (hide runs, boats):
  consumer_problems is 0; pinning filled literals stays the post-review freeze.
