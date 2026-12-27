# U6-AXIS-DASH — Unit 6 axis dashes as GN screen dashes (MF13)

Reference: 60 baked pieces replaced, drawn 60 / 60 in C1 (proof.log).
Replacement: 3 GN screen-dash lines (`SZ Screen Dash`, FA-J32), declared in
`unit6-build/spec-pending/u6-axis-dash-fill.json` under `axis_dashes`, the shape
`kit/arrow_layer.plan_axis_dashes` consumes; merge into `spec/arrows.json` at
U6-GEN-C1 (tip_arrows shaft_d still TODO owner U5-ARROW-3D, so arrows.json
cannot merge yet). Not ink dashes: `kit/ink_dash.py` is object-space ink for
printed surfaces; these are 3D computer-space lines.

Per-axis dash/gap/width from the dump (extract.log): axis-0 dash 21.34 gap
17.46 width_px 1.552; axis-1 dash 3.64 gap 2.98 width_px 1.566 (foreshortened,
pointing near the camera axis — a uniform dash size would change the look);
axis-2 dash 21.01 gap 17.19 width_px 1.551. Builder radius driver floors width
at 1.5 px. Drawn GEN runs [[340, 699]], [[349, 699]], [[359, 699]].

Proof (proof.log, dashmath mirror): interior dash/gap worst_dev 0.011 /
0.015 / 0.008 at reference frames; worst_gap 17.64 / 3.02 / 17.31, all under
the 2x gap limit; nearer camera arc_px 776.2 -> 1552.3 with dash count
20 -> 34 (axis-0) and 22 -> 63 (axis-1), sizes constant; alpha worst err
0.0083. Hostile shapes refused by name in proof.log. Dry run overlay and live
spec PASS (dryrun-overlay.log, dryrun-live.log); arrow layer tests PASS
176/176 (test_arrow_layer.log).

Commands (cwd PROJ):
- `python3 work/u6-axis-dash/extract_axis_dash.py` (extract.log)
- `python3 work/u6-axis-dash/proof_axis_dash.py` (proof.log)
- `python3 kit/test_arrow_layer.py` (test_arrow_layer.log)
- `python3 kit/dryrun_build.py unit6-build/spec --range 1-702` (dryrun-live.log)

Blender proof owed (owner U6-GEN-C1, after U4 C1 build, Ravi slot order): GN
evaluation island count vs dashmath, radius driver width, alpha/hide keys in
the GEN-C1 session. No Blender session in this job. Intended difference
declared in spec/intended-differences.json (MF13).
