# REV-U4-RENDER-SETTINGS-AUDIT — verdict: right way (Dec 26, 2026)

No must-fix. Evidence beside this file: census.py/census.log,
known-bad-rerun.log, run-rerun.log, settings.csv (scratch copy).

## Critical list covered
- Known-bad + audit re-run from a scratch copy diff-empty against builder
  logs and settings.csv: census source 62 = judged 28 + named unjudged 34,
  PASS 26 FAIL 1 NAMED 1; plants 22 refs 3 wrong 0.
- Contract checked against live kit/render_preset.py PRESET: every preset
  value matches the audit CONTRACT (CYCLES CPU samples 3 denoise/adaptive
  off bounces 0 transparent 5 1280x720 100% fps 30 filter 1.5 Standard
  motion-blur off DOF off lens 35); extra contract rows (look None,
  exposure 0, gamma 1, film not transparent, persistent, sequencer off)
  match the task contract and locked dumps.
- References re-derived: U1-GEN/U2-FIX1/U3-src judged 25 each, FAIL 0
  (render_post keys absent in ref dumps; NAMED compositor False U1,
  light_tree all three) — named, not hidden.
- Findings spot-re-derived from dump-v3: camera DOF on, aperture keys 5
  span f1-1893 min 0.64 max 64.0, focus 4.0-6.1; Mix Fac 0.0, compositor
  fcurves empty, links ViewLayer->Mix.1 / Under the prints->Mix.2, so the
  second layer contributes nothing; light_tree False vs U1 GEN True.
- Decisions (1)-(4) verified in U4-GEN-INPUTS task text; depends_on
  includes U4-RENDER-SETTINGS-AUDIT.
- Unseen-spelling census (census.log): live leaves 57, judged 28,
  count_outside 29 all named unjudged; plants scene/render/engine,
  camera/lens_mm, scene/view_settings/view_transform land named unjudged
  (never judged, never dropped), use_denoising/colour_management
  near-miss named.

## Archive (3 rows, lesson folded into worker_research same hour)
1. Decision (1) says GEN "proves with render_preset.check", but check()
   covers only engine/samples/resolution/percent/fps/filter/view/motion
   blur/denoise/DOF, and apply() never sets lens/look/exposure/gamma/
   film_transparent/sequencer/light_tree (lens_mm sits in PRESET unused).
   Archive because apply() sets device/bounces/adaptive/transparent/
   persistent/threads outright and build_unit L0/camera set look/exposure/
   gamma/film_transparent/lens/sensor from spec, whose fill reads this
   audit's values; light_tree and absent keys have their own decisions.
   No consumer decision changes.
2. Census universe wording: rows_from selects 6 camera-data keys, omitting
   anim/kind/lib/name/users (census.log), so "camera data leaves" overstates
   the 62-row universe. Archive: omitted keys are identity/animation
   (DOF anim printed and judged in finding 2), no setting key live is
   unjudged, consumer counts match the rows as defined.
3. judge() passes int 0/1 for bool contract rows (camera/dof=0,
   persistent=1 PASS plants) and synonym paths land named, not near-miss.
   Archive: live dump booleans are proper bools, synonym leaves are named
   in the census either way; no verdict or decision changes.

Named limits accepted on builder evidence: dump-absent keys (threads,
pixel_filter_type, display device, output, draft profile) named for GEN
to set/prove; U3 GEN eval dump stores no scene settings so the locked
reference is U1 GEN/U2/U3-source; material/shader look out of scope;
compositor drivers/NLA not recorded in the dump (fcurves empty is the
recorded animation evidence for the dead-layer finding, and decision (2)
lets GEN declare/prove an animated Fac instead of dropping).
