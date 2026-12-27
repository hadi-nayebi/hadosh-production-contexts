# U4-C1-COMPARE-TRIAGE — C1 compare FAIL 49,311 triaged

Recorded compare: `work/u4-compare-fix/compare-c01-680.json` + `summary.log`
(frames 1–680, GEN sha `eb1a4de3…`, camera worst 0.0057 px).
Classes: **DECLARED** = traces to a decision/fill/intended-difference row and
the built picture matches it; **DEFECT** = viewer-visible wrong or wrong data;
**UNJUDGED** = the compare cannot judge it (no judge / no counterpart), so
neither picture nor declaration is proven.

## Class counts (sum = 49,311, asserted by `table.py`)

| class | count |
|---|---:|
| DECLARED | 23,669 |
| DEFECT | 5,433 |
| UNJUDGED | 20,209 |
| **total** | **49,311** |

## Every fail family

| class | family | n | trace / evidence |
|---|---|---:|---|
| DEFECT | boat shaft/head axis beyond continuity (lift missing) | 4,074 | shaft 2,037 + head 2,037, f218–680; axis err grows past the 2–3° continuity band (median 0.041) to 0.78 at f680 (speedboat): GEN arrows stay on the tray (head z 0.144) while v3 heads rise to their speed heights. Same root as REV-U4-GEN-C1 must-fix 1 / G11. |
| DEFECT | matrix: porcelain pins .090/.091 do not rise | 1,358 | f2–680, err median 2.03 max 2.28; GEN z 0.119 all C1, v3 rises to z 2.403. Same lift root. |
| DEFECT | presence: leader thread carrack 1 frame late | 1 | drawn f17 in GEN; leader-exit-with-label proof says gone by f16. One frame, negligible on screen, still against its own declaration. |
| DECLARED | boat shaft/head standard dims + continuity | 9,386 | shaft 6,238 + head 3,148 with axis err ≤ 0.06. Every judged shaft frame fails (8,275/8,275) but on declared components: drawn_fraction (shaft = length − head_len, boats-u3-continuity lengths), shaft_cross / head pop (standard head dims, arrow-world-size / boat-head-lift), axis = continuity angle. No tail_pos, base_at_shaft_end or sunk error on any frame: seat and placement are right. |
| DECLARED | presence: speed grid +67 shift | 5,829 | SO-1 / speed-grid-on-words: ref drawn, GEN not yet, exactly the +67 story shift (first member f143 on "Let this grid"). Includes Focus ring.002/.003 and their #2 duplicates (134, f98–164); declaration gap: speed-grid-on-words objects name .002/.003, not the #2 duplicates. |
| DECLARED | matrix: speed-grid drops/pivot/stud/pin +67 shift | 5,006 | SO-1; GEN matrix equals v3 matrix 67 frames earlier (drop marks exact at sampled f200/f306). Includes Focus ring.002/.003#2 duplicates (32, f165–180), same declaration gap as presence. |
| DECLARED | presence: cutter arrow from f1 | 1,130 | Shaft \| cutter + Arrowhead.015, ref absent f1–565, GEN drawn: boats-u3-continuity (cutter REFV5-1 row); the tray carries all 13 arrows from the Unit 3 join, v3 introduces the cutter late. |
| DECLARED | presence: sign drawn in GEN, hidden in v3 | 680 | B007 \| LANGUAGE MODELS#2 every frame; workshop-sign-linked / SIGN. Declaration gap: the entry lists `B007 \| LANGUAGE MODELS` (no `#2`), so the presence_difference cover misses this object. |
| DECLARED | matrix: scale/time notches | 640 | 16 notches × 40 f, f54–93, err median 0.51 max 1.38. Declared in substance: grid-exit-dissolve / GA-2 — GEN grid dissolves (notches stay put, alpha out by f94), v3 squashes the grid root (scale y→0.19, z→0.05). Declaration gap: entry objects list only the two grid objects, not the notches. |
| DECLARED | presence: hub focus rings / radial light timing | 306 | OG-4 ring windows (Focus ring/#2, Focus ring.001/#2, radial lights only; Focus ring.002/.003#2 are SO-1 speed-grid duplicates above, not hub rings); both directions (GEN later than v3), REV-U4-GEN-C1 passed ring windows 182–235 / 440–492 as built. |
| DECLARED | presence: right-angle early marks dropped | 200 | SO-6 / right-angle-early-dropped: v3 drawn f172–221, GEN never drawn in C1. Note: this contradicts REV-U4-GEN-C1 must-fix 3 ("drawn f1–680") for the mesh objects — dump presence/scale says never; the story fix for it may already be moot in C1. |
| DECLARED | matrix: hub focus rings / radial light pulse | 168 | OG-4/OG-5 pulse basis during the ring windows only (same hub object set as presence; .002/.003#2 counted under SO-1 above). |
| DECLARED | look: map tablet body/bounce timing | 102 | spec-rows-A-fill tablet_cream/tablet_dim; same value range both sides, timing differs (262–637 differing frames per channel). |
| DECLARED | look: speed-grid glow | 66 | SO-1 shift + OG-5 kit glow constant (source glow keys dropped); same range, shifted. |
| DECLARED | presence: leaders exit with labels | 58 | SO-5 / leader-exit-with-label: houseboat thread + copper line gone after f17 (v3 f46). |
| DECLARED | matrix: speedboat card rim/glaze/ink entrance | 56 | f14–28, err ≤ 0.184; kit arc-grow entrance (MG-1) vs v3 keys. |
| DECLARED | matrix: spindle inlay offset | 29 | f58–86, err ≤ 0.0134; z-axis-scene-drawn (scene Z axis from f58, kit z_axis false). Small constant offset, watch at lock. |
| DECLARED | missing-in-gen: filaments | 13 | Filament \| \<boat\> absent from GEN, replaced by B039 \| Fine leader \<boat\> with identical drawn runs (checked galleon/speedboat/cutter/canoe). Declaration gap: no replaced_by/built_names row maps them. |
| UNJUDGED | matrix: speed-grid parallels/principal basis | 20,056 | B037 \| Parallel to size/history + Principal measure, f143–680, err ~0.54–1.66. The +67 shift does **not** explain it: GEN basis 0.459 vs v3 1.0 and y offset 0.159 persist at settled frames (f400/f680, also vs v3 shifted 67). SO-1 says the speed grid stays the v3 prop, so either the lines are rebuilt shorter (geometry the dump cannot prove — no geo channels for these objects) or the grid extent is wrong on screen. No geometry judge exists for these objects. |
| UNJUDGED | look-channel-missing: sheen materials | 150 | 25 GEN-only `Map \| speedboat \| line \| sheen shaft NN` materials × 6 channels, gen True / ref False: look.json maps materials v3 does not have, so their values are never judged. |
| UNJUDGED | replacement-missing: grid axes | 2 | Major axis / .001 → `Origin grid \| Grid • size and history \| axes` absent from the recorded GEN dump keys (present in the rebuilt GEN, drawn f1–680). Picture axes were judged present by REV-U4-GEN-C1 (G8/G10 PASS); this is a declaration/dump naming gap, not proven missing picture. |
| UNJUDGED | head-geometry-refused | 1 | Arrowhead (speed-axis head, drawn 457 f): no judge/declared dims. Owner already scheduled: U4-AXIS-HEAD-JUDGE. |

Kind totals reconcile: matrix 27,313; boat-shaft-geometry 8,275;
presence 8,204; head-geometry 5,185; look-channel 168;
look-channel-missing 150; missing-in-gen 13; replacement-missing 2;
head-geometry-refused 1.

## The three worst offenders, answered

- **Scale notch matrix err ~0.8 — DECLARED.** f54–93 only, the grid-exit
  window: GEN dissolves, v3 squashes. Not a placement defect; the
  declaration just doesn't name the notch objects.
- **Boat-shaft geometry every judged frame — mostly DECLARED, partly
  DEFECT.** 8,275/8,275 judged frames fail, but 6,238 fail only on declared
  standard-head/continuity components with seat/placement exact. From f218
  the axis error leaves the continuity band: the arrows never lift into the
  third direction. That 2,037 (plus 2,037 head, plus 1,358 pins) is the one
  real picture defect in the compare, and it is the G11 root cause.
- **Presence 8,204 — story fixes, no missing objects.** Speed-grid shift
  5,829 + cutter continuity 1,130 + sign 680 + hub rings 306 + right-angle
  drop 200 + leader exits 59. The SPEED pill story defect is **not** in
  here: Tag | SPEED is drawn f84–514 on both sides, so compare presence
  passes it; it stays owned by U4-C1-STORY-FIX. The only presence defect is
  the carrack leader's single late frame.

## Cross-check

Shared non-look channels: **352, differing 0**, 0 of 680 frames with a
differing channel (re-derived in `triage.py`, same rule as
`work/u4-compare-fix/summarize.py`). Camera worst 0.0057 px. Colour,
finite, sign, leader-ends, camera-lens: judged, no fails.

## Defects ranked by viewer impact + atomic fix jobs (named, not fixed here)

1. **Arrows/pins never lift** (5,432 fails: shaft/head axis 4,074 + pins
   1,358). Viewer sees the tray arrows stay flat while cards/pins rise and
   the narration talks about height; causes the G11 card-over-heads
   overlap. Fix job: **U4-C1-ARROW-LIFT-APPLY** — apply the prepared
   U4-C1-G11-FIX tip_z fill + kit arrow_layer tilt, then re-compare;
   shaft/head axis and pin matrix should collapse to the declared band.
2. **Speed-grid line extent unproven** (20,056 UNJUDGED). If the 0.459
   basis is not compensated by mesh length, the suspended grid is visibly
   smaller than v3. Fix job: **U4-C1-SPEEDGRID-GEOMETRY-JUDGE** — declare
   the lines' world geometry (endpoints/extent) in intended-differences
   and judge it, or restore v3 basis; decide from a still at f400.
3. **Declaration gaps** (sign `#2` 680, notches 640, Focus ring
   .002/.003#2 SO-1 duplicates 166, filaments 13, grid axes 2 — all
   picture-right, compare-blind). Fix job:
   **U4-C1-COMPARE-DECLARATIONS** — add the objects/replaced_by rows so
   these judge instead of fail; no picture change.
4. **Sheen look unjudged** (150). Fix job: **U4-C1-LOOK-SHEEN-MAP** —
   map or drop the GEN-only sheen materials in look.json.
5. **Axis head unjudged** (1). Already owned: **U4-AXIS-HEAD-JUDGE**.
6. **Carrack leader f17** (1). Fix job: **U4-C1-LEADER-EXIT-1F** — exit
   with its label by f16, or amend the declaration proof to f17 with a
   reason. Lowest impact.

Not in the 49,311 but already owned elsewhere: SPEED pill early entrance
(U4-C1-STORY-FIX), G11 card clearance (U4-C1-G11-FIX, same root as defect 1).

## Method / reconciliation (read before re-running)

The recorded GEN dump was replaced by the running C1 rebuild before this
triage started (blend sha `eb1a4de3…` → `dcb32235…`). Re-running the
compare uncapped on the rebuilt GEN (`triage.py`: copy of
`unit4-build/compare_gen_u4.py` with only ROOT pinned and the 200-row cap
removed, diff asserted; original compare/spec untouched) gives 55,222
fails. The delta vs the recorded 49,311 decomposes exactly: presence
+5,796 = 9 axis-title enamel/ink objects × 644 f, matrix +117 = the same
9 × 13 f, replacement-missing −2 (grid axes object now in GEN keys
1374→1375); every other kind identical and judged
matrix/presence/colour/head/boat counts identical. `classify.py` /
`table.py` apply that reconciliation and assert the recorded totals and
per-kind counts before classifying. Family magnitudes (error components,
drawn runs, positions) are measured on the rebuilt dump, which differs
from the recorded one only in those delta families.

Evidence: `triage.py/.log` (uncapped compare + channel cross-check),
`classify.py/.log` (reconciliation + family census + magnitudes),
`measure.py/.log` (drawn runs, basis, settled errors), `table.py/.log`
(classification, sums asserted), `compare-c01-680-full.json`,
`census.json`, `table.json`. Heavy runs under
`render-slot/cpulock --job U4-C1-COMPARE-TRIAGE -- nice -n 15`.
No Blender, no spec/compare edits.

Redo (U4-C1-COMPARE-TRIAGE-REDO, REV-U4-C1-COMPARE-TRIAGE must-fixes):
Focus ring.002/.003#2 rows (166 = presence 134 + matrix 32) relabelled
SO-1 speed-grid duplicates and added to the declaration gaps above;
`table.py` rules are now explicit object sets only (kind + named objects,
boat axis threshold partition), exactly-one asserted per row, no
catch-alls — unseen-family plants refuse by name in `table.log`
(11 of 11). Class counts unchanged 23,669 / 5,433 / 20,209 = 49,311.
Fix jobs U4-C1-SPEEDGRID-GEOMETRY-JUDGE, U4-C1-COMPARE-DECLARATIONS,
U4-C1-LOOK-SHEEN-MAP and U4-C1-LEADER-EXIT-1F are registered scheduled
after the whole-unit build (U4-GEN-C3). Rerun under
`render-slot/cpulock --job U4-C1-COMPARE-TRIAGE-REDO -- nice -n 15`.
