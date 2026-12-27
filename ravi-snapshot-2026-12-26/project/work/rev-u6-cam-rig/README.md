# REV-U6-CAM-RIG — verdict: right way

Reviewed U6-CAM-RIG: `unit6-build/fit_cam_rig_u6.py`,
`unit6-build/check_cam_rig_u6.py`, merged `unit6-build/spec/camera.json`
rig (GEN 1-1319), MF9 entry in `spec/intended-differences.json`.
Critical list: camera-rig checks (section_zero_unit_upgrade) + worker_review.

## Rerun (cpulock --job REV-U6-CAM-RIG, from PROJ)
- `python3 unit6-build/check_cam_rig_u6.py` PASS rc0: angle 0.0001 -> 25.0
  deg, worst_projected_err_px 0.0416 @f780 (<=0.05), hold drift 0.0,
  102 subject points, 16 dolly keys; plants PASS (on-axis, dolly-creep,
  dolly-late, sparse-gap, TODO rig all fail by name).
- `python3 kit/dryrun_build.py unit6-build/spec --range 1-702` PASS,
  L6_camera ok, L6b_rigs ok.
- Fit NOT rerun: without --merge it recreates spec-pending/camera-rig-fill.json,
  which check_cam_rig_u6.py then prefers over the merged spec. Pending fill
  is absent now (only arrows/axis-dash fills), so check judged the merged rig.

## Independent probe (work/rev-u6-cam-rig/probe.py)
- mf9 pivot_tip == dump Mean head f1 (diff 0.0), hub == spec-hub-fill
  Hub | local (diff 0.0); tip static f1->1319 (2.7e-7).
- Un-rotated rig start/end == reference_path held framings (3e-10/5e-10);
  reference_path f1 == dump camera f1 exactly; holds constant (max dev
  1.8e-5 sampled, the reference's own micro-motion the rig correctly drops).
- Rig matrix: tip projects (640,360) exact at f1/758/787/1319, angle 25.0
  both holds, camera-tip distance preserved per hold (0.196359 / 0.143795),
  hub (640,-118.7) hold1, (640,-142.3) hold2 — declared cost, above frame.
- Full-matrix hold drift 0.0 both holds (not position only).
- Framing census recomputed with actual rig aim (look->target) instead of
  builder's aim=tip: identical bbox [163.9,1155.6,91.9,661.5], out 0/119243,
  min margin 58.5px (ymax Follow houseboat origin f790). Origins-only census
  as declared; margin beats reference 39.2px.
- Later chunks: todo named in rig.mf9 + camera _status; owner
  U6-CAM-RIG-C34 scheduled in register. Rig holds C2 framing past 1319.

## MUST-FIX
None. Rig is the Unit 5 pattern (Bezier rails, one dolly property, Track To),
sparse keys validate (incl. percent-scaled forms), MF9 >=25deg met exactly,
framing options measured, hub-off-top declared in rig.mf9 + intended entry.

## ARCHIVE (rows in review-archive.jsonl)
1. compare_u6.py still judges GEN camera vs reference camera (tol 1e-4);
   the MF9 intended entry says compare must judge against rig.mf9 path, but
   no code does. Fail-closed (false FAIL blocks draft, no wrong picture
   passes), so archive with job disposition U6-GEN-C1 (held; its task runs
   compare) — requirement must be appended to that task before it runs.
2. check_cam_rig_u6.py passes constraint/track typos and lens=50 (focal
   hardcoded 1244.44 = 35/36), crashes unnamed on mf9 deleted / NaN dolly /
   rail_resolution 0. Preflight _probe_L6 refuses the enum/rail plants by
   name (verified), crashes fail closed, live lens is 35. Dropped, flagged.
