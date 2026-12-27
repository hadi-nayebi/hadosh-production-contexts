# REV-U6-CAM-RIG-C34 review

Verdict: **right way**. MUST-FIX: none. ARCHIVE: none new (the named
spec_eval-domain limit already has owner KIT-REMAP-EVAL-DOMAIN, scheduled;
accepted on builder evidence, not re-archived).

## Rerun (cpulock --job REV-U6-CAM-RIG-C34)
- from PROJ `python3 unit6-build/check_cam_rig_u6.py` rc 0, identical to
  builder log: angle_min_intended_deg 25.0, theta_last_nonzero_gen 1391,
  worst_projected_err_px 0.0416 at f780 (<= 0.05), hold drift 4.97e-16,
  rail 479 / dolly 158 / remap 52, plants PASS (on-axis, dolly creep,
  frozen-after-1319, sparse gap, TODO rig). Log check-rerun.log.
- from PROJ `python3 unit6-build/compare_u6.py --selftest` rc 0: mf9 scope
  [1, 2323], rig-vs-intended worst 9.427e-05 < cam_tol 0.0001, 23 plants,
  selftest PASS. Log compare-rerun.log.

## Critical list
- MF9 angle: independently recomputed intended angle min 25.00002 deg at
  GEN 1, >= 25 every frame 1-2323 (probe-continuity.log). Theta -25 exactly
  through C1+C2, decays only in C3 move, 0 from GEN 1392.
- Continuity probe: theta jumps -4.75 -> 0 at GEN 1392 and intended pos
  step 0.0998 there. Traced to the reference itself: retime cut removes
  src 1395-1447 (53f silence after "houseboat."), GEN 1392 = src 1448,
  reference pos step 0.1090, ang_ref 40.5 -> 87.9 deg. Intended step is
  smaller than the reference jump it inherits; rig reproduces it within
  the 0.0416px worst error. Not a defect (probe-jump1392.log).
- Holds: intended hold max step 0.0; check hold drift 4.97e-16.
- C1+C2 preserved: fit proof c1c2_matrix_diff_vs_before 7.803805601724889e-09;
  rig start identical to before-copy, non-rig camera fields data/job/layer/
  object/reference_path identical (only _status/proof/rig changed).
- Merge scope: fit main_full touches only camera rig/_status/proof, the
  camera intended entry span/reason, must_fix MF9, and the TODO row. The
  other intended-differences changes vs the before-copy (29 removed /
  31 added, lights/glow) are a parallel job's, preserved by the merge
  reading the live file; not this builder's edit.
- Intended declaration: camera entry span_gen [1, 2323] kind intended;
  TODO-FILL.tsv has no camera rig row. Dry runs 1320-1835 and 1836-2323
  PASS in builder logs (L6_camera/L6b_rigs ok).
- Named limit: spec_eval-domain worst 2.6002px at f1406 reported, not
  gated; Blender percent-domain proof is the rig proof; owner
  KIT-REMAP-EVAL-DOMAIN scheduled. GEN C3 verify needs that owner first.
- Spelling/shape: live intended kinds census {removed_v6/must_not_draw_gen
  145, intended 20, gen_only 9, must_not_draw_gen 2}, 0 outside compare
  vocabulary. Unseen plant kind 'gen-only' (builder planted not_gen_only
  and 'gen_only ') refused by name rc 2 (probe-unseen-kind.log).
