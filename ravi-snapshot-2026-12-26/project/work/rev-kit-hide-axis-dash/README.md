# REV-KIT-HIDE-AXIS-DASH — verdict: right way

Reviewed KIT-HIDE-AXIS-DASH (kit/build_unit.py hide_plan/L4b_hide/verify_hide,
kit/check_expect.py builder_resolution) against work/kit-hide-axis-dash/README.md,
prove.py/logs, and the kit code. Code-only; no blender.lock taken; heavy steps
under `render-slot/cpulock --job REV-KIT-HIDE-AXIS-DASH`. Measured ~6 min
(22:37–22:43 EST, est 10).

## Critical list coverage

- Claim matches built code: hide_plan states axis dashes like leaders, hidden =
  complement of drawn_runs within [1, frame_end], carriers in plan['late']
  (sorted); L4b_hide skips late (asserts late ⊆ keyed) and logs them; layer
  order in main() is L4b → … → L6c_grid → verify, and verify_hide contains no
  late skip (the one 'late' mention is the comment saying so) — late carriers
  are judged per frame, missing curve refused by name. builder_resolution
  exempts late from editable-once and refuses malformed late by name.
- Reference pass / known-bad fail: reran from PROJ
  `python3 work/kit-hide-axis-dash/prove.py` — PASS. U6 keyed 336, late the 3
  dashes, drawn 340–699 / 349–699 / 359–699, hide_listing = recorded build
  (280/202/185/262/226 at f1/581/1162/1743/2323), residual 0 (the pre-fix
  work/u6-c1-fixes/hide-partition.log shows residual exactly 3 at those frames
  except 581). Plants shifted axis-0 curve and missing axis-1 curve each fail
  naming the carrier. L4b keyed 333/336, never resolved a late carrier.
- No-axis units unchanged: U2 keyed 542 late [] and plan equals spec_eval plan;
  U3 keyed 837 late []; my census adds U1 keyed 42 late [], U4 keyed 420
  late []. U5 keyed 158, 6 late landed-* lines, hidden [[1, 3218]] each
  (drawn 3219–3380 = frame_end, so complement exact).
- Dry run reran from PROJ `python3 kit/dryrun_build.py unit6-build/spec
  --range 1-702` — PASS, L4b_hide and L6c_grid ok (dryrun regenerated its
  scoped spec dir unit6-build/spec-chunk-0001-0702, its normal artifact).
- Kit tests all reran, not just log-checked: selftest_checks 32/32,
  selftest_builder_verify 74/74, test_arrow_layer 276/276,
  selftest_presence 18/18.

## Own plants (inline, temp spec copies only)

- Complement ≡ build keying: build_axis_dashes (kit/arrow_layer.py:3383-3390)
  keys (cursor,1)/(a,0)/(cursor,1) from drawn_runs. For drawn [[1,2323]],
  adjacent [[340,500],[501,699]], [[340,9999]], [[3000,3100]],
  [[1,100],[200,300],[2323,2323]], [[2323,2323]] the plan hidden runs match
  that keying on every frame 1–2323, 0 mismatches. Full-range drawn gives
  hidden [] with the carrier still keyed+late, and the builder always writes a
  hide_render curve, so verify does not false-fail it.
- Refused by name at plan time: duplicate axis id, unsorted/overlapping
  drawn_runs, bool frame (plan_axis_dashes validation), malformed drawn_runs
  string (builder's plant, reran).
- Late cannot hide a drawn object: a hide-spec row contradicting the dash
  (stating Axis dash | axis-0 drawn only 400–410) unions into plan hidden
  [[1,399],[411,2323]]; the curve keyed from drawn_runs is shown at f340, so
  verify_hide's per-frame check fails naming the carrier. A baked object
  already named 'Axis dash | …' is refused by build_axis_dashes in L6c.
- Late cannot skip verify for non-dash carriers: verify_hide has no skip for
  any carrier. L4b's skip list is constructed only in hide_plan as
  'Axis dash | ' + validated unique id; census of all six unit specs: late is
  [] (U1–U4) or only Axis dash names (U5/U6), and no spec file carries a
  'late' key a spec could inject.
- Unseen malformed late shapes in builder_resolution, all refused by name:
  None, dict, [None], [123], ['  '], driven-only name (builder's string /
  non-keyed / duplicate / falsy cases reran in prove.py).

## MUST-FIX

None.

## ARCHIVE (dispositions for parent; this job may change only this file)

1. builder_resolution's late exemption is name-only: a hand-built plan listing
   a non-dash carrier in late exempts it from editable-once (plant: keyed
   axis-0 + 'B001 | prop', both in late → 0 problems; tuple late also
   accepted though the producer emits a list). No live input reaches it:
   hide_plan constructs late only from axis_dash ids, no spec carries 'late',
   and builder_resolution's live callers (kit/selftest_checks.py,
   unit2-build/roundtrip.py) pass spec_eval plans with no late at all.
   verify_hide still judges any such carrier after L6c. a/b/c absent.
   Disposition: dropped, reason above. repeat_key:
   'builder_resolution late exemption name-only'.
2. hide_plan returns None when a unit has no *-hide-render.json, so axis
   dashes in such a unit would be unstated and unjudged (with everything
   else — no hide layer means no verify_hide at all, pre-existing design).
   Census: both axis-dash units (U5, U6) have hide layers; U1–U4 declare no
   axis_dashes. a/b/c absent on live data. Disposition: dropped, reason
   above. repeat_key: 'axis dashes unstated without hide layer'.

## Named limit accepted

Builder's: no Blender session taken, so the real-build verify_hide pass is
proven in plain Python over fake carriers plus the dry run executing the real
layer functions; next U6 admission's verify is the Blender-side confirmation.
U5 not dry-run; its plan stating is proven and the L4b skip is the code path
the U6 dry run exercised. Accepted on that evidence; any failure at admission
fails by name in-session, not silently in the film. Story order untouched:
drawn windows are stated as declared, not moved.

## spelling_shape_evidence (for register close)

{"claim": "builder_resolution late must be a list of distinct keyed carrier names; hide_plan late is exactly the Axis dash carriers",
 "census": {"command": "hide_plan over unit1..6-build/spec + grep 'late' in unit*-build/spec", "cwd": "PROJ",
            "count_outside": 0, "log": "U1 42/[] U2 542/[] U3 837/[] U4 420/[] U5 158/6 landed-* U6 336/3 axis-*; no spec 'late' key"},
 "unseen_plant": {"spelling": "late=None/dict/[None]/[123]/['  ']/driven-only name",
                  "outcome": "refused_by_name",
                  "result": "each refused 'hide plan late is not a list of distinct keyed carrier names'; tuple late accepted (archive item 1)"}}
