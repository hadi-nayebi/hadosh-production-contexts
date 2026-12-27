# REV-U5-ARCS-DASHES — verdict: shortcut (1 must-fix, downstream declarations)

Build under review: U5-ARCS-DASHES (code-done 18:59 EST Dec 26 2026).
Reviewer evidence in this folder: `probe.py`/`probe.log`, `plants.py`/`plants.log`,
`proof-rerun.log`, `test-arrow-layer-rerun.log`. No Blender session (slot rendering).

## Critical list coverage (real product, live spec)

- Live spec is the reviewed spec: `unit5-build/spec/arrows.json` sha256
  `06a1bbac…fd15` = proof.log; `camera.json` `84896640…5151e` byte-equal to before.
- Builder proof re-run by reviewer: `proof.py` rc 0, output identical to builder
  `proof.log` (diff empty). Kit suite re-run: `ARROW LAYER TESTS PASS 276/276`
  (builder log 197/197; kit grew since, incl. tipz).
- Arcs: 13 quadratic-Bezier GN curves FAR→control→tip, control midpoint→Hub|local
  over bend_keys 1816 (s=0, on "bend") → 1840 (s=1), v7 bend-front profile.
  Hand-off exact: probe over all 13 boats — arc drawn 1814–2155, tip shaft runs
  end 1813 / resume 2156, overlap list empty (no double-drawn shaft, no gap).
  Builder Blender proof: hide_render canoe True 1813 / False 1814 / False 2155 /
  True 2156; evaluated arcs bad 0 at 1816/1840/1900/2155. Max one-frame arc step
  0.01551 u (canoe, f1824) — motion, not a snap.
- Common run: orange FAR→O tube, grow_keys = bend profile, drawn 1814–2155,
  evaluated near FAR/O in Blender proof.
- Straight dashes: 13 FA-J32 GN screen-constant sets FAR→tip, 20/16/8/2 px
  (width above 1.5 px floor), drawn 1715–1942, alpha 0→1 (1715–1772) →0
  (1891–1942), overlaying shaft/arc as in v7 (design choice 3 accepted: v7 drew
  them over; replacing would change the watched picture).
- Landed axes: 6 half-axes O ± 1.5L, length 0.056823 each (probe, all six),
  20/16/8/2 px, drawn 3219–3380, alpha 0→0.95 by 3280. Colours measured off v7
  rods (archive item 1).
- Glow runs: 13, drawn 1613–1654, length ~0.07, centre refit err ~1.5e-5,
  evaluated alpha 0.14→0.9→0.105 (canoe).
- Mean arrow: FAR→v7 Mean head tip, drawn 2446–3380, declared measured head
  (len 0.04994, base d 0.02868), exit thinning as alpha (0.029→1→0.002 shaft;
  head alpha ~0 at entrance under full-size head, design choice 4 accepted —
  invisible until alpha rises, no pop measured in Blender proof frames).
- Replaced v7 objects do not double-draw: layout `excluded.kit_arrow` names
  Arc|* 32, Common run, Glow run|* (13), Mean • shaft/head/edges, Shaft/Head/Pin;
  416 arc segments 0–31 in `excluded.not_drawn`; 242 dash/landed rods never in
  census (prune rule). Tip arrows untouched (extractor assert + sha chain).
- Dry runs C1 (1–576) and C4 bend chunk (1599–2178) PASS (builder logs; census
  145 pre-photo-fix, arrows.json unchanged since). Frozen Units 1–4 equiv
  IDENTICAL (compare.log).
- Refusals: builder hostile list (arc id, bend outside run, non-monotone/NaN s,
  dash width below floor, unknown keys, mean collision/missing head_len, colour
  alpha >1, undeclared hub) all refused by name. Reviewer unseen plants on copied
  live spec (plants.log): arc `radius_px`, landed `colour`, glow `width_px`,
  mean `head_d`, section `itemz`, dash `dash_px="20px"` — every one refused by
  name with the consumed-key list. Census of live key spellings per section in
  plants.log (arcs 7 keys, dashes 10, glow 7, axis_dashes 11, mean 10).

