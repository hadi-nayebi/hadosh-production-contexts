# U5-ARROW-3D — tip-track arrows with hub spans (Dec 26, 2026)

Unit 5's arrows are declared by where the tip is, not by a story angle. This job closes the two
KIT-MULTI-HUB limits (arrows moving between hubs; true 3D direction) for the straight arrows.

## Spec shape (`unit5-build/spec/arrows.json`, written by `unit5-build/extract_spec_u5.py`)
```json
{"tip_arrows": {"items": [{"id": "canoe", "shaft_d": 0.001280864,
  "material": {"shaft": "Glass • object emission", "head": "Glass • object emission"},
  "hub_spans": [[1, 929, "Hub | local"], [930, 1814, "Hub | distant"], "..."],
  "drawn_runs": [[226, 592], "..."],
  "tip_keys": {"x": [{"co": [1.0, 3.77], "hl": [], "hr": [], "ipo": "LINEAR"}], "y": [], "z": []}}]}}
```
- `hub_spans`: contiguous `[first, last, hub]`, covering the unit; the tail sits on the span hub by
  construction and switches at the span edge (root location CONSTANT, never blended through space).
  Spans are the F4 windows, first span extended to frame 1 (tails on Hub | local before its grid opens).
- `tip_keys`: the evaluated v7 Head track, refit sparse by the extractor, film frame. Direction and
  length derive per frame from tip − hub: true 3D, the distant-span direction has a large +Z part.
- `shaft_d`: twice the v7 shaft's recorded world radius (custom prop `arrow_world` Rs). Head from the
  kit standard off that diameter, capped at the head_dims fraction of the shortest drawn length, one
  world size for the whole unit.
- Colour identity/fade stays Object.color: the extractor now also writes shaft/head colour channels
  into `anim.json` (the one shared material carries no per-boat identity, so tip arrows are exempt
  from the map-arrow material-owner rule). `anim_problems` allows only shaft/head colour on a tip rig;
  the builder keys the rig itself.
- Rig: `Vector | id` (quaternion root at the hub) → `Length | id` / `Headpivot | id` → `Shaft | id` /
  `Head | id` (v7 mesh names, so colour channels bind). Root quaternion + Length/Head x LINEAR,
  adaptively subdivided in the plan until the built tip tracks the declared tip within the plan
  tolerance on drawn frames. Absence is CONSTANT `hide_render` from `drawn_runs`, never scale 0.

## Proof (from PROJ; logs beside this file)
- `python3 work/u5-arrow-3d/probe_tip.py` → `probe.log`: every boat on its span hub, distant direction
  true 3D, built tip vs declared tip on every drawn frame, tip evaluation against
  `kit/sparse_keys.eval_fcurve`, and the known-bads (unknown hub, span gap/overlap, NaN tip, bool
  shaft_d, drawn run outside spans, unknown key, missing material, unsorted tip keys, empty items,
  tip arrows in a single-hub unit) each refused by name.
- `python3 kit/dryrun_build.py unit5-build/spec` → `dryrun.log`: all layers ok, arrows present.
- Blender proof `work/u5-arrow-3d/blender_proof.py` (one moving-hub arrow, evaluated matrices at both
  hubs and every switch edge) → `blender_proof.log`.
- `python3 kit/test_arrow_layer.py` and `python3 work/kit-multi-hub/probe_multi.py` → logs beside.
- Frozen Units 1–4: `equiv.py` before/after + `compare.py` → `compare.log`. The remaining diff lines
  are a sibling job's concurrent kit work (U6 axis_dashes plan key, arrow-material count, fades layer),
  landed between the two runs; no tip-arrow line differs, and Units 1–2 are byte-identical.

## Named limits (owner U5-ARCS-DASHES, registered scheduled)
- The curved FAR arcs, GN dash sets, glow runs and mean arrow are not built: they stay declared in
  `unit5-build/spec-pending/u5-arrows-pending.json` with owner U5-ARCS-DASHES. Until that lands the
  bend passage shows straight tip arrows only. No consumer reads the pending file, so nothing is
  silently dropped; the dry run passes on the loaded spec.
- Extractor rerun note: the full extractor rewrites `camera.json` with the rig TODO; this job restored
  the U5-CAM-RIG fitted `camera.json` after its run (spec-before backup beside this file). A future
  extractor rerun must do the same until the extractor learns to preserve the fitted rig.
