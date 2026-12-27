# REV-U5-PROPS-LIB — right way (Dec 26, 2026)

Verdict: **right way**. No must-fix. `U5-PROPS-LIB` + this review closed
done in one register update, `method_verdict: right way` on the build.

Judged the built `unit5-build/assets/u5_props.blend` itself in Blender
(short session under blender.lock), not builder logs:
`work/rev-u5-props-lib/probe_rev.py` → `probe.log`
`REV_U5_PROPS PASS kept 145 groups 27 transforms/colour/hide exact
sz_fade 145 actions 0 fonts/images packed-exact`.

Critical list, each covered:
- Census: local objects exactly spec/assets.json members, 145, in 27
  group collections with exact membership; animated root `U5 | props`
  children exactly the 27 collections; 28 collections total, no extra;
  no linked libraries.
- Rest state vs spec/layout.json for all 145: type (135 MESH, 10 FONT),
  loc, quaternion (sign-equivalent), scale, colour, hide_render/
  hide_viewport, rot_mode QUATERNION — all exact within float32
  (tol 2e-6, scale 2e-7). Parents all None; constraints 0; material
  slots exactly layout (`Glass • object emission` on all 145).
- No actions, no object/material animation carried.
- sz_fade prep: `sz_fade=0` on all 145 objects; kept material Glass
  carries the Attribute(INSTANCER, sz_fade) → add0 → mix → transparent
  node prep (kit/fades.ensure_fade_material form).
- Fonts exact: 4 (Bfont Regular builtin; Lora Bold, Oswald Bold,
  Workshop Serif Bold packed, filepaths as proof); 10 labels body+font
  exact. Images exact: B033/B040-exposure.png packed, proof filepaths.
- Source unchanged: ref sha256 a7a5befe…625a7b = proof before/after;
  output sha256 4666656b…0493 = proof output_sha256 (re-hashed at review).
- Rerun myself: from PROJ `python3 unit5-build/check_u5_assets.py`
  (`check.log`) PASS kept 145 groups 27 materials 3 fonts 4, its 5
  known-bads FAIL by name. Dry run (`dryrun.log`): `L2_assets ok`,
  census objects=145 materials=3 collections=28. (Overall dry-run FAIL
  is L6c_grid FakeMatrix from parallel kit/camera work, not L2.)
- Own known-bads 12/12 FAIL by name (probe.log): loc shifted, colour,
  hide flipped, sz_fade dropped, parent set, action added, font
  unpacked, image path swapped, unseen trailing-space member name,
  extra collection, material fade prep dropped, label body changed.

Archive (1, dropped with reason in review-archive.jsonl): excluded-only
`Print / B033+B040` materials ride fake-user without sz_fade node prep.
No spec/kit consumer names them (grep, 0 hits); all kept objects use
prepped Glass; build_unit preps member materials at build if consumed.
Archive check still exits 1 on 5 pre-existing invalid + 2 dead targets;
this row valid.

Named limit accepted (builder's, F7): pill facing constraint has no
consumer in the loaded spec, owner U5-CAM-RIG. Not re-archived.
