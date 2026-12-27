# REV-U6-LIGHT-SWEEP — verdict: shortcut (1 must-fix, declarations only)

Film construction is right; the intended-difference declarations do not match
their consumer, so the C4 every-frame compare will FAIL by name on both sides.
Redo scope is exactly the must-fix below; glow geometry/alpha/timing stand.

## Critical list covered

- Real product: live `unit6-build/spec/arrows.json` glow_runs (2 items) via kit
  `plan_bend`, not the builder's prose. Rerun under cpulock
  `--job REV-U6-LIGHT-SWEEP`: builder check PASS (`check-rerun.log`,
  glow=2 intended=28 hostile=5), dryrun 1836-2323 PASS (`dryrun-rerun.log`,
  837 paths, L2c_arrows ok). No Blender.
- Fades/no pops: independent probe (`probe.py`/`probe.log`, kit `_eval_tip_curve`
  centre + LINEAR colour as kit `_key_color` writes): step original GEN
  1843-1871 peak alpha 0.691225, house mean GEN 1873-1894 peak 0.780097, both
  endpoints alpha 0, max per-frame alpha step 0.15 (rate limit holds in the
  keys as built, not only in derive).
- Tube on path: ends centre ± length/2 aimed at tip (kit build_bend): end
  overshoot past tip max 0.0, back end behind start max ~0.0 both runs;
  lengths 0.011604 / 0.155185; tip and start static over both spans.
  Timing/path/colour/peak kept from v5g segments (derive.log/measure.log:
  14+14 objects, 12 drawn + 2 never-drawn per family); story moment unchanged
  (retimed v5g span), Hadi flicker-vs-sweep flag in builder README + MF6.
- Hostile/spelling: builder 5 plants refused by name on rerun; reviewer plants
  not in builder set also refused by name: `STEP ORIGINAL`, `step  original`,
  `house mean ` (id census: 28 tip ids, glow ids exactly the 2 declared),
  alpha NaN, length inf (`probe.log`).
- TODO light_sweep row dropped, layout excluded reason updated, MF6 text
  applied: verified in live spec.

## MUST-FIX 1 (c: feeds wrong data to compare_u6) — declarations inert

The 28 Light entries are `kind=intended, channel=presence+color.alpha`.
`unit6-build/compare_u6.py` routes only `removed_v6/must_not_draw_gen`,
`gen_only`, `intended`+`scale`/`scale+color.alpha`, and `intended`+`rotation`;
all 28 route to no bucket (`compare-routing.log`). There are also no entries
for the new built objects `Glow run | step original` / `Glow run | house mean`.
Consequence at C4 compare: segments FAIL `drawn-in-ref-not-in-gen`, glow tubes
FAIL `drawn-in-gen-not-in-ref` — the exact failure REV-U6-AXIS-DASH already
recorded in the builder skill ("Replacement declarations are consumer data,
not prose", section_zero_unit_upgrade). Builder check.py only counts entries
and greps MF6, so it cannot catch this.

Redo (declarations + check only, no geometry change):
1. 28 segment entries in consumer form `removed_v6/must_not_draw_gen`
   (channel `presence`), spans covering compare-drawn frames (presence AND
   max world-scale column > 1e-3, retimed): short union GEN 1841-1872,
   long union GEN 1872-1898 — wider than the alpha spans 1843-1871 /
   1873-1894 (e.g. `Light on long direction 0` scale-drawn to GEN 1898 at
   alpha <= 0.01; per-object spans or family union both work).
2. `gen_only` entries for both `Glow run | *` objects. Note compare's
   gen_only alpha rule (REV-U6-AXIS-DASH-3): alpha must be > 0 on every
   in-span frame, but glow alpha endpoints are exactly 0 — so either declare
   the span the alpha actually covers and handle the endpoint frames, or
   lift endpoint alpha to a small >0 value (axis-dash precedent min 0.0015,
   invisible) keeping the 0.15 step. Builder picks; probe must show compare
   routing + alpha rule both satisfied.
3. check.py probes the consumer: route every Light/Glow entry through
   compare_u6's bucket logic (or import it) and fail on inert/missing
   entries — a count is not coverage. Plant: one entry flipped back to
   `intended/presence+color.alpha` must fail the check.

## ARCHIVE

- derive.log `alpha_max_step` 0.45/0.75 is key-to-key, not per-frame;
  README/check state per-frame 0.15 correctly and nothing reads the derive
  number. Dropped (wording).
- `from_hub: Hub | local` on step original although its start is the mean
  tip: kit build_bend never reads glow `from_hub` (aims centre at tip);
  plan only validates the hub exists. No viewer/downstream effect. Dropped.
- Tube diameter = tip shaft_d by kit construction (step 0.000247, house
  0.002192), thinner than the segment rods: U5 travelling-glow pattern,
  declared in README; visibility judged on the C4 draft Hadi watches, with
  the flicker-vs-sweep flag already his call. Dropped as a review finding.

## Source fix

Repeat of the axis-dash declaration shape despite the existing builder-skill
line; folded this instance into that line in
`~/workspace/custom-skills/section_zero_unit_upgrade/SKILL.md`
("Replacement declarations are consumer data") so the next builder sees the
glow/segment form and the alpha-endpoint trap before building.
