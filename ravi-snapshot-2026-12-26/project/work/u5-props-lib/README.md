# U5-PROPS-LIB — evidence (Dec 26, 2026)

Built `unit5-build/assets/u5_props.blend` from `unit5-build/ref/u5-v7-build-ref.blend`
(source SHA asserted before/after, never saved over; proof
`unit5-build/proof/u5-props-extract.json`). Membership is spec/assets.json
exactly: extract log prints kept 145, groups 27, labels 10, fade_mats 1,
fade_unprepared 0, fonts_copied 0, excl_only_mats 2. That is the spec's
145 members (143 library objects + 2 tags), each in its named collection
under the animated root, rest transforms/colour/hide from spec/layout.json,
parents cleared (layout parent null for all), no actions carried
(proof actions_left empty), sz_fade fade preparation on every kept object
and material. Excluded-object materials ride with a fake user for the
arrow builder. Fonts are packed in the reference (exact watched files,
no substitution); images packed.

Commands (from PROJ), each log is that command's output alone:
- extraction (Blender, blender.lock): `extract.log` beside this file,
  script `unit5-build/extract_u5_props.py`, refuses without SZ_ADMITTED.
- from PROJ `python3 unit5-build/check_u5_assets.py` — `check.log`:
  CHECK_U5_ASSETS PASS kept 145 groups 27 materials 3 fonts 4, with
  in-memory known-bad probes (member dropped, undeclared object,
  collection member dropped, dangling font, material duplicated)
  each FAILing by name.
- dry run `kit/dryrun_build.py unit5-build/spec` under cpulock —
  `dryrun.log`: L2_assets ok, L4_anim ok, L4b_hide ok, census
  objects=145 materials=3 collections=28; remaining failure is
  L6_camera (camera rig TODO, owner U5-CAM-RIG) + its L6c_grid cascade.
- link smoke (Blender, blender.lock) `unit5-build/smoke_u5_assets.py` —
  `smoke.log`: SMOKE_U5_ASSETS PASS objects 145 editable 145 sz_fade 145.

Named limit (F7): hearth/pill sizes are world-unit scale keys already in
spec layout/anim; the pill facing constraint has no consumer in the
loaded spec (layout constraints empty, no labels layer) and a library
constraint cannot target the shot camera. Owner U5-CAM-RIG, requirement
written into its register task in the code-done batch. No other limit:
every declared member, collection, material and font is accounted for
by the census check above.
