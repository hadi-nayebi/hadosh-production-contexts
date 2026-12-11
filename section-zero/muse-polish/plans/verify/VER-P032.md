# VER-P032 — REVIEW of muse/sz-tool-3dline (J0049)

- Reviewer: 2d5bd4e3 (separate from builder b45dfdb6) · 2026-12-11 01:07:39–01:2x EST
- Commits reviewed: 53e965f, 126145e, 06a991c, **ac23fe2 (head)**; base = live v23 e5e7323 (merge base)
- Worktree `pipeline/jobs/p032-3dline-wt` byte-identical to ac23fe2 for all 7 changed files (cmp).
- **VERDICT: FAIL (1 item) → not merge-ready yet.** Items 1, 2, 3, 4, 6, 7 PASS. Item 5 FAILS on the bundle merge (lanes cross through one pinch point). The fix list below is small and generic.

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | Nothing video-specific in player code | **PASS** (note) | `diff e5e7323 ac23fe2 player.js` (+663/−11): no video words (boat/tray/beat/section…) in added lines; every look value of the measured arrow style lives in the test scene's `styles` (SPACE3D §6). Note: code *fallback* look is still the dropped hairline style — `#f2f2f2` stroke default, `#ffb000` tree highlight default, comment "Defaults follow a hairline look" (player.js 247/587/692). Generic, but stale after Hadi 00:53 → fix F3. |
| 2 | Identity B001–035, old vs new player, same scene, back-to-back | **PASS** | 20 frames 15…7150 (0.5–238 s), cold capture2, fast lane. Base tree = hard-link copy of the worktree with only player.js swapped to e5e7323 (so scene files are identical — see finding A). base1 vs new1: **20/20 md5-equal**. Repeat: base2 vs new2 19/20 md5-equal; the one difference is 03870 (129.0 s, B021 tilt): base1 vs base2 differs too (51,342 px, max 104/255), new1 vs new2 7,375 px max 2 → known base nondeterminism (P009/P026), not the layer. Frames checked as real pictures (sheet). |
| 3 | Easing presets: existing names unchanged | **PASS** | node unit test: `smooth`, `linear`, `hold`, undefined, unknown name → max diff 0 vs base over 201 samples each; base v2 numeric path kept verbatim. New `standard/decelerate/accelerate/emphasized` vs independent cubic-bezier solve: max err 1.1–1.9e-7; `["bezier",.25,.1,.25,1]`@0.5 = 0.8024 (CSS `ease`). |
| 4 | space3d projection vs pinhole | **PASS** | node, my own pinhole (view/right/up from look-at, z-up, f = h/2/tan(fovY/2)): 200 random cameras × points, 3,974 points, **max error 1.8e-12 px**; known case eye (0,−10,0) fov 90 → (676, 324, d 10) exact; orbit az0 el0 d10 → eye (10,0,0). |
| 5 | Test scenes t1/t2/t3b render as described | **FAIL** | Rendered myself with head player: t1 30 frames (every 6th), t2 30 (every 8th), t3b 36 (every 5th) + 40 dense (30–69). t1: orbit + grid + staggered rays + amber recolour + cone3d + anchored tag + wire fleet all present ✓. t2: sphere 600 → lift → reduce → tree + highlight ✓, but reduce removes whole families (wedge vanishes) — F2. t3b: arrow style correct (direction 6 px + stripe, ray heads, pins, capsule, leader), camera motion smooth (consecutive-frame change 69k→108k→101k px, no spikes = no pops). **Bundle merge is not smooth:** all four roads cross through one point and fan out again; road 3 makes an S-kink (full frame 90, zoom). Numeric cause: road 0 starts at lateral −2.20 and ends in lane +0.18, road 3 +2.10 → −0.18 (lane order reversed vs start order, laneAxis default = cross(dir, z) = −y). |
| 6 | No edits to live scene files | **PASS** | GitHub compare e5e7323…ac23fe2: 7 files, none under `system/scenes/` except new `system/scenes/tests/*`. The 4 live scene files in the worktree match e5e7323 byte for byte. |
| 7 | Merge touches only player/compiler/tools/test files | **PASS** | Files: `system/compiler/v2/player.js` (M), `system/compiler/v2/SPACE3D.md` (A), `system/scenes/tests/space3d-arc-test.json`, `space3d-style-test.json`, `space3d-style-test.points.json`, `space3d-test.json`, `space3d-test.polylines.json` (A) — all under `section-zero/muse-polish/`. Live branch since e5e7323: 6 commits, only `HQ.json` → no clash. `live.js` loads player.js, so the live page gets the layer with no other change. |

## Fix list (FAIL never blocks — next FIX job on muse/sz-tool-3dline)
- **F1 (blocking, item 5):** `bundleRoads` — assign lanes by each road's start projection on `laneAxis` (sorted), not by array index, so roads never cross; validate that `wiggle.amp < gap/2`; in t3b widen `merge.width` relative to the largest start offset (e.g. width ≥ 0.6 × max |offset|) so screen-space curvature has no corner at the junction. Re-render t3b frames 60–120 every 2nd and zoom the junction: lanes stay ordered, no S-kink, no pinch.
- **F2 (item 5, should fix):** `sphereDots` reduce keeps `dirs.slice(0, keep)` in family order → a whole sector vanishes (reads as a wedge, not "thinning out"). Use a seeded shuffled order (deterministic) and fade each removed dot over a few frames instead of a one-frame pop.
- **F3 (minor):** replace hairline fallbacks (`#f2f2f2`, `#ffb000`, comment) with neutral defaults or require a `style`; tree highlight width floor is hard-coded `Math.max(1.5,…)` (ignores `minWidth`). Restyle t1/t2 test scenes to the measured existing arrow styles so the look tests match Hadi 00:53.
- Re-review after the fix: items 2 (identity, 10 frames enough) and 5 only.

## Findings for the integrator
- **A — `pipeline/wt` is stale:** its 4 scene files (root, b011-015, b016-020, b031-035) are pre-v23, not e5e7323. Any "base" identity render from `pipeline/wt` compares different scenes; P032's own S1/S2 identity used it as base. The warm review server also serves from `pipeline/wt`. Refresh it to the live head before the next stretch VERIFY.
- **B — fast-lane margin:** a 20-frame cold B001–035 capture held the fast lock 105–116 s (kill limit 120 s). Use the warm review server or ≤15 frames per cold hold.

## Evidence (Drive Section Zero/working/verify)
- Merge pinch zoom https://drive.google.com/file/d/12goW4gc2M4Ayj_eH5k5zVwmsCXpCqsrQ/view · full frame 90 https://drive.google.com/file/d/1D1xYhZvnm5l6V-oIeDz9JHGcB7iNrG5r/view
- t3b sheet https://drive.google.com/file/d/1VnTlI_64u7MDmJ4tBgoFpeeT-ITIiGZs/view · t2 https://drive.google.com/file/d/1UmkE4EXxSgTPBipHQXSaKaXlaaOgj1H9/view · t1 https://drive.google.com/file/d/11nq6xHLtgGAIS3FSqOD5n24osAICcJVt/view
- Identity frames sheet (new1) https://drive.google.com/file/d/1J5kcGXdm7JbpjpHvxm8Dsjchys_89BMO/view
- Local: `plans/jobs/J0049-ver-p032/` (id/base1,new1,base2,new2; t1,t2,t3b,t3b_dense; proj_test.js, ease_test.js, bundle_test.js, cmpdir.py; player.diff)