## MUST-FIX 1 (c — feeds wrong data downstream): new built names undeclared to consumers

The kit now builds `Arc | <boat>`, `Dash | <boat>`, `Glow run | <boat>`,
`Common run`, `Mean • shaft`, `Mean • head` (kit/arrow_layer.py names), but:

- Screen-floors consumer classifies none of them: probe with
  `unit3-build/check_screen_floors.classify` → None for all six (only
  `Axis dash | landed-*` → line). Dash/Mean match the SCAN regex; Arc/Glow/
  Common are CURVE candidates. `scope()` therefore raises "unclassified
  candidate objects" at the first Unit 5 chunk gate that records screen-floors —
  the exact failure the builder skill's replacement-declarations line names
  (REV-U6-AXIS-DASH MF13, REV-U6-LIGHT-SWEEP repeat; this is the third).
- Compare declarations absent: `unit5-build/spec/intended-differences.json`
  carries only prose (F6 line); no `gen_only` entries for the new GEN-only
  objects and no `removed_v6`/`must_not_draw_gen` entries naming the replaced
  v7 arc segments/dash rods/glow/mean in consumer vocabulary. When the Unit 5
  compare is pinned it will FAIL every one of these by name, or worse, pass a
  build that dropped them (gen_only is a presence requirement, REV-U6-AXIS-DASH-2).
  Alpha endpoints compound it: dash alpha_keys start/end at exactly 0.0 inside
  drawn 1715–1942 and landed alpha 0.0 at 3219 inside drawn 3219–3380, which a
  gen_only alpha rule reads as undrawn-in-span (REV-U6-AXIS-DASH-3) unless spans
  cover alpha>0 frames or endpoints lift.

Redo scope (exactly this): add HEAD/LINE patterns (or EXCLUDED with reason) for
the six names in check_screen_floors and judge their widths there (common run
diameter 0.00067 u ≈ 1.3 px at bend distance by crude camera interp — measure
on the GEN dump, raise radius or record the floor verdict); write gen_only +
removed declarations in intended-differences.json in compare vocabulary with
alpha-true spans; probe absent/undrawn/alpha-0 plants against both consumers.
No picture change required beyond a possible common-run radius lift.

Birthplace: builder brief/task named dry run + Blender proof + frozen equiv, not
consumer declarations; the skill line existed (U6 precedents same day) but the
brief did not list it. Lesson folded into section_zero_unit_upgrade
"Arrow / grid / leader layer" replacement-declarations line with the U5 names.

## ARCHIVE

1. Landed axis colours are v7-measured brights (size teal-green, history blue,
   speed orange [1.0,0.665,0.287]), not the reserved SIZE teal / time navy /
   SPEED violet #5B2A86. They match the v7 rods they extend; converting only the
   landed dashes would mismatch the unit's other axis rods. Unit-wide axis-colour
   conversion is a separate Hadi-visible call at the Unit 5 draft, not this job.
   Disposition: dropped (reason in review-archive.jsonl).
2. Common-run screen width ~1.3 px at bend (crude linear camera interp, not a
   GEN-dump measurement) vs 1.5 px solid-line floor; radius 0.0003351 measured
   from v7. Judged properly by screen-floors once classified (must-fix 1 redo);
   no separate archive job. Disposition: dropped, folded into redo scope.

## Named limits

- No Blender session (slot rendering Unit 5 with photos): evaluated-geometry
  evidence is the builder's blender-proof.log (sampled frames 1613–3380), not a
  reviewer re-run. Spec-side numbers above are reviewer-measured on live files.
- v7 literal arc picture (segment 32 + common run) vs GEN Bezier curve is a
  declared intended difference (design choice 1), judged right per grid grammar;
  final look is Hadi's at the chunk draft.
