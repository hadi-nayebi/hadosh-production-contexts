# Kit hide plan states axis dashes (H205)

Root cause: axis dashes are built in L6c, after L4b_hide, because their GN
group reads the camera. A hide-spec row broke L4b carrier resolution, and
leaving them out made verify_hide judge the dashes undeclared (the U6
residual of exactly the axis dash lines).

Fix at source, narrow: `kit/build_unit.py` hide_plan states axis dashes
like leaders. Hidden runs are the complement of each item's drawn_runs
(the same runs build_axis_dashes keys hide_render from, validated by
arrow_layer.plan_axis_dashes), and the carriers are marked plan late.
L4b_hide skips late carriers and logs them; verify_hide runs after L6c
and judges them with no skip, refusing by name when a carrier has no
hide_render curve. `kit/check_expect.py` builder_resolution honours the
late list (built by their own layer, never resolved against a library
census at L4b) and refuses a malformed late list by name. Units without
axis dashes state nothing and are unchanged; no spec file changed, no
Blender slot taken.

Proof, from PROJ `python3 work/kit-hide-axis-dash/prove.py` (prove.log):
U6 keyed 336 carriers, late the axis dash lines with drawn windows
340-699, 349-699 and 359-699; hide_listing equals the recorded build
listing at every sample frame (280, 202, 185, 262, 226), residual 0.
L4b keyed 333 of 336 carriers and never resolved a late carrier.
verify_hide passes with the dashes judged; a shifted axis curve and a
missing axis curve each fail naming the carrier. U2 plan equals the
spec_eval plan with late empty (keyed 542); U3 late empty (keyed 837);
U5 states its 6 late axis dash lines, hidden until 3218. Hostile shapes
refuse by name: shifted drawn window breaks the listing, malformed
drawn_runs, and malformed late lists in builder_resolution.

Dry run, from PROJ `python3 kit/dryrun_build.py unit6-build/spec --range 1-702`
(dryrun-u6-1-702.log): PASS, L4b_hide and L6c_grid ok.
Kit tests touching hide/build_unit, each from PROJ: `python3 kit/selftest_checks.py`
PASS 32/32, `python3 kit/selftest_builder_verify.py` PASS 74/74,
`python3 kit/test_arrow_layer.py` PASS 276/276,
`python3 kit/selftest_presence.py --old-dir kit/selftest_fixtures/pre-presence`
PASS 18/18 (per-test logs beside this file).

Named limit: no Blender session was taken (other units building on the
kit), so the real-build verify_hide pass is proven in plain Python over
fake carriers carrying the plan runs, plus the dry run executing the
real layer functions; the next U6 admission's verify is the Blender-side
confirmation. U5 was not dry-run; its plan stating is proven above and
its L4b skip is the same code path the U6 dry run exercised.
