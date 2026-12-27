# Unit 3 spec fill map — every TODO_DUMP marker, its exact source, transform, proof

U3-SPEC-FILL-PREP, Dec 25 2026. Fill is mechanical from this map once U3-DUMP lands.
Counts reconcile exactly: **128 fill markers** in spec JSON = 128 rows in `spec/TODO-FILL.tsv`
= 128 rows below (asserted by `make_spec_fill_map.py`). 16 further `TODO_DUMP` strings are
`_status` prose in each layer file, not markers. `catalogue-allow.json` mentions are mutant
names, not markers. Machine-readable twin: `spec-fill-map.json`.

## What the dump session actually writes (run_u3_dump.sh)

- `dump/dump-v6.json`, `dump/dump-v9.json` — build-method dump (`dump_build.py`): scene,
  sequencer, collections, materials, objects (loc/scale/world_loc/parent/constraints/data/anim;
  **no rotation values, no mesh dimensions**), actions, counts.
- `dump/extras-v6.json` — `dump_u3_extras.py`: arrows (scale_keys, delta_scale_keys,
  world_scale_runs, parent; docstring promises first/last presence frame but code does not write it — presence comes from eval pres), tethers (parent, local, parent-inverse identity,
  constraints, world start/end runs), missing Tether.A/B named.
- `dump/v6.json` + `v6.{mw,col,pres,ch}` — evaluated every frame (`gen_proof_dump.py --look auto`):
  world matrices, object colour, presence, scalar channels. `dump/v6-acceptance.json` from check_dump.
- **NOT written: `dump/keys-v6.json`** — 35 fill rows cite it. Produce it with pure Python,
  no Blender: `python3 unit1-fix2/read_keys.py unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend unit3-build/dump/keys-v6.json`
  (every F-curve key unrounded; Unit 2 precedent). Verify its source blend sha matches acceptance.

## Gaps and decisions (flagged by name, not silently filled)

1. **Geometry gap** — rod diameter (`shaft_d` x2 + every map_arrows item) and tray top z:
   no dump output carries mesh dimensions/bbox. Source is an SDNA/census parse of the v6
   blend (extract_spec.py `sdna_objects` / kit/blend_census precedent) x evaluated scale.
   The fill job writes that extractor (Unit 2 `extract_spec.py` is the pattern; no U3
   extractor exists yet).
2. **Sequencer fade gap** — `sound.json.mix.end_fade`: dump sequencer strips carry no fade
   fields. SDNA-parse the strip, or add fade fields to dump_build.py before the session.
3. **Rotation gap** — `layout.json.objects` rot: dump has rot_mode only; SDNA parse
   (asserted against dump loc/scale/parent, U2 precedent).
4. **Decisions, not reads** — `arrows.json.overlap_episodes` (Hadi taste Q4 thinner vs
   shrink), `boats_map.json.boats` (story angle/length re-derivation).
5. **Later jobs** — camera rig 13 rows = U3-CAM-RIG fit; `camera.json.proof.worst_px` and
   `u3-hide-render.json.intended_diff_frames` = roundtrip; `assets.json.label_rescale`
   needs U3-ASSETS census.
6. **Expansions** — `arrows.json.map_arrows.items` and `leaders.json.more_items` are single
   TODO strings that expand to record lists (arrow_seat.SPEC_KEYS per arrow; full leader
   record per annotation). Census set-equal is the proof, not row count.

## Fill order

1. read_keys -> keys-v6.json. 2. Presence/hide-render from eval dump. 3. Classification
(assets groups, deletions, fades). 4. Layout/anim/look/dictionary. 5. Arrows/leaders/
boats_map/sets grid. 6. U3-CAM-RIG fit, then camera rows. 7. Sound. 8. Intended-difference
spans/objects. 9. INDEX last (hashes of filled files). 10. `check_skeleton.py` green,
review filled values, only then `--freeze` pins (never freeze to silence a failure),
`kit/dryrun_build.py` before any Blender admission.

## The 128 rows (TSV order)

### INDEX.json

