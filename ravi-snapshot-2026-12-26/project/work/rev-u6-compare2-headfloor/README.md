# REV-U6-COMPARE-DECLARATIONS-2 + REV-U6-HEAD-FLOOR — review

Reviewer, Dec 26 2026 evening EST. Code-only, no blender.lock, heavy
reruns under cpulock. Builder evidence
`work/u6-compare2-headfloor/README.md`; prior must-fix
`work/rev-u6-c1-fixes/README.md` §2 (magnitude hole) + §4 (head judge).

## Verdicts

| job | verdict |
|---|---|
| U6-COMPARE-DECLARATIONS-2 | **right way** |
| U6-HEAD-FLOOR | **right way** |

No must-fix. Named limits and archive below; none holds C2.

## 1. Magnitude + bounded residuals — right way

Census of live declarations (own count): 390 entries; kit-geometry 58
and presence-scale 26, **every one** carries `norm_ratio` +
`norm_ratio_tol` (0 missing; kit tol 0.001–0.00830, presence-scale
0.005–0.0295). 56 measured in C1 (30 kit + 26 presence-scale), 28
predicted house/step kit entries whose span starts after GEN 702 —
matches declare.log SUMMARY. Judge in compare_u6.py: GEN/ref axis-column
norm (kit) or mean column norm (presence-scale) vs declared ratio,
FAIL `<channel>-magnitude` by name, non-finite mapped to inf so NaN
fails closed. Validation refuses a kit/presence entry without a finite
positive ratio/tol (tol ≤ 0.5) and a settled sub-span outside span_gen.

Reruns (own, under cpulock):
- from PROJ `python3 unit6-build/compare_u6.py --selftest` rc 0 PASS
  (halved-head / Pin-x3 magnitude, unknown channel, bounded-residual
  within/over/outside-span, presence over-frames/over-alpha, malformed).
- Own reviewer plant on a real GEN dump copy (copyfile, inode asserted
  distinct from live dump, copy deleted): Head | canoe + Shaft | canoe
  axis column halved, Pin | canoe basis x3 → FAIL
  kit-geometry-magnitude Head | canoe (worst 0.5000000516),
  kit-geometry-magnitude Shaft | canoe (0.5000024283),
  presence-scale-magnitude Pin | canoe (2.0001289046), all 702 frames.
  Total 6 = 3 magnitude + 2 houseboat colour + 1 Head | mean origin
  (old dump vs new Mean spec, §2). Builder's plant.log total 5 predates
  the Mean spec change; the 3 magnitude FAILs are identical.
- GEN compare 1–702 rerun: FAIL exactly 3 —
  kit-geometry-colour Shaft | houseboat and Head | houseboat
  (worst 0.1400026083, redraw owns them, not declared) +
  kit-geometry-origin Head | mean (worst 0.0003805471, old dump vs new
  declared inset). bounded_residual_declared 87, kit 58, presence 26.

Bounded residuals: 87 entries, each per object / residual_kind /
span_gen / max; own parse of every reason: max_err (or max_ref_alpha)
= measured worst x1.1 for all 87. `err_bound` is max(base, max_err)
inside the declared span only; base TOL 2e-5 / COL_TOL 1e-4 unchanged
(diff vs compare_u6.py.before). Presence residuals all ref-only with
max_frames + max_ref_alpha. No houseboat kit-geometry-colour residual
declared (the 6 houseboat residuals are Follow/ID/Role archive rows).

Unknown channel: exact-match CHANNELS; census of live spec 390 entries,
0 channels outside the vocabulary. Own unseen plant `kit_geometry`
(underscore, not in builder probes) on a spec copy → rc 2
"channel not in vocabulary" by name. Builder plant `kit-geometery`
likewise rc 2 in selftest.

Predicted ratios: **acceptable, fail-closed.** They are plan-model +
v5g ref norms with tight tols (mostly 0.001); no GEN frames exist there
yet, and a wrong prediction FAILs magnitude by name at that chunk's
compare and is remeasured then — it cannot pass silently. Settled
`norm_ratio_span_gen` on Shaft/Head | step original and Head | house
mean leaves magnitude unjudged only where the reference norm itself
grows/steps/shrinks (direction/origin/colour still judged there);
named limit, accepted. Step shaft `origin_along` 0 vs the short
reference segment is a pre-existing declaration, unchanged here, and
will FAIL origin at its chunk compare — named limit, needs an owner
before that chunk's compare can PASS; not this job's defect.

