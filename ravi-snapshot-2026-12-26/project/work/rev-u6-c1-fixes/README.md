# REV-U6-C1-FIXES — Unit 6 C1 must-fix repairs review

Reviewer, Dec 26 2026 evening EST. Code-only, no blender.lock, nothing
changed outside this folder. Own probe from PROJ
`python3 work/rev-u6-c1-fixes/probe.py` (probe.log; plant dump copy deleted,
rerunnable). Reruns under cpulock: compare selftest, story plants, story
check, screen-floors test, dry-run spec 1–702 — all rc 0 (logs beside).

## Verdicts per job

| job | verdict |
|---|---|
| U6-C1-HOUSEBOAT-ALPHA | **right way** |
| U6-COMPARE-DECLARATIONS | **shortcut** — one must-fix (magnitude hole, §2) |
| U6-HIDE-PARTITION | **right way** (kit blocker named, owned) |
| U6-SCREEN-FLOORS-CLASSIFY | **right way** (census FAIL is the film's, owned) |
| U6-STORY-CHECK-FIX | **right way** |

(U6-GEN-C1 itself stays shortcut until redraw + gates below.)

## 1. Houseboat alpha — right way

Spot-verified spec vs retime-mapped v5g: alpha 1.0 at GEN 1/702/1356,
0.999173 at 1361, 0.860532 at 1410, 0.859992 at 2046, 0.010627 at 2100,
identical both channels, max |spec−v5g| 1–2100 = 0 (probe.log). Sweep
claim holds: 137 same-source channels, all 15,791 keys LINEAR so the
builder's interp sweep is exact; exactly the 2 houseboat channels in the
error class, 26 MF3 house shift, worst other 0.000200. Old GEN dump still
carries 0.860000 at f1/f702 and compare still FAILs houseboat colour
worst 0.140003 over 702 frames — not declared away. Redraw rides the next
Unit 6 Blender admission.

## 2. Compare declarations — shortcut (must-fix c)

Declarations are narrow and judged: 303 entries, 99 new (58 kit-geometry
origin_tol 1e-4, 26 presence-scale translation_tol 1e-3, 3 origin-grid
gen_only, 12 duplicate-of exact identity both sides, base judged normally).
Selftest rerun PASS: absent/undrawn/alpha-0/shifted-origin/shifted-duplicate/
absent-grid/malformed each FAIL/refuse by name. 173 → 89 FAIL recounted.

**MUST-FIX (c, feeds a wrong PASS downstream): axis/scale magnitude is not
judged.** Kit-geometry judges direction + origin + colour; presence-scale
judges translation + Gram + uniformity. Neither judges how long/big the
thing is. Own plant on a real dump copy (inode-checked): Head|canoe and
Shaft|canoe axis column halved (tip halfway to the hub) + Pin|canoe scaled
×3 → compare failures stay exactly 89, canoe fails only the pre-existing
colour residuals (probe.log §2b, plant-proof.json). Screen floors do not
cover this: shaft width is unchanged by shortening, Pin|* classifies None.
Fix is feasible narrowly — measured GEN/ref norm ratio per pair is constant
in C1 (kit-geometry relative spread ≤8e-5, presence-scale ≤2.7%): declare
the ratio per pair, judge within a declared tolerance, add halved-shaft and
Pin×3 plants FAILing by name. (Head mesh-length changes are dump-invisible
for every object; floors judge those — the hole is shaft tip + pin/nucleus
scale, which are matrix-real.) Owner: U6-COMPARE-DECLARATIONS redo, before
any compare PASS is recorded. Birthplace: prior review's fix shape said
"tip-hub geometry"; the builder judged hub + direction, not tip.

Remaining 89 are **archive residuals with measured bounds**, except the 2
houseboat (redraw): fleet colour 44 worst 1.578e-04, drum 31, Follow/ID/Role
base 12; colour worst excl. houseboat 3.54e-04 (≈0.09/255, invisible),
matrix worst 2.08e-05 vs tol 2e-05 (drum engraved, f700–702), presence
mismatches ≤3 frames with ref alpha ≤0.0294 on those frames. **Compare
cannot PASS after redraw alone** (87 remain), and no bounded-residual
declaration channel exists yet in the vocabulary. It can PASS after redraw
+ per-object/channel/span/max bounded residual declarations (never a blanket
tolerance raise) + the magnitude judging above. Exact owner for both:
U6-COMPARE-DECLARATIONS redo (parent may split residuals into its own job,
but it is not done and not owned elsewhere today).

Archive: an unknown `channel` spelling is not refused at validation (kind
is, exact-match); the picture still FAILs via the union loop, so no silent
pass — lesson for the redo: validate channel vocabulary too.

## 3. Hide partition — right way

Verified by identity: hide spec 333 objects, all 90 kit rows present with
runs exactly equal to arrows.json drawn_runs, zero Axis dash rows in spec,
3 Axis dash lines in GEN keys (probe.log §3). Listing claim verified as
counts: plan + axis-dash residual = recorded build count at f1/581/1162/
1743/2323 (280/202/185/262/226); archive wording — the recorded listing is
counts only, names were not compared, though kit rows match GEN C1 presence
by identity (builder log) and dry-run 1–702 rerun passes L4b_hide.
Residual is exactly the 3 Axis dash names; KIT-HIDE-AXIS-DASH is registered
(scheduled, depends on this review). Until it lands verify_hide still needs
the as-is skip for those 3 names only.

## 4. Screen floors classify — right way; head-length floor is the wrong judge for 3D cones

Classify census spot-verified: Head| → head, Arc|arc-0 → line, Mean shaft
edge → line, z rulers/Home/boat parts excluded with reason; near-misses
`Headline | x`, `Arc | other`, `galleon | line`, `Mean • tip edge` → None
(probe.log §4). Census judged (rc 1 FAIL, 10 violations), no longer rc 2.

Axis dash LINE→EXCLUDED deviation is **right way, not a shortcut**: width_px
1.551–1.566 declared, driver holds max(width_px, 1.5 px floor) screen-constant
(kit/arrow_layer.py build_axis_dashes), base mesh has no position layer, LINE
never produced a verdict, and Dash|*/GridAsset|lines are the same excluded
precedent. The floor is enforced at build/plan, not waived.

Head-length criterion, measured against v5g: GEN head world length equals
the reference (kit head_len 8.5·shaft_d = v5g head z-norm, e.g. canoe
0.002887 both, carrack 0.005775 both), GEN base is wider than v5g (kit
0.8·length vs v5g base dia 0.001984 canoe), axis direction judged equal by
compare. The 8 fleet heads below 14 px length have min bases 13.6–32.3 px —
all above the 11 px base floor; length is foreshortening of a cone pointing
partly at camera, inherited from the reference geometry. Forcing 14 px
projected length on longship (min 4.203 px, base 14.11 px) means ≈3.3× scale
and a ≈47 px base, breaking the ~30 px ceiling / half-arrow rule. So the
14×11 tray criterion is the wrong judge for camera-facing 3D heads; the
right judge is base ≥11 px plus direction readability (length floor only
when the axis is sufficiently side-on). That decision + two real film fixes
belong to U6-HEAD-FLOOR (registered, scheduled): Mean head base min
10.891 px fails even the base floor, and Mean • shaft edge 0.941 px < 1.50 px
is a real width fix. Census FAIL stands until then; classify job did not
loosen or exclude anything to clear it.

Archive: `Mean • tip edge` stays unjudged (no scan word, named limit in
builder README) — disposition: future classification job with its own
measurement. Arc|arc-* line classification is unproven until a chunk where
arcs are drawn (undrawn in C1) — named limit, next census judges it.

## 5. Story check — right way

175 removed declarations recounted (173 combined spelling + 2 must_not_draw_gen),
142 spans overlapping C1, 0 removed names in GEN keys, STORY PASS rerun
(busiest f359, 189 drawn). Plant rerun ALL PASS; own unseen spelling
`removed-v6` refused rc 2 by name, string diff refused rc 2 by name. Live
check is vacuous on this dump (all removed absent) — the plants are the
proof it bites, as the builder stated.

## What still blocks what

- **film_gate record/deliver: blocked.** No draft/u6/chunks.json, no
  draft/u6/compare.json pin (verified absent; U6-FILM-GATE-TABLE scheduled),
  compare FAIL 89 (redraw + residual declarations + magnitude judging,
  §2), screen-floors FAIL 10 (U6-HEAD-FLOOR), verify_hide skip for 3 axis
  dashes (KIT-HIDE-AXIS-DASH). As-is send with fault list remains fit.
- **C2 build: not blocked** by these five jobs. Spec dry-runs 1–702 clean;
  C2 inputs/build can proceed, carrying the named skips (verify_hide axis
  dash) and the compare/floors FAILs beside the draft. Compare magnitude
  redo should land before any chunk's compare is recorded as PASS.

Spelling/shape evidence: claimed enumerations are the classify patterns and
the removed-kind vocabulary; census = probe.log §4–5 (208 candidates =
65 judged + 143 excluded; 175 removed by kind); unseen plants
`Headline | x`/`Arc | other`/`galleon | line` → None (refused as
unclassified if candidates), `removed-v6` → rc 2 by name.

Measured review time: ~7 min (est 15).
