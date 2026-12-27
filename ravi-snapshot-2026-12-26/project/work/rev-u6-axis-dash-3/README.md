# REV-U6-AXIS-DASH-3 — verdict: shortcut (1 must-fix)

Reviewed U6-AXIS-DASH-3 vs REV-U6-AXIS-DASH-2 must-fix + rotation
consumption. No Blender.

## Right (rerun under cpulock --job REV-U6-AXIS-DASH-3, cwd PROJ)
- Builder probe PASS (probe-rerun.log), compare --selftest PASS,
  dryrun unit6-build/spec 1-702 PASS.
- gen_only presence: absent x3 `gen-only-absent`, present-undrawn x3
  `gen-only-undrawn`, partial-span axis-2 361-362 only, drawn PASS
  declared 3. My plants (probe.log): EMPTY type `gen-only-not-rendered`
  x3; drawn before span `drawn-in-gen-not-in-ref` x3; ref draws dash
  `presence-mismatch`.
- Exact kind: census 82 entries, kinds removed 69 / intended 9 /
  must_not_draw_gen 1 / gen_only 3, 0 outside vocabulary; builder
  not_gen_only/padded refuse, my unseen `GEN_ONLY` refuses by name rc2.
- Rotation intended (11 overlay labels, live spec none yet): facing
  PASS, screen-parallel `rotation-not-facing-camera`, roll180
  `rotation-roll-vs-camera`, shifted/scaled `matrix`; my plants shear
  `rotation-gram`, reflect-x roll, recolour `colour` all FAIL by name.
  Translation/scale vs ref, Gram vs ref, +Z vs camera as claimed.

## MUST-FIX (redo scope = this one)
(a)+(c) gen_only alpha-0 in span PASSes: my plant (probe.log
alpha0-dash rc0) — all 3 Axis dash present, pres=1, scale 1, colour
alpha 0 on frames 359-366, compare PASS. Drawn = pres+scale ignores
alpha, and gen_only has no reference colour judge, so a GEN-C1 merge
whose alpha_keys land wrong (alpha is the dash fade channel,
kit/arrow_layer writes color[3] keys; declared alpha_keys >0 on every
in-span frame, min 0.0015 at f699) passes compare with invisible axes
— the same missing-axes-behind-PASS the round-2 must-fix closed for
absence. Fix in compare_u6 gen_only judging: in-span colour alpha
must be >0 (finite already guarded), FAIL `gen-only-undrawn` or
`gen-only-alpha` by name; alpha-0 plant in probe/selftest. Birthplace:
drawn definition inherited pres+scale without the visibility channel
gen_only uniquely lacks a reference for; lesson folded into
section_zero_unit_upgrade replacement-declarations line.
Rescope round 4: cause removed is presence judging blind to the
alpha visibility channel, not another entry edit.

## ARCHIVE (review-archive.jsonl)
- gen_only colour RGB unchecked (wrong-colour dash PASSes by same
  construction): dropped — presence requirement is the claimed judge;
  colour is declared in the axis_dashes fill and judged on the draft
  picture, no compare consumer data for it.
- Rotation roll sign-only: 80-degree roll PASSes (probe.log
  rot-roll80 rc0). Builder-named limit accepted, not re-archived:
  real GEN roll is fixed by the single Damped Track TRACK_Z
  constraint verify_facing censuses in-session; no free-roll input.

Commands (cwd PROJ, heavy under `render-slot/cpulock --job REV-U6-AXIS-DASH-3 -- nice -n 15`):
- `python3 work/u6-axis-dash-3/probe.py` (probe-rerun.log)
- `python3 work/rev-u6-axis-dash-3/probe.py` (probe.log)
- `python3 unit6-build/compare_u6.py --selftest` (compare-selftest.log)
- `python3 kit/dryrun_build.py unit6-build/spec --range 1-702` (dryrun.log)
