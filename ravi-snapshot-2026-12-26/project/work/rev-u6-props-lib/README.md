# REV-U6-PROPS-LIB — right way (Dec 26, 2026)

Verdict: **right way**. No must-fix in the library. `U6-PROPS-LIB` and
this review closed done in one register update, `method_verdict: right
way` on the build. Two archive items below (MF10 facing owner, check
blind spots) — neither changes a frame of this library.

Judged the built `unit6-build/assets/u6_props.blend` itself, read-only
Blender session under blender.lock (`probe_blend.py` → `probe.log`):
`PROBE PASS objects 136 collections 16 materials ['Glass • object
emission'] actions 0 libraries 0`, rest_bad 0, animdata 0,
constraints 0, modifiers 0, root_children 15, root_objects 136.

Critical list (worker_review + unit_upgrade Assets), each covered:
- Census exact: local objects = spec/assets.json members exactly
  (136, C1+C2, 15 groups), each group collection's members exact, no
  duplicates, animated root `U6 | props` children exactly the 15 group
  collections and all_objects exactly the 136; 16 collections total,
  no extra; no linked libraries; parents all None (layout parent null).
- Rest vs spec/layout.json, all 136: type, loc, scale, colour,
  hide_render/hide_viewport, rot_mode, quaternion/euler, material
  slots — exact (tol 2e-6). No actions, no object/data/material/
  node-tree animation carried.
- Materials: exactly 1, `Glass • object emission` (= layout set;
  proof excluded_materials same name, excl_only fake-user 0).
- Fonts: 3 — Bfont Regular builtin; Caveat Bold and Workshop Serif
  Bold packed (filepaths point at unit6-ravi-v2 copies but packed_file
  true, so no dangling path). Images 0.
- Source unchanged: ref sha256 ba0ea40b…d0652 before/after (= proof);
  output sha256 1e43e35d…a498 re-hashed at review (= proof/note).
- Rerun myself under cpulock: from PROJ
  `python3 unit6-build/assets/check_u6_assets.py`
  (`check-rerun.log`) PASS kept 136 groups 15 materials 1 fonts 3
  unjudged 0; its 5 known-bads (member dropped, undeclared object,
  collection member dropped, dangling font, material duplicated) FAIL
  by name. Link smoke log: PASS 136 editable (builder's; root override
  hierarchy re-proven by probe root counts).
- Dry run 1-702 rerun on the chunk spec (`dryrun-1-702.log`):
  L2_assets ok, L4_anim ok, L4b_hide ok, census objects=136
  materials=1 collections=16. Overall FAIL is only L6c_grid dry-run
  stand-in gap (now `FakeModifiers` not subscriptable, arrow_layer
  build_grids; builder log had FakeMatrix.Identity) — kit stand-in,
  not this library, not a defect here.

Archive (2, in review-archive.jsonl):
1. MF10 FONT facing: spec/assets.json library_job + anim.json refused
   list assign camera-facing Damped Track to U6-PROPS-LIB (42 FONT, 0
   rotation channels in anim), but the library carries 0 constraints
   and no facing declaration the builder consumes; extract docstring
   transfers it to "GEN builder / U6-CAM-RIG", neither live task names
   MF10. Not a library defect (a library cannot target the shot
   camera; U5 precedent REV-U5-PROPS-LIB named limit), and GEN compare
   has no MF10 exemption, so it cannot pass silently. Disposition:
   job U6-GEN-C1 — parent to amend that task (add facing constraint on
   override, or name CAM-RIG) before its compare is judged.
2. check_u6_assets blind spots (unseen plants, `unseen-plants.log`):
   extra material, extra collection, rest loc drift, renamed packed
   font all PASS the builder check (presence-only materials/collections,
   no rest/font-name judgement). Product itself is exact by probe +
   extraction asserts, so archive; lesson added to unit_upgrade Assets
   known-bads (set equality both ways + rest drift). Docstring run
   paths in check/smoke still say unit5-build/ — same archive row.
Archive check: exits 1 on pre-existing rows only (5 invalid disposition,
2 dead targets lines 427/449); both rows above valid, not listed.
