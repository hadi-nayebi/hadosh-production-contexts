# U4-SCENE-DATA-AUDIT (Dec 26, 2026)

Read-only census of scene-level fields in the Unit 4 dump
(`unit4-build/dump/dump-v3.json`) against the locked Unit 3 source
(`unit3-build/dump/dump-v9.json`), same classify()+judge() both.
Universe: one row per claimed field — every top-level `scene` key plus
`frames` and `blender` (recorded), plus the task-named Blender scene
fields the extractor never records (absent). Evidence: `audit.py`,
`scene-fields.csv`, `known-bad.log`, `run.log`, `rerun.log`
(re-run diff-empty). Extractor verified in source
(`unit1-inventory/inv_method/dump_build.py`): it records
`frames=[frame_start, frame_end]`, `fps`, camera, markers and
view_layers, and never frame_step, fps_base, unit settings, gravity,
simplify, preview range, scene count or the active view layer, so
absent below is measured, not stubbed.

## Known-bad first (`known-bad.log`, PASS)

KNOWN-BAD PASS plants 58 bad 0, through classify()+judge() together:
NaN, inf, bool and string fps NONFINITE; fps off contract
FAIL-CONTRACT; missing fps ABSENT-UNRECORDED, never clean; frame end
before start FAIL-FRAME-RANGE; wrong frame end FAIL-CONTRACT;
fractional and string frames NONFINITE; missing camera
FAIL-CAMERA-MISSING; duplicate, out-of-order and out-of-range markers
FAIL-MARKER-DUPLICATE, FAIL-MARKER-ORDER, FAIL-MARKER-RANGE; view
layer use as int NONFINITE, duplicate layer FAIL-LAYER-DUPLICATE,
empty layer list NONFINITE; a frame-change handler
FAIL-HANDLER-PRESENT; wrong unit custom prop FAIL-UNIT-PROP; animated
scene FAIL-SCENE-ANIMATED; unknown and unhashable field names
UNKNOWN-FIELD. Absent-field values (the shape the GEN read-back must
judge): frame_step other than the contract value FAIL-CONTRACT,
string frame_step NONFINITE; fps_base zero FAIL-CONTRACT, NaN
NONFINITE; unit_system IMPERIAL FAIL-CONTRACT, and METRICS, Metric
and trailing-space spellings UNKNOWN-UNIT-SYSTEM; scale_length zero
FAIL-CONTRACT, inf NONFINITE; NaN gravity and string gravity
NONFINITE; simplify on FAIL-CONTRACT, simplify as int NONFINITE;
scene_count other than single FAIL-CONTRACT, string NONFINITE.
Reference locked Unit 3 source through the same judge:
reference_u3_source source 34 judged 22 named_unjudged 12
difference 0, verdicts ABSENT-UNRECORDED 12 PASS 20
PASS-OWNED-ELSEWHERE 2; reference markers 17, frames [1, 4084],
fps 30. Its view_layers record ViewLayer use false beside Paper
profile and Solid hull use true, so a layer switched off in the
source is a real shape GEN must declare, not assume away.

## Unit 4 result (`run.log`, `scene-fields.csv` 36 rows)

- Census: u4 source 36 judged 24 named_unjudged 12 difference 0;
  verdicts ABSENT-UNRECORDED 12 PASS 20 PASS-OWNED-ELSEWHERE 4.
  recorded_fields 24 absent_fields 12. The absent names:
  frame_step, frame_current, fps_base, unit_system, scale_length,
  gravity, use_simplify, scene_count, active_view_layer,
  use_preview_range, frame_preview_start, frame_preview_end.
- Recorded contract holds: frames [1, 1962] frame_count 1962 fps 30
  duration_s 65.4; scene_name and camera recorded, camera_objects 1
  and the named camera is that object; anim null; handlers only
  load_post, every frame/render handler list empty.
- Markers: markers 13, first B036 at frame 1, last B048 at frame
  1842, marker_cameras 0, monotonic and in range.
- View layers: ViewLayer and Under the prints, layers_use_true 2.
  Both layers are switched on in the source even though the
  compositor audit found the second layer weighted to nothing, so
  dropping it is a declared compositor decision, never silent.
- Custom props: unit_prop 4, preceding_frames 8217, lead_frames 26,
  plus retime and c8_key_pull_done keys; the cycles prop value is a
  dump string artifact, not scene state to carry.
- Extractor agreement: geom and sdna both frame_start 1 frame_end
  1962 fps 30 agree 1, and extras agree 1. Both geom and sdna record
  frame_current 1957: the source was saved near the end, not at
  frame 1, so nothing in GEN may depend on the saved current frame.
- Synonym census: synonym_keys 17 count_outside 13. The outside
  names (arrival_frame, contact_frames, exit_step, gravity_per_frame,
  in_scene, launch_frame, lead_frames, max_consec_frame_keys,
  preceding frames, projection_frame, unit, frame_change_pre,
  frame_change_post) are object custom props, fcurve stats, handler
  keys and the unit prop, verified by path; none is a second scene
  record hiding outside the judged rows.
- PASS-OWNED-ELSEWHERE 4 rows (cycles, compositor_nodes,
  render_post, view_layer_collections) are judged here for recorded
  shape only; their values belong to the render-settings, compositor,
  sequencer and collection-visibility audits named in the CSV owner
  column.

## Decisions written into U4-GEN-INPUTS

1. GEN declares every scene field explicitly and the check reads
   them back from the built scene: frames 1 to 1962, fps 30,
   frame_step and fps_base at contract, unit_system METRIC with
   scale_length at contract, gravity declared, simplify off,
   preview range off, a single scene, and the active view layer
   named. The dump records none of the absent 12, so a missing key
   in the read-back refuses by name (ABSENT-UNRECORDED), never
   defaults clean; NONFINITE, FAIL-CONTRACT, FAIL-FRAME-RANGE and
   UNKNOWN-UNIT-SYSTEM all refuse.
2. Markers carry declared or regenerate from the beat list: 13
   markers B036 to B048, monotonic, in range, marker_cameras 0;
   any marker camera is declared per marker.
3. View layers declare by name with use and active layer: ViewLayer
   and Under the prints both use true in the source; dropping or
   switching off a layer (the locked Unit 3 source has one off) is
   declared, tied to the compositor decision.
4. Handlers: only load_post in the source; GEN declares zero
   frame/render handlers. Custom props unit, preceding frames,
   lead_frames and retime carry declared or drop by name; the cycles
   prop string never carries.
5. Saved frame_current 1957 is not state: GEN declares its saved
   current frame and the build never depends on it.

## Named limits

- The absent 12 fields are invisible in the dump: a non-contract
  frame_step, fps_base, unit system, scale, gravity, simplify or
  preview range in the source would not show here. Plants judge the
  values; only the GEN built-scene read-back can prove them.
- scene_count and active_view_layer are unrecorded; the single
  scene dict and the layer list are all the dump proves.
- Owned-elsewhere rows judge recorded shape only, not values.
- custom_props values are strings in the dump; only the unit prop
  is judged against the unit, the rest are named for declaration.
