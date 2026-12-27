# REV-KIT-TEXT-FACING review

Verdict: **right way**. No MUST-FIX. Build + review close; Blender proof
still owed at the next Unit 6 GEN session via `verify_facing` (named in
the build README, not claimed done), and the spec merge still owes:
add the 11 rotation intended-difference entries to the LIVE
intended-differences (never replace it with the overlay copy), consume
them in compare, clean the pending owner/status TODO text.

## Critical list covered

- Real product: `kit/asset_place.py` facing_plan/apply_facing/
  facing_problems, `kit/build_unit.py` L6e_facing (after L6d, before
  L6c) + verify_facing, dryrun layer + FakeConstraints, preflight
  `_probe_L6e` (same facing_plan oracle as builder), CI film entry
  text-facing. Claim matches build: one Damped Track TRACK_Z to shot
  camera on each declared label override, rotation only (location/
  scale keys untouched; verify_facing judges evaluated location/scale
  vs spec composition at COMP_TOL and +Z-to-camera angle <= 1e-3 rad).
- Live declaration: 11 census labels, 31 engraved excluded, census 42;
  labels FONT, parent None, uniform scale, no anim rotation channels,
  layout constraints empty (probe.log). Engraved never constrained:
  plan refuses census-engraved, census-label-omitted, duplicate,
  missing, non-FONT, wrong method/layer, unknown key, unhashable name,
  anim-rotation-also-keyed — all by name (test rerun PASS).
- Backward compat Units 1-5: no *-facing.json in unit1-5 (or live
  unit6) spec, L6e no-op, composition exclusion empty, verify census
  only trips on the new canonical constraint name.
- Reruns under cpulock --job REV-KIT-TEXT-FACING (cwd PROJ):
  `python3 kit/test_text_facing.py` PASS (test-rerun.log);
  `python3 kit/dryrun_build.py work/kit-text-facing/spec-overlay
  --range 1-702` PASS, L6e_facing ok (dryrun-overlay-rerun.log).
  Overlay layout/anim/assets/camera/look/render/sets/sound identical
  to live unit6 spec; only INDEX + intended-differences differ plus
  the added u6-facing.json.
- Rotation-vs-reference: declared intended (11 entries, channel
  rotation, kind intended, span first-drawn..1319), deviation
  4.237-21.429 deg first drawn, max 25.007 deg; no match claimed.
  verify_facing judges rotation vs camera direction only.
- Proof frames safe: label world scale never 0 at render quantiles
  (rest ~1.2e-4, grown ~4e-3), so the zero-scale assert cannot
  false-fire on the live spec; uniform scale keeps column lengths
  under constraint rotation.
- Nothing new in front of Blender/delivery: declaration is opt-in
  per unit; no Blender session taken.

## ARCHIVE (all dropped, rows in review-archive.jsonl)

1. facing_problems is name-only: extra/muted/influence-0 or
   differently-named Damped Track passes the census (probe.log).
   No live input: ref dump 501 objects / 0 constraints, layout 136 /
   0; apply_facing refuses any pre-existing Damped Track and creates
   influence-1 unmuted; verify_facing angle assert catches a muted
   declared constraint at proof frames. a/b/c absent.
2. facing_plan anim-rotation spelling: `delta_rotation_euler` and
   pose-bone rotation paths accepted (probe.log). Live census: anim
   rotation paths = rotation_quaternion x500 only, 0 outside the
   startswith-rotation set; labels delta None, parent None.
3. Case-variant declaration filename `U6-Facing.json` silently
   no-ops (probe.log). Live census: zero case-variant facing files
   in unit1-6 specs; merge copies the exact pending name.
4. Overlay intended-differences is stale vs live (31 vs 82 entries,
   63 live-only). Overlay is proof evidence; merge duty (add entries
   to live file, consume in compare) already named in build README
   and this job's register task.