| spec path | source | transform | proof |
|---|---|---|---|
| `INDEX.json.reference.sha256` | v6 .blend file | sha256 full hex; must equal run_u3_dump.sh REF_SHA a61a5be8… and v6-acceptance.json sha | check_dump acceptance PASS with same sha |
| `INDEX.json.inputs.unit3-build/dump/dump-v6.json` | dump/dump-v6.json | hash16 = sha256(file bytes)[:16] (extract_spec.sha) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `INDEX.json.inputs.unit3-build/dump/keys-v6.json` | dump/keys-v6.json | hash16 after read_keys run | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `INDEX.json.inputs.unit3-build/spec/sets.json` | spec/sets.json after fill | hash16, computed after sets fill, before INDEX | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `INDEX.json.inputs.unit1-final/work/snd/03/strips.json` | unit1-final/work/snd/03/strips.json | hash16 at fill time (provenance only; takes come from v6 sequencer, row sound.mix.takes) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `INDEX.json.counts.objects` | dump/dump-v6.json counts.objects / len(objects) | copy int; cross-check counts dict | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `INDEX.json.counts.kept` | DERIVED: counts.objects - deleted groups (assets/layout classification) | arithmetic after classification; kept+deleted=objects | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned; kit/dryrun_build.py on filled spec |
| `INDEX.json.counts.groups` | DERIVED: assets.json.groups classification | per-group member counts; sum = kept | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `INDEX.json.counts.anim_channels` | DERIVED: len(anim.json.channels) after fill | count | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `INDEX.json.counts.static` | DERIVED: len(anim.json.static) after fill | count | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `INDEX.json.counts.look` | DERIVED: len(look.json.params) after fill | count | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `INDEX.json.counts.decimated_channels` | DERIVED: sparse_keys decimation pass over anim channels | count channels decimated (kit/sparse_keys, tol 1e-5, U2 precedent) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `INDEX.json.counts.hide_objects` | DERIVED: u3-hide-render.json.objects | count keys | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `INDEX.json.counts.always_visible` | DERIVED: u3-hide-render.json.always_visible | len | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `INDEX.json.counts.always_hidden` | DERIVED: u3-hide-render.json.always_hidden | len | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `INDEX.json.counts.delta_objects` | dump/dump-v6.json objects + SDNA parse of v6 .blend (extract_spec.py sdna_objects precedent) | objects with nonzero delta loc/rot or delta scale != 1 (extract_spec delta list) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
### anim.json

| spec path | source | transform | proof |
|---|---|---|---|
| `anim.json.channels` | dump/keys-v6.json actions{} + dump/dump-v6.json owner map (object/data/shape-key/material/compositor anim.action) | every animated channel in Unit 2 channel schema; per-frame baked runs -> sparse Bezier (kit/sparse_keys decimate_baked tol 1e-5); flat colour-alpha -> static | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned; roundtrip compare vs v6 eval dump (judged, never exempted) |
| `anim.json.static` | dump/keys-v6.json flat channels | channels constant over 1..4084 -> static values dict | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned; roundtrip compare vs v6 eval dump (judged, never exempted) |
### arrows.json

