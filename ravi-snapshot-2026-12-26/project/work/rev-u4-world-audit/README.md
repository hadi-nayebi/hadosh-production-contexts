# REV-U4-WORLD-AUDIT (Dec 26, 2026)

Verdict: **right way** — no must-fix. Evidence: census.py/census.log,
known-bad-rerun.log, run-rerun.log beside this file.

## Critical list covered
- Known-bad and live re-runs from a scratch copy diff-empty, settings.csv
  byte-identical: NaN/inf/string/bool strength NONFINITE, strength drift
  FAIL-VALUE, muted node FAIL-MUTED-NODE, Filmic/AgX/lowercase/trailing-space
  transform FAIL-UNKNOWN-TRANSFORM, exposure/gamma drift FAIL-EXPOSURE-DRIFT,
  look/film/colour/nodes-on/linked FAIL by name, synonym keys NEAR-MISS — all
  through classify()+judge(). References U1-GEN/U2/U3-src rows 21 fail 0 each,
  their absent render_post named unjudged, never PASS.
- Census re-derived independently from dump-v3: world exactly
  name/lib/use_nodes/color/nodes/anim (Atelier/local/False/[0,0,0]/None/None),
  scene view Standard, look None, exposure 0.0, gamma 1.0, film opaque,
  render_post exactly use_compositing True/use_sequencer False/
  use_single_layer False; rows 21, PASS 17, NAMED-UNJUDGED 4, count_outside 0.
  Locked references identical world/colour; render_preset.py apply/check
  covers view_transform only (grep), so spec-proven wording is exact.
- Decisions (1)–(4) verified in U4-GEN-INPUTS task text; depends_on
  includes U4-WORLD-AUDIT.
- Unseen-spelling census: top-level scene/world synonym keys outside the
  claimed set count_outside 0; recursive walk finds one extra path,
  scene.cycles.transparent (transparent bounces 5, identical in U4 and all
  three locked refs, render-settings scope). Reviewer plants the builder did
  not contain: scene.display_device and bare view_transform and
  world.color.3 NEAR-MISS, look 'none'/None FAIL-VALUE/NONFINITE, exposure
  list NONFINITE, nodes []/anim {} FAIL-VALUE, gamma -1 FAIL-EXPOSURE-DRIFT,
  mute 0 NONFINITE, transform list NONFINITE, sequencer 0 NONFINITE.

## Archive
2 rows, lesson folded into worker_research same hour:
(1) census universe is fixed rows + top-level synonym census: an extra
nested leaf (world strength leaf, 4th colour channel, extra render_post key)
passes unnamed, and ABSENT keys verdict NAMED-UNJUDGED even when a value is
present (display_device sRGB plant); live world/render_post keys exact,
colour len 3, consumer declares the exact set and build-reads display/
sequencer space, so a/b/c absent live.
(2) judge() raises TypeError on unhashable/non-string key instead of
refusing by name; live keys are JSON strings, crash fail-closed.
Named limits accepted on builder evidence (world node mute/strength plants
only, live nodes None, decision 2 reads built scene; display/sequencer
space in no dump; reference render_post absent).