## 2. Head floor + Mean fix — right way

Judge in check_screen_floors.py: `is_cone_head` from base geometry
alone (≥6 base points, second singular value > 0.3 x first = ring);
cone judged base ≥ 11 px + direction tip offset ≥ max(2 px, 0.2 x
base) scaled by W/1280, length in stats/messages only; flat heads keep
14 x 11. Rerun from PROJ `python3 unit3-build/test_screen_floors.py`
rc 0 ALL PASS: cone length 6 base 14 passes, base 10.9 FAILs by name,
base 11.0 passes, truly end-on cone FAILs direction, length 1 base 30
FAILs direction, length 3 base 11 passes, flat 13 x 11 still FAILs,
ring-vs-segment detection. This is the judge prior review §4 derived
from v5g (forcing 14 px length on longship = ~47 px base, breaking the
~30 px ceiling); base floor + direction is the objectively correct
criterion for a camera-facing 3D cone, flat tray heads unchanged.

Mean arithmetic verified from spec + census: shaft_d 0.000255246 →
0.000300 in arrows.json (mean item), factor 1.175337, predicted base
10.891 x 1.175337 = 12.801 px (own: 12.8006), head_len 8.5 x shaft_d
0.002169591 → 0.00255, base_d 0.0017356728 → 0.00204. Edge shaft_d
0.000382869 → 0.000700, factor 1.828302, predicted width 0.941 x
1.828302 = 1.720 px (own: 1.7204); edge head dims scaled by the head
factor. Compare declarations updated to predicted geometry (Shaft |
mean / Mean • shaft edge norm_ratio, Head | mean origin_along
-0.00255, Mean • tip edge origin_along). Dry run rerun from PROJ
`python3 kit/dryrun_build.py unit6-build/spec --range 1-702` rc 0.

Census rerun on the existing (old-Mean) GEN dump, rc 1 FAIL exactly 2:
Head | mean min base 10.891 px and Mean • shaft edge 0.941 px, both
702 frames — the old values, no PASS claimed. The 8 fleet cones that
failed only on foreshortened length (canoe, carrack, cutter, galleon,
kayak, longship, speedboat, trireme; min length 4.203–13.905 px) now
pass base + direction, frames_below 0, min bases 13.598–32.25 px.

**Size delta flag for Hadi:** the Mean arrow he sees after redraw is
declared-intended larger than v5g/old GEN by **+17.5% linear** (head
length and base, shaft diameter; base 10.891 → 12.801 px on screen,
+1.91 px, still well under the ~30 px ceiling, 16% margin over the
11 px floor). The dark Mean edge outline shaft is +82.8% in diameter
but only 0.941 → 1.720 px wide. Tip position unchanged (head grows
backwards from the tip, origin_along redeclared). This is the floor
fix, not a silent restyle; it should be named in the draft note he
watches, and his verdict on the chunk covers it.

Archive: a thick flat prism head could in principle ring-classify as
cone (sv ratio > 0.3) and escape the length floor; no live head does
(census: every Head | * is a true cone, flat suite cases stay flat) —
disposition: lesson only if a prism head enters a judged unit.

## What remains before film_gate / C2

- **Redraw C1** at the next Unit 6 Blender admission (houseboat alpha
  + new Mean geometry), re-dump, then compare 1–702 should PASS
  (houseboat 2 + Head | mean origin clear; a predicted-ratio miss
  FAILs magnitude by name and is remeasured) and census should PASS
  (12.801 / 1.720 px predicted). Neither PASS is claimed on the old dump.
- film_gate record/deliver still needs draft/u6/chunks.json +
  compare.json pin (U6-FILM-GATE-TABLE) and the verify_hide axis-dash
  skip until KIT-HIDE-AXIS-DASH lands. As-is send with fault list fit.
- **C2 build not blocked** by these jobs. Later chunk compares judge
  the 28 predicted ratios; step shaft origin_along needs its owner
  before that chunk's compare PASS.

Spelling/shape evidence: claimed enumeration = compare CHANNELS +
RESIDUAL_KINDS; census = live intended-differences.json 390 entries,
0 channels outside CHANNELS; unseen plant `kit_geometry` → rc 2
refused_by_name. Cone/flat shape claim censused on the C1 table
(all Head | * cone, 8 fleet pass, Mean the only base FAIL).

Measured review time: ~8 min (est 15+10; cpulock waits included).