| spec path | source | transform | proof |
|---|---|---|---|
| `arrows.json.history_axis[0].shaft_d` | GEOMETRY GAP: no mesh dimensions in any dump output; SDNA parse of v6 .blend (extract_spec.py sdna_objects precedent) mesh bbox of rod object (named in history_axis_placement) x world scale from dump/v6.json+v6.{mw,col,pres,ch} mw | rod diameter = bbox cross-section x evaluated scale at a settled frame; audit expects ~0.014 | arrow_pair.check_unit_arrows (head_dims tie); check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `arrows.json.history_axis[0].length` | DERIVED: history_axis_placement start/end (below) + head extent | \|end-start\| of rod+head in world units | arrow_pair.check_unit_arrows; check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `arrows.json.history_axis[0].surface_z` | DERIVED: sets.json.tray.top_z (same fill) | copy tray top z under history axis | arrow_seat seat check (lowest cone point >= surface_z); check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `arrows.json.history_axis[1].shaft_d` | GEOMETRY GAP: no mesh dimensions in any dump output; SDNA parse of v6 .blend (extract_spec.py sdna_objects precedent) mesh bbox of rod object (named in history_axis_placement) x world scale from dump/v6.json+v6.{mw,col,pres,ch} mw | rod diameter = bbox cross-section x evaluated scale at a settled frame; audit expects ~0.014 | arrow_pair.check_unit_arrows (head_dims tie); check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `arrows.json.history_axis[1].length` | DERIVED: history_axis_placement start/end (below) + head extent | \|end-start\| of rod+head in world units | arrow_pair.check_unit_arrows; check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `arrows.json.history_axis[1].surface_z` | DERIVED: sets.json.tray.top_z (same fill) | copy tray top z under history axis | arrow_seat seat check (lowest cone point >= surface_z); check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `arrows.json.history_axis_placement.B023 EARLIER.start` | dump/v6.json+v6.{mw,col,pres,ch} mw translation of rod/head objects for B023 EARLIER at settled frame; names from dump/dump-v6.json objects[] | world XYZ of rod tail (start) / head tip (end); axis direction = end-start | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned; roundtrip compare vs v6 eval dump (judged, never exempted) |
| `arrows.json.history_axis_placement.B023 EARLIER.end` | dump/v6.json+v6.{mw,col,pres,ch} mw translation of rod/head objects for B023 EARLIER at settled frame; names from dump/dump-v6.json objects[] | world XYZ of rod tail (start) / head tip (end); axis direction = end-start | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned; roundtrip compare vs v6 eval dump (judged, never exempted) |
| `arrows.json.history_axis_placement.B023 RECENT.start` | dump/v6.json+v6.{mw,col,pres,ch} mw translation of rod/head objects for B023 RECENT at settled frame; names from dump/dump-v6.json objects[] | world XYZ of rod tail (start) / head tip (end); axis direction = end-start | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned; roundtrip compare vs v6 eval dump (judged, never exempted) |
| `arrows.json.history_axis_placement.B023 RECENT.end` | dump/v6.json+v6.{mw,col,pres,ch} mw translation of rod/head objects for B023 RECENT at settled frame; names from dump/dump-v6.json objects[] | world XYZ of rod tail (start) / head tip (end); axis direction = end-start | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned; roundtrip compare vs v6 eval dump (judged, never exempted) |
| `arrows.json.map_arrows.items` | dump/dump-v6.json objects[] Arrowhead*/rod census + dump/extras-v6.json arrows{} (scale_keys, world_scale_runs, parent, presence) + dump/v6.json+v6.{mw,col,pres,ch} mw | EXPAND one TODO string -> list of records, each exactly arrow_seat.SPEC_KEYS {id, shaft_d, length, surface_z, clearance, head, sizing, overlap}: shaft_d/length as history_axis rows (geometry gap applies), surface_z = tray.top_z under boats, overlap null or {factor, mode, source, timing} per overlap_episodes; every tray arrow once (boats, canoe/kayak, houseboat/speedboat, three centre) | arrow_pair.check_unit_arrows single entry point; consumers staged keyset set-equal; check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `arrows.json.overlap_episodes` | DECISION + measurement: dump/v6.json+v6.{mw,col,pres,ch} mw head world positions/sizes (world-space overlap test) + dump/extras-v6.json arrows scale_keys (v6 shrink factors canoe/kayak x0.904, houseboat/speedboat x0.612) | keep a shrink only where heads overlap in WORLD space; factor/mode/timing declared per episode; thinner-only heads is Hadi taste Q4 (~1:48) — do not decide silently | world_sizing overlap tie in check_unit_arrows; Hadi verdict on Q4 recorded |
### assets.json

| spec path | source | transform | proof |
|---|---|---|---|
| `assets.json.groups` | dump/dump-v6.json collections[] + objects[].collections/lib + presence (dump/v6.json+v6.{mw,col,pres,ch} pres/mw) | classify collections -> u3_props:<collection> {collection, members}; set-library members excluded via kit/blend_census census of workshop_set.blend (U2 precedent); never-visible leftovers deleted by name | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned; kit/dryrun_build.py on filled spec; U3-ASSETS extraction census |
| `assets.json.animated_root` | dump/dump-v6.json objects[] anim/parent census | name the animated root object(s) per group schema (Unit 2 shape) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `assets.json.label_rescale` | DERIVED: label census size / layout scale per Ink label | declare exactly per label (U2-LABEL-SIZES lesson); census from kit/blend_census on u3_props after U3-ASSETS | check_expect label-rescale bounds; check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `assets.json.desk_words` | dump/v6.json+v6.{mw,col,pres,ch} pres for desk-word objects, any frame 1..4084 | none visible -> Unit 2 omit block {job, decision:omit, library:kit/assets/desk_words.blend, how, words:{}}; else Unit 1 declaration | check_expect.desk_words_plan refuses missing block; check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `assets.json.unit2_props_carryover` | dump/v6.json+v6.{mw,col,pres,ch} pres/mw f1 + shrink-away span (pre-retime f72-96 -> fresh frames) + dump/dump-v6.json objects[] | list Unit 2 props/plaques present at f1; link from unit2-build/assets/u2_props.blend, never re-extract | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned; kit/dryrun_build.py on filled spec |
### boats_map.json

