# REV-U4-SCENE-DATA-AUDIT (Dec 26, 2026)

Verdict: **right way** — no must-fix. Evidence: `census.py` /
`census.log` beside this file (independent re-derivation from the
Unit 4 dump and locked Unit 3 source, unseen plants, scratch rerun).

## Critical list covered

- Known-bad and live reruns from a scratch copy: stdout diff-empty
  against `run.log`, second run identical, `scene-fields.csv`
  byte-identical, `--known-bad` stdout diff-empty against
  `known-bad.log` (58 plants bad 0). Plants cover NaN/inf/bool/string
  fps NONFINITE, off-contract fps and wrong frame end FAIL-CONTRACT,
  missing fps ABSENT-UNRECORDED never clean, frame end before start
  FAIL-FRAME-RANGE, missing camera, duplicate/out-of-order/
  out-of-range markers, layer use-as-int, frame-change handler,
  unknown/unhashable field, and absent-field values (frame_step,
  fps_base, unit_system IMPERIAL/METRICS/Metric/trailing-space,
  scale_length, gravity, simplify, scene_count) — all through
  classify()+judge() together.
- Census re-derived independently: u4 source 36 judged 24
  named_unjudged 12 difference 0, verdicts ABSENT-UNRECORDED 12
  PASS 20 PASS-OWNED-ELSEWHERE 4; scene_keys 22, frames [1, 1962],
  fps 30, camera the one CAMERA object, markers 13 B036 f1 to
  B048 f1842, view_layers ViewLayer and Under the prints both use
  true, handlers load_post 1 and every frame/render list 0. CSV
  36 rows, same verdict counts.
- Reference locked Unit 3 source, same judge: source 34 judged 22
  named_unjudged 12 difference 0, PASS 20, owned-elsewhere 2,
  markers 17, frames [1, 4084], fps 30, ViewLayer use false beside
  two true layers — the switched-off-layer shape is real and named.
- Absent 12 measured, not stubbed: every absent name has 0 hits in
  the whole dump-v3 text, none present in scene or top level, and
  the extractor source (`unit1-inventory/inv_method/dump_build.py`)
  mentions none of them while recording frame_start/frame_end/fps/
  markers/view_layers. geom/sdna/extras agree frames and fps;
  geom and sdna record frame_current 1957 (run.log), so the saved
  frame is named state GEN must not depend on.
- Synonym census: synonym_keys 17 count_outside 13, the outside
  names are object custom props, fcurve stats, handler keys and the
  unit prop by path; no second scene record hides outside the rows.
- Decisions (1)–(5) verified in the U4-GEN-INPUTS task text; its
  depends_on includes U4-SCENE-DATA-AUDIT.
- Unseen plants (reviewer's, not the builder's): field spellings
  fpsBase, frame-step, unitSystem, FPS UNKNOWN-FIELD; unit_system
  metric UNKNOWN-UNIT-SYSTEM, NONE FAIL-CONTRACT; gravity -9.8
  FAIL-CONTRACT, gravity tuple NONFINITE; fps_base 1001/1000
  FAIL-CONTRACT; engine cycles lowercase FAIL-CONTRACT; short res,
  blank name, layer without use NONFINITE; render_pre handler
  FAIL-HANDLER-PRESENT; equal-frame markers FAIL-MARKER-ORDER.
- Method research: Blender Python API Scene (frame_start/end/step,
  frame_current, frame_preview_start/end, gravity default
  (0,0,-9.81), unit_settings) and RenderSettings (fps int,
  fps_base float, use_simplify) —
  https://docs.blender.org/api/4.0/bpy.types.Scene.html and
  https://docs.blender.org/api/master/bpy.types.RenderSettings.html .
  The claimed field names and contract values match the RNA; real
  frame rate is fps/fps_base, so declaring both is the right shape.

## Archive (2 rows, lesson folded into worker_research same hour)

1. absent_value_judge PASSes frame_current 0/-5 (preview bounds
   likewise unbounded) — live saved frame_current 1957, consumer
   decision 5 declares the saved frame and the build never depends
   on it. repeat_key `audit judge: printed dimension never judged`.
2. Other unrecorded Scene/Render/Unit fields (use_gravity,
   frame_map_old/new, length_unit, simplify child settings) absent
   from the dump and unnamed in the limit — consumer decision 1
   declares every scene field explicitly with built-scene read-back.
   repeat_key `audit named limit: unrecorded fields unnamed`.

Named limits accepted on builder evidence: absent 12 invisible in
the dump (plants judge values, GEN read-back proves); scene_count
and active layer unrecorded; owned-elsewhere rows shape only;
custom prop values are dump strings, only the unit prop judged.
Pre-existing SKILL GAP lines still print (printed-dimension,
unrecorded-fields-unnamed, judge-states-unjudged, unseen-spelling
since baseline), owned elsewhere.

Read-only throughout: no Blender, spec, pins or delivery touched.
