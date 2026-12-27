# U6 C1 checks repairs (H205, REV-U6-GEN-C1 must-fix 3 + 6)

Code-only; no blender.lock taken. Per-job minutes in minutes.log:
U6-SCREEN-FLOORS-CLASSIFY 4 min, U6-STORY-CHECK-FIX 1 min incremental
(5 min total wall from task start to story proof).

## 1. U6-SCREEN-FLOORS-CLASSIFY

Patterns live in unit3-build/check_screen_floors.py (not kit/). Narrow,
anchored additions only:

- head: `^Head \| ` (the 28 real kit arrow heads; 14 judged in C1, the
  house/step heads are undrawn in this chunk).
- line: `^Arc \| arc-\d+$`, `^Mean • shaft edge$` (both measurable
  geometry; Arc undrawn in C1, Mean edge judged and failing, below).
- EXCLUDED with reason: origin-grid z rulers (GN screen-dash, radius
  driver holds 1.8 px on screen, base mesh has no position layer),
  `Home \d+ | detail/gold/line/rim` (96 candidates with #2 duplicates)
  and carrack/cutter/houseboat/kayak/liner drawing parts (40) —
  illustration strokes, not graphic arrow lines.
- Deviation, with evidence: `Axis dash | ` moved LINE -> EXCLUDED. It
  was already classified line, but the first census that reached its
  geometry crashed (census-axisdash-crash.log): it is the same GN
  screen-dash class as the z rulers, width driver-floored at 1.5 px
  (kit/arrow_layer.py build_axis_dashes), base mesh has no position
  layer. No verdict ever existed for it; LINE was unmeasurable, not a
  behaviour other units rely on. screen_floors_geom.extract now wraps
  that ExtractError as a named GeomError, so the gate refuses rc 2 by
  name instead of tracebacking.
- No other already-classified name changes class: every new pattern is
  anchored to a family that previously classified None (the rc 2 list
  in work/u6-gen-c1/screen-floors.log), and the full existing suite
  passes: from PROJ `python3 unit3-build/test_screen_floors.py`
  (test-screen-floors.log, ALL PASS), including new assertions that
  near-miss names (`Headline | x`, `Arc | other`, `galleon | line`,
  `Mean • tip edge`) still classify None and a planted unclassified
  candidate is refused by name in scope().

Every-frame census on the existing GEN dump 1-702, beside the draft:
from PROJ `python3 unit3-build/census_screen_floors.py gate work/u6-c1-checks/screen-floors --dump unit6-build/dump-gen gen --blend unit6-build/gen/u6-gen-c1.blend --blend kit/assets/grid.blend --blend unit6-build/assets/u6_props.blend --range 1-702`
(census.log; report + table in screen-floors/, counts from PROJ
`python3 work/u6-c1-checks/summary.py` in summary.log).

Verdict: FAIL (rc 1, judged — no longer rc 2 cannot-judge). 65
heads/lines in table, 29 judged on at least one frame (14 heads,
15 lines), 143 candidates excluded with reason. 10 real floor
violations, each below floor on all 702 frames:

- 9 heads below 14.0 x 11.0 px on length (bases mostly wide — these
  arrows point partly at the camera, so length foreshortens):
  Head | canoe min length 6.655 px, carrack 9.839, cutter 13.905,
  galleon 6.675, kayak 10.981, longship 4.203, speedboat 13.771,
  trireme 12.964, mean 5.753 (mean base also below: 10.891 px).
- Mean • shaft edge line below 1.50 px: min width 0.941 px.

All 14 judged shafts pass (thinnest passing line Shaft | houseboat
3.167 px). These violations are the film's, not the check's: not
loosened, not excluded away. They need an owner job (head sizing /
camera-facing head treatment in Unit 6, Mean edge width) before
screen-floors can PASS beside a delivered draft; the as-is draft
travels with this FAIL recorded.

Named limit: `Mean • tip edge` is not a screen-floors candidate (no
scan word, mesh) and stays unjudged, as before; if it is a graphic
edge like the shaft edge it belongs in a future classification job
with its own measurement, not silently added here.

## 2. U6-STORY-CHECK-FIX

work/u6-gen-c1/story_check.py now reads removed declarations in the
consumer vocabulary compare_u6.py routes (exact kind match:
removed_v6, must_not_draw_gen, removed_v6/must_not_draw_gen — the
combined spelling Unit 6 declares, previously missed) and checks each
removed object (and its #2 duplicate) undrawn in GEN inside its
span_gen, drawn = presence AND world scale > 1e-3 as compare_u6.
Unknown kinds and malformed entries refuse by name (rc 2).

Plant tests: from PROJ `python3 work/u6-c1-checks/story_plant_test.py`
(story-plant.log, ALL PASS): a removed object drawn in C1 FAILs by
name under all three kind spellings; absent object and out-of-dump
span pass; unknown kind and malformed span refuse by name.

Rerun on C1 GEN dump: from PROJ `python3 work/u6-gen-c1/story_check.py`
(story.log): STORY PASS, removed declarations found 175 (was 2),
removed objects present in GEN keys 0, removed drawn violations [],
keys 562, frames 1-702, drawn-in-C1 keys 199, busiest frame 359.
Note the live removed check is vacuous on this dump (every removed
object is absent from GEN entirely); the plant test is what proves
the check bites.