| spec path | source | transform | proof |
|---|---|---|---|
| `boats_map.json.boats` | DECISION/story: c1 true-map XY from dump/v6.json+v6.{mw,col,pres,ch} mw boat positions at settled map frame, re-derived from story angle/length (equal where story says equal); NO camera input | list {boat, angle_deg, length} per boat; XY = tray origin + angle x length on tray plane; radial() camera compensation deleted (P5a) | boats_map AST/import no-camera check; camera reframe row; roundtrip compare vs v6 eval dump (judged, never exempted) |
### camera.json

| spec path | source | transform | proof |
|---|---|---|---|
| `camera.json.object` | dump/dump-v6.json scene.camera | copy name | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `camera.json.data` | dump/dump-v6.json objects[scene.camera].data {name,lens,sensor,type,clip,shift,dof} | copy dict (data_info CAMERA branch) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `camera.json.rig.moves[0].frames` | dump/keys-v6.json camera object action location/rotation channels | move span where camera channels change (pre-retime 84-169 is NOT the answer; fresh v6 frames) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `camera.json.rig.moves[1].frames` | dump/keys-v6.json camera channels | second move span (pre-retime 1314-1385 likewise stale) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `camera.json.rig.keys` | dump/keys-v6.json camera channels | key frames/values feeding the rig fit | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `camera.json.rig.controller` | LATER JOB U3-CAM-RIG: fit from dump/keys-v6.json camera channels (fit_cam_rig.py precedent, Unit 2 rig key) | copy fitted controller from U3-CAM-RIG output; not a dump read | check_cam_rig-style proof vs eval dump mw camera; check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `camera.json.rig.prop` | LATER JOB U3-CAM-RIG: fit from dump/keys-v6.json camera channels (fit_cam_rig.py precedent, Unit 2 rig key) | copy fitted prop from U3-CAM-RIG output; not a dump read | check_cam_rig-style proof vs eval dump mw camera; check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `camera.json.rig.start` | LATER JOB U3-CAM-RIG: fit from dump/keys-v6.json camera channels (fit_cam_rig.py precedent, Unit 2 rig key) | copy fitted start from U3-CAM-RIG output; not a dump read | check_cam_rig-style proof vs eval dump mw camera; check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `camera.json.rig.end` | LATER JOB U3-CAM-RIG: fit from dump/keys-v6.json camera channels (fit_cam_rig.py precedent, Unit 2 rig key) | copy fitted end from U3-CAM-RIG output; not a dump read | check_cam_rig-style proof vs eval dump mw camera; check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `camera.json.rig.look` | LATER JOB U3-CAM-RIG: fit from dump/keys-v6.json camera channels (fit_cam_rig.py precedent, Unit 2 rig key) | copy fitted look from U3-CAM-RIG output; not a dump read | check_cam_rig-style proof vs eval dump mw camera; check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `camera.json.rig.target` | LATER JOB U3-CAM-RIG: fit from dump/keys-v6.json camera channels (fit_cam_rig.py precedent, Unit 2 rig key) | copy fitted target from U3-CAM-RIG output; not a dump read | check_cam_rig-style proof vs eval dump mw camera; check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `camera.json.rig.track` | LATER JOB U3-CAM-RIG: fit from dump/keys-v6.json camera channels (fit_cam_rig.py precedent, Unit 2 rig key) | copy fitted track from U3-CAM-RIG output; not a dump read | check_cam_rig-style proof vs eval dump mw camera; check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `camera.json.rig.constraint` | LATER JOB U3-CAM-RIG: fit from dump/keys-v6.json camera channels (fit_cam_rig.py precedent, Unit 2 rig key) | copy fitted constraint from U3-CAM-RIG output; not a dump read | check_cam_rig-style proof vs eval dump mw camera; check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `camera.json.rig.rail_resolution` | LATER JOB U3-CAM-RIG: fit from dump/keys-v6.json camera channels (fit_cam_rig.py precedent, Unit 2 rig key) | copy fitted rail_resolution from U3-CAM-RIG output; not a dump read | check_cam_rig-style proof vs eval dump mw camera; check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `camera.json.rig.camera_rail` | LATER JOB U3-CAM-RIG: fit from dump/keys-v6.json camera channels (fit_cam_rig.py precedent, Unit 2 rig key) | copy fitted camera_rail from U3-CAM-RIG output; not a dump read | check_cam_rig-style proof vs eval dump mw camera; check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `camera.json.rig.aim_rail` | LATER JOB U3-CAM-RIG: fit from dump/keys-v6.json camera channels (fit_cam_rig.py precedent, Unit 2 rig key) | copy fitted aim_rail from U3-CAM-RIG output; not a dump read | check_cam_rig-style proof vs eval dump mw camera; check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `camera.json.rig.dolly_keys` | LATER JOB U3-CAM-RIG: fit from dump/keys-v6.json camera channels (fit_cam_rig.py precedent, Unit 2 rig key) | copy fitted dolly_keys from U3-CAM-RIG output; not a dump read | check_cam_rig-style proof vs eval dump mw camera; check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `camera.json.rig.aim_remap_keys` | LATER JOB U3-CAM-RIG: fit from dump/keys-v6.json camera channels (fit_cam_rig.py precedent, Unit 2 rig key) | copy fitted aim_remap_keys from U3-CAM-RIG output; not a dump read | check_cam_rig-style proof vs eval dump mw camera; check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `camera.json.rig.reframe_for_map_true_xy` | DERIVED after boats_map fill: project every boat XY through rig camera at map frames | boolean/adjustment: every boat in frame (P5a); if reframe needed it is an intended difference, declared | roundtrip compare vs v6 eval dump (judged, never exempted); contact sheet viewed |
| `camera.json.proof.worst_px` | LATER: roundtrip compare GEN vs v6 eval dump | worst camera reprojection error px, measured not estimated | roundtrip compare vs v6 eval dump (judged, never exempted) |
### dictionary_rig.json

