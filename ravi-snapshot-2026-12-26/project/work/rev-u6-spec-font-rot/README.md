# REV-U6-SPEC-FONT-ROT — verdict: right way

Reviewed U6-SPEC-FONT-ROT vs CRUDE-C1-FAULTS fault 3 / MF10. No must-fix.
Critical list covered on the real product (live spec + v5g dump), rerun under
cpulock --job REV-U6-SPEC-FONT-ROT (rerun.log, probe.log, plants-unseen.log):

- Census/classification: independent dump census (probe.py) FONT drawn GEN
  1-1319 = 42, set-equal to facing census; 6 FONT not drawn in scope named.
  Bimodal as claimed: 31 engraved rot_change >=10.4483 deg, 11 labels 0.0,
  threshold 1.0 deg in the empty gap; extract classifies by rotation relative
  to camera (quat_mul cam^-1), so a later camera move the labels face through
  does not reclassify them. Later-scope FONT owner U6-SPEC-FILL-C2 (running).
- Engraved restore: backup->live anim channels added 124, removed 0, changed
  0, all rotation_quaternion, 31 owners; static unchanged. Check rerun PASS,
  keys 1011, worst drawn-frame rotation error 0.005991 deg (tol 0.05).
  Sparse refit, not per-frame baked. Plants drop-engraved / label-keyed /
  facing-missing each FAIL by name, rc=1.
- Labels/facing: 11 labels, no baked rotation channels (path census over
  FONT owners: color 168, location 126, scale 126, rotation_quaternion 124;
  rotation paths outside rotation_quaternion: none, count 0). Facing declared
  spec-pending/u6-facing.json, Damped Track TRACK_Z rotation-only per MF10 /
  fault 3b, NOT loaded; kit route owner KIT-TEXT-FACING (scheduled, depends
  on U6-SPEC-FONT-ROT). Engraved FONT get no constraint.
- Cam-rig preserved: live spec/camera.json sha256 1020152b... equals the
  pre-merge hash in work/u6-spec-font-rot/backup.sha256; merge wrote anim +
  facing only. Layout identical (diff.log).
- Dry run rerun: kit/dryrun_build.py unit6-build/spec --range 1-702 PASS,
  L4_anim ok. Story order/world-space: no new visible element, first-drawn
  frames unchanged, engraved world rotation restored from dump, labels
  world-placed with rotation-only facing declared.

## ARCHIVE (no must-fix; a/b/c absent on live data, dispositions in review-archive.jsonl)

1. check_font_rot.py census is self-referential (reads census from the facing
   file, prints unjudged 0 hardcoded): my unseen plant deleting the Voyage
   census+facing rows on copies PASSes (plants-unseen.log). Archive because
   live census is independently set-equal 42 (probe.py + builder census.py),
   no automated consumer runs this check (grep kit/spec: none), and
   compare_u6 vs dump is the downstream net. Lesson: worker_build rule 5 /
   set-equality-both-ways line — a completeness check censuses its source
   (dump FONT drawn in scope), never the file under test.
2. Unseen spellings pass the check: label rotation_euler channel and NaN
   engraved key value both PASS on copies. Archive: live rotation-path census
   outside rotation_quaternion = 0, layout rot_mode QUATERNION (euler unused
   by Blender in that mode), kit preflight finite-value gate
   (preflight_build.py:1102) refuses NaN keys at admission. Dropped.
3. Facing method delta unquantified in the declaration: reference labels are
   exactly screen-parallel (R_label = R_camera, X/Z axes equal at first
   drawn, probe.log), while Damped Track TRACK_Z points +Z at the camera
   position, deviating 4.237-21.429 deg at first drawn (max over drawn
   16.027-25.007 deg in census.log). MF10/fault 3b prescribe Damped Track, so
   the declaration follows its prescription; the delta is an intended-
   difference/picture call for KIT-TEXT-FACING's Blender proof + compare,
   not a defect in this job. Disposition: job KIT-TEXT-FACING. (Also stale
   _status wording 'C1-complete' in u6-facing.json; scope_gen [1,1319] is
   correct — dropped with this item.)
