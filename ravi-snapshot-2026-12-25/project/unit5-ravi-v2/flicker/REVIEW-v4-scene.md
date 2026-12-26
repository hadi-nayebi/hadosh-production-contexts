# Pre-render review: Unit 5 v4 scene (flicker fix + f1962)

Review only. Nothing changed, no Blender run. Two ffmpeg decodes, run one after the other (v1 f1935–2000, v3 f1955–1970). Dec 23, 2026, ~19:47–20:00 EST.
Evidence: `flicker/review-v4/`.

**Overall: PASS. No FAILs, 2 FLAGs. Ready to take the origin grid, then the full render.**

## 1. Flicker gone: PASS
- I ran my own check, written separately from the kit's `size_jumps`, on the same dumps (`heads-v3/v4/nosep.json`). It flags a frame-to-frame head length step over 8% that the unshrunk replay doesn't have.
  - **v3: 261 such steps. v4: 0.** The kit check agrees: 271 → 0.
- **Named ranges** (qa-kit.json): every range is 0 in v4. In v3: f320 2, 489–495 8, 694 2, 768 2, 888 2, 924–988 70, 1070–1142 62, 1177 2, 1205 2, 1292 4, 2973–2995 30.
- **Steps over 8% that remain in v4:** 61 raw steps, on longship (25), the mean head (17), canoe (14) and speedboat (5). Every one also appears in the unshrunk replay: they are the scene's own grow and exit motion, not shrink switching.
- **Largest per-frame shrink step per boat head:** 0.06 at most in v4. In v3 it was up to 1.73.
- **Other checks:** the replay is exact (v3 = k(f) × unshrunk on 39,156 head-frames). Tips move by 0.01 px at most, head alpha is unchanged, and heads that aren't boats are unchanged.

## 2. Houseboat and cutter at f950 and f1100: PASS on equal, separate and steady; FLAG on size
- **Size and spacing:** v4 f950 houseboat 17.5 px long, base 12.0 px; cutter 19.5 px long, base 13.4 px. f1100 is the same within 0.1 px. Tips are 25 px apart and bases 23 px apart; the shapes don't touch (`before-after-950-1100-2985.png`).
- **Equal:** both use one shared factor. The 11% length difference is perspective in the unshrunk heads, not the rule.
- **Steady:** in v3 the pair swapped every 1–3 frames (houseboat 43.7 ↔ 16 px).
- **FLAG (size):** the shared factor is the episode's deepest need (k = 0.401), held across the merged overlap f924–1142. So both heads are about 40% of their natural size, and about 5–6 px at phone size (`review-v4/phone400-950-1100.png`). Their bases still meet the 11 px minimum and they read as arrowheads, but they are clearly the smallest in the star, while the other heads are about 30–40 px. Unit 6's pair ended at 27 px.
  - This is the price of the time-stable rule, not a bug. It matches the Unit 3 item 5b case (houseboat/speedboat ×0.612).
  - **Recommend accepting it for this render.** If Hadi finds it too small on the phone, the fix is the same choice as Unit 3's 5b option B: thinner but full-length heads for this pair only.

## 3. f1962 fix: PASS
- **Rendered proofs** (`f1962/after/`): consecutive mean differences 0.40 / 0.29 / 0.15. Lit pixels 25,379 → 25,330 → 26,139. In v3 frame 1962 dropped to 11,026 lit pixels: the collapse, visible in the v3 row of `review-v4/f1962-band-sheet.png`.
- **The swap from curved to straight arrows (1962→1963):** the difference map (`review-v4/swap-diff-1962-1963-x3.png`) shows only sub-pixel aliasing along the shafts, where the curved arc's polyline gives way to a straight shaft. The star's shape and head positions don't change. That reads as clean.
- **v1 comparison:** v1 and the rollout don't map frame for frame here. Change C2b made the straightening about 1.23× faster, so it ends at 1963 in the rollout but about 1989 in v1. The pause list alone doesn't map this window.
  - So I compared it with v1's own end of straightening, f1987–1990: mean differences 0.62 / 0.28 / 0.01, no step and no collapse.
  - v4's 1962→1963 step of 0.15 is the same order as v1's last motion frames. **As clean as v1.**
  - v1's heads are the old small grey heads from before the arrow standard; that difference is expected.

## 4. The 3,101 changed values: PASS
- **Only f1962 keys changed** (code read of `f1962/fix.py`): it edits `kp[1962]` only, and only on `scale`/`color` curves of objects named `Arc |`, `Shaft |` or `Common run`. A curve only qualifies when it switches between 1962 and 1963 (one side ≤2% of the other). Handles move with the key.
- **Breakdown** (fix.json): scale 1,329, colour 1,772.
- **After the fix, no in-between values** (probe-after.json): all 3,100 curves that change across 1961–1963 belong to switching objects (Arc 3,003, Shaft 91, Common run 6). **0 curves** hold an in-between value at 1962: each equals its 1961 value, so the step falls on 1962→1963.
  - The probe flags these as "spikes" only because its formula treats any clean step as one.
- **Whole-unit scan:** f1962 is the only frame with this pattern.

## 5. Key times, photos and tags: PASS (one minor FLAG)
- **Key-time signature:** sha 3945f23d…, 9,619 curves, 3,623,469 keys. The same value comes out of v3 (apply_v4 `sig_before`), after the head apply, and after the f1962 fix.
- **Tags:** no tag key touched. At f470, the v3 vs v4 render differs only inside the star box (x471–836, y279–394); the tags are identical, so they stay 20 px. At f950, 1100 and 2985 the differences also sit only around the heads.
- **Photo windows:** head alpha is unchanged (max 0). During the print holds (f9–303 under the print, 556–679) the live heads stay invisible, as before.
- **Minor FLAG:** in the crossfades (538–556, 679–706, and the 16% tint f220–260) the faint live heads now use the stable sizes. The difference is at most the old shrink switching, at low alpha. No decision needed; the review after the render checks it at phone size.

## Notes for the grid build and render
- **v1 is no longer a frame-for-frame reference here:** C2b re-timed f1856–1988, so from f1856 on, v1 has to be matched by content.
- **Next step:** build the origin grid on this v4 scene, then one full render using `flicker/render_v4_full.sh`.
- **Review after the render:** re-run `size_jumps` on the rendered heads, and check f1961–1963 continuity in the actual encode.