| spec path | source | transform | proof |
|---|---|---|---|
| `dictionary_rig.json.present` | dump/v6.json+v6.{mw,col,pres,ch} pres for dictionary objects, any frame | boolean; agrees with sets rigged_assets.dictionary row | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `dictionary_rig.json.owners` | dump/keys-v6.json actions owner map via dump/dump-v6.json | dictionary control owners (DICT \| controls root) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `dictionary_rig.json.rig` | dump/keys-v6.json dictionary control channels | rig keys in Unit 2 dictionary_rig schema; shot keys only the controls | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
### fades.json

| spec path | source | transform | proof |
|---|---|---|---|
| `fades.json.groups` | dump/dump-v6.json scene.compositor_nodes anim (Mix Fac channels) + dump/keys-v6.json compositor action | classify each Mix/dissolve interval like unit2 fades18: real fade / leftover / no visible change; real fades -> kit/fades groups; leaders enter mode=fade (P3) | fades classification proof (check_fades precedent); check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `fades.json.no_gen_fade` | DERIVED: fades classification above | list intervals deliberately given no GEN fade, each with reason | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
### intended-differences.json

| spec path | source | transform | proof |
|---|---|---|---|
| `intended-differences.json.differences[0].span` | dump/v6.json+v6.{mw,col,pres,ch} pres runs (presence = pres==1 and world scale > 1e-3 from mw) | frame span(s): history axis life; fresh v6 frames only | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `intended-differences.json.differences[0].objects` | dump/dump-v6.json objects[] census | object name list: EARLIER/RECENT rod+head objects; every name exists in dump | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `intended-differences.json.differences[1].span` | dump/v6.json+v6.{mw,col,pres,ch} pres runs (presence = pres==1 and world scale > 1e-3 from mw) | frame span(s): each map arrow life; fresh v6 frames only | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `intended-differences.json.differences[1].objects` | dump/dump-v6.json objects[] census | object name list: map arrow rod/head objects; every name exists in dump | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `intended-differences.json.differences[2].span` | dump/v6.json+v6.{mw,col,pres,ch} pres runs (presence = pres==1 and world scale > 1e-3 from mw) | frame span(s): B035 life incl. word slide (pre-retime f3748-3893 stale); fresh v6 frames only | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `intended-differences.json.differences[2].objects` | dump/dump-v6.json objects[] census | object name list: B035 tether/word objects; every name exists in dump | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `intended-differences.json.differences[3].span` | dump/v6.json+v6.{mw,col,pres,ch} pres runs (presence = pres==1 and world scale > 1e-3 from mw) | frame span(s): whole unit [1,4084]; fresh v6 frames only | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `intended-differences.json.differences[3].objects` | dump/dump-v6.json objects[] census | object name list: leader/thread objects (shadow off); every name exists in dump | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `intended-differences.json.differences[4].span` | dump/v6.json+v6.{mw,col,pres,ch} pres runs (presence = pres==1 and world scale > 1e-3 from mw) | frame span(s): whole map, boats placed onward; fresh v6 frames only | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `intended-differences.json.differences[4].objects` | dump/dump-v6.json objects[] census | object name list: boat objects; every name exists in dump | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `intended-differences.json.differences[5].span` | dump/v6.json+v6.{mw,col,pres,ch} pres runs (presence = pres==1 and world scale > 1e-3 from mw) | frame span(s): print life from B033 photo; fresh v6 frames only | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `intended-differences.json.differences[5].objects` | dump/dump-v6.json objects[] census | object name list: photo print object; every name exists in dump | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `intended-differences.json.differences[6].span` | dump/v6.json+v6.{mw,col,pres,ch} pres runs (presence = pres==1 and world scale > 1e-3 from mw) | frame span(s): every arrow life; fresh v6 frames only | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `intended-differences.json.differences[6].objects` | dump/dump-v6.json objects[] census | object name list: all arrow rod/head objects; every name exists in dump | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
### layout.json

| spec path | source | transform | proof |
|---|---|---|---|
| `layout.json.delta_objects` | SDNA parse of v6 .blend (extract_spec.py sdna_objects precedent) | objects with nonzero delta transforms (same list as INDEX counts.delta_objects source) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `layout.json.objects` | dump/dump-v6.json objects[] {loc, scale, parent, collections, lib} + SDNA parse of v6 .blend (extract_spec.py sdna_objects precedent) exact rot/delta/parentinv (DUMP has rot_mode only, no rotation values) | per kept object {loc, rot, scale, parent, ...} Unit 2 schema; SDNA loc/scale/parent asserted vs dump <1e-6 (extract_spec precedent) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned; kit/dryrun_build.py on filled spec; roundtrip compare vs v6 eval dump (judged, never exempted) |
### leaders.json

| spec path | source | transform | proof |
|---|---|---|---|
| `leaders.json.items[0].from.obj` | dump/dump-v6.json objects[] + dump/extras-v6.json tethers{} parent | name of speedboat pin/boat object the line anchors to | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `leaders.json.items[0].from.local` | dump/extras-v6.json tethers runs start (world) + dump/v6.json+v6.{mw,col,pres,ch} mw of from.obj at hold frame | world attach point -> from.obj local space (inverse mw); constant over life or flag | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `leaders.json.items[0].to.local` | dump/extras-v6.json tethers runs end (world) + dump/v6.json+v6.{mw,col,pres,ch} mw of to.obj at hold frame | world attach point -> word local space (inverse mw) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `leaders.json.items[0].colour` | dump/dump-v6.json materials[line material].diffuse/nodes + objects[].color; cross-check dump/v6.json+v6.{mw,col,pres,ch} col | line colour RGB(A); state which source won if diffuse != object colour | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `leaders.json.items[0].enter.frame` | dump/keys-v6.json line object action (scale/alpha/hide channels) + dump/v6.json+v6.{mw,col,pres,ch} pres first-present frame | enter start frame, fresh v6 | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `leaders.json.items[0].enter.frames` | dump/keys-v6.json same channels | enter duration frames (fade length) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `leaders.json.items[1].from.obj` | dump/dump-v6.json objects[] + dump/extras-v6.json tethers{} parent | name of houseboat object the line anchors to | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `leaders.json.items[1].from.local` | dump/extras-v6.json tethers runs start (world) + dump/v6.json+v6.{mw,col,pres,ch} mw of from.obj at hold frame | world attach point -> from.obj local space (inverse mw); constant over life or flag | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `leaders.json.items[1].to.obj` | dump/dump-v6.json objects[] | name of houseboat word object | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `leaders.json.items[1].to.local` | dump/extras-v6.json tethers runs end (world) + dump/v6.json+v6.{mw,col,pres,ch} mw of to.obj at hold frame | world attach point -> word local space (inverse mw) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `leaders.json.items[1].colour` | dump/dump-v6.json materials[line material].diffuse/nodes + objects[].color; cross-check dump/v6.json+v6.{mw,col,pres,ch} col | line colour RGB(A); state which source won if diffuse != object colour | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `leaders.json.items[1].enter.frame` | dump/keys-v6.json line object action (scale/alpha/hide channels) + dump/v6.json+v6.{mw,col,pres,ch} pres first-present frame | enter start frame, fresh v6 | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `leaders.json.items[1].enter.frames` | dump/keys-v6.json same channels | enter duration frames (fade length) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `leaders.json.items[2].from.obj` | dump/dump-v6.json objects[] + dump/extras-v6.json tethers{} parent | name of carrack object the line anchors to | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `leaders.json.items[2].from.local` | dump/extras-v6.json tethers runs start (world) + dump/v6.json+v6.{mw,col,pres,ch} mw of from.obj at hold frame | world attach point -> from.obj local space (inverse mw); constant over life or flag | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `leaders.json.items[2].to.obj` | dump/dump-v6.json objects[] | name of carrack word object | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `leaders.json.items[2].to.local` | dump/extras-v6.json tethers runs end (world) + dump/v6.json+v6.{mw,col,pres,ch} mw of to.obj at hold frame | world attach point -> word local space (inverse mw) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `leaders.json.items[2].colour` | dump/dump-v6.json materials[line material].diffuse/nodes + objects[].color; cross-check dump/v6.json+v6.{mw,col,pres,ch} col | line colour RGB(A); state which source won if diffuse != object colour | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `leaders.json.items[2].enter.frame` | dump/keys-v6.json line object action (scale/alpha/hide channels) + dump/v6.json+v6.{mw,col,pres,ch} pres first-present frame | enter start frame, fresh v6 | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `leaders.json.items[2].enter.frames` | dump/keys-v6.json same channels | enter duration frames (fade length) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `leaders.json.more_items` | dump/dump-v6.json objects[] Leader*\|Tether*\|*line census + dump/extras-v6.json tethers{} (every annotation object, missing Tether.A/B named) | EXPAND: append each remaining annotation as a full leader record to items (same fields as items[0..2]); inventory canoe/kayak tethers pre-retime f1700-1989 -> fresh frames; census set-equal, none dropped | leader_rig validate_leader_spec per record; census count reconciles; check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `leaders.json.print.world_size` | DERIVED: 256x144 px at hold frame -> world W x H from depth/focal (camera.json.data lens/sensor + print depth from dump/v6.json+v6.{mw,col,pres,ch} mw) | W = 256/1280 * frame width at print depth; H likewise; print is world object, never lens-pinned (P5c/print-world) | roundtrip compare vs v6 eval dump (judged, never exempted); contact sheet |
| `leaders.json.print.hold_frame` | dump/keys-v6.json print object channels + dump/v6.json+v6.{mw,col,pres,ch} pres/mw settled span | frame where print is at hold size/pose | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
### look.json

| spec path | source | transform | proof |
|---|---|---|---|
| `look.json.params` | dump/keys-v6.json material node-tree actions (owner map via dump/dump-v6.json materials[].nodes.anim) + dump/v6.json+v6.{mw,col,pres,ch} ch look channels (--look auto discovery) | highlight/dim/tint/pulse channels (EARLIER/RECENT tint, SIZE pulses, pulse on both) in Unit 2 look schema | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned; roundtrip compare vs v6 eval dump (judged, never exempted) |
### render.json

| spec path | source | transform | proof |
|---|---|---|---|
| `render.json.name` | dump/dump-v6.json scene.name | copy (strips.json calls it 03 • Plane and direction; dump wins) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `render.json.frame_end` | dump/dump-v6.json frames[1] / scene frame_end | must be 4084; if not, STOP: clean bed + chunk map + acceptance all keyed to 4084 | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `render.json.v6_view_layers` | dump/dump-v6.json scene.view_layers | copy [[name,use],...] (record of divergent v6 setup) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `render.json.v6_compositor` | dump/dump-v6.json scene.compositor (use_nodes) | copy boolean (divergent fast compositor, replaced by kit) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `render.json.camera` | dump/dump-v6.json scene.camera | copy name; equals camera.json.object | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `render.json.world` | dump/dump-v6.json world {name,color,use_nodes} | copy dict | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `render.json.markers` | dump/dump-v6.json scene.markers | copy [[name,frame,camera],...] | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `render.json.v6_cycles` | dump/dump-v6.json scene.cycles | copy dict, record only (GEN uses kit preset) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `render.json.scene_props.lead_frames` | dump/dump-v6.json scene.custom_props | copy lead_frames value if present; absent -> declared absent, not invented | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `render.json.scene_props.preceding frames` | DERIVED arithmetic: Unit 1 1356 + Unit 2 2748 = 4104 | confirm against joined Units 1-2 deliverable frame count | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
### sets.json

| spec path | source | transform | proof |
|---|---|---|---|
| `sets.json.groups.rigged_assets.dictionary` | dump/v6.json+v6.{mw,col,pres,ch} pres dictionary any frame (same evidence as dictionary_rig.present) | visible -> copy unit2 sets.json dictionary block; else omit key entirely | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `sets.json.groups.rigid_movers` | dump/v6.json+v6.{mw,col,pres,ch} mw sign/tray translation over 1..4084 | do sign/tray move? rest pose = Unit 2 last frame; movers listed with spans or empty | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `sets.json.tray.top_z` | GEOMETRY GAP: evaluated tray top needs mesh bbox; SDNA parse of v6 .blend (extract_spec.py sdna_objects precedent)/kit blend_census tray mesh max z x dump/v6.json+v6.{mw,col,pres,ch} mw tray matrix, sampled under history axis AND under boats | top z at both footprints; if planes differ, declare both (audit 0.086 no-dip is pre-retime, re-measure) | arrow_seat seat check both footprints; check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `sets.json.grid.instance.origin` | dump/dump-v6.json grid object world_loc + dump/v6.json+v6.{mw,col,pres,ch} mw | world origin XYZ (audit hub 0.000, verify) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `sets.json.grid.instance.size` | dump/dump-v6.json grid object scale + dump/v6.json+v6.{mw,col,pres,ch} mw column lengths | world size of master grid instance | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `sets.json.grid.instance.appear` | dump/keys-v6.json grid object alpha/scale/hide channels + dump/v6.json+v6.{mw,col,pres,ch} pres | appear frame(s), fresh v6 | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `sets.json.grid.instance.leave` | dump/keys-v6.json grid channels + dump/v6.json+v6.{mw,col,pres,ch} pres | leave frame(s) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `sets.json.grid.instance.pulses` | dump/keys-v6.json grid pulse channels + locked transcript words at those frames | pulse spans + spoken word per pulse (per-grid timing, Hadi grid concept) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
### sound.json

| spec path | source | transform | proof |
|---|---|---|---|
| `sound.json.mix.frames` | dump/dump-v6.json frames[1] | frame_end; MUST equal clean bed 4084 (6,534,400 samples); mismatch -> rebuild bed via clean-music/build_units.py 3, never trim/pad | audio disposition + bed length equality in check_skeleton |
| `sound.json.mix.takes` | dump/dump-v6.json sequencer[] SOUND strips (name,start,end,src) — v6 strips post-retime; strips.json is pre-retime, provenance only | takes B021..B036 + B035.1 start frames from sequencer; src files in unit1-final/work/snd/03/ | kit/audio build proof; word-sync vs transcript |
| `sound.json.mix.gain` | dump/dump-v6.json sequencer[] music strip volume | copy; expect 1.0 (bed built at final level); !=1.0 is a finding, not a silent fill | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `sound.json.mix.end_fade` | SOURCE GAP: dump sequencer has no fade fields (name/type/channel/start/end/src/packed/volume only); SDNA parse of v6 .blend (extract_spec.py sdna_objects precedent) sequencer strip fade_in/fade_out, or add fields to dump_build.py before dump session | end fade frames + inclusive/exclusive shape (SPEC-SKELETON-4 flag) | audio disposition; joined-audio click/loudness check |
| `sound.json.mix.shutter[0][1]` | dump/v6.json+v6.{mw,col,pres,ch} pres/mw B033 flash/print first frame + dump/keys-v6.json flash channels | sample offset = (flash start frame - 1) x 1600 + 4843 (clean-music/PLAN.md relation); own effect strip, never in bed | audio proof; shutter audible at flash frame in draft |
### u3-hide-render.json

| spec path | source | transform | proof |
|---|---|---|---|
| `u3-hide-render.json.objects` | dump/v6.json+v6.{mw,col,pres,ch} pres + mw world scale per object per frame | presence runs where pres==1 AND world scale > 1e-3 (U2 precedent); per-object run list | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned; roundtrip compare vs v6 eval dump (judged, never exempted) |
| `u3-hide-render.json.always_visible` | DERIVED from objects runs above | objects present all 4084 frames | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `u3-hide-render.json.always_hidden` | DERIVED from objects runs above | objects present 0 frames (deletion candidates, cross-check assets classification) | check_skeleton.py: marker gone, TSV row deleted, consumer literal pinned |
| `u3-hide-render.json.intended_diff_frames` | LATER: roundtrip compare | frames where GEN intentionally differs (from intended-differences spans, measured) | roundtrip compare vs v6 eval dump (judged, never exempted) |

## Notes from REV-U3-READKEYS-UNCOMPRESSED (Dec 25, 2026 18:50, right way)
- keys-v6.json `object_action` covers objects only; 138 actions belong to material nodes/compositor: take their owners from dump/dump-v6.json (map verified complete).
- v6 has no hide/visibility curves: rows citing "hide channels" take visibility from eval presence (`pres`), not keys.
- Drivers, NLA, curve modifiers not read (none recorded in either source); the roundtrip compare is the catch.
- Only 185 objects are animated (the "1,626 animated objects" summary counts all objects).
