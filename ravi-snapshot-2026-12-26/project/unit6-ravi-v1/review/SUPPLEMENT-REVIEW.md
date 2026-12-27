# Unit 6 · Ravi v1 — supplement review (checks the independent review skipped)

Reviewer: review worker, 2026-12-23 08:38–08:46 EST (~8 min vs 15 estimate). Read-only: no unit file changed, nothing published.

**Input frozen first:** `deliver/Unit-06-Ravi-v1.mp4` (mtime 08:35:55) and `deliver/Unit-06-Ravi-v1-musicA-compare.mp4` (08:36:00) were under 5 min old, so I copied them to `review/scratch2/`, waited ~40 s once, and re-hashed: the delivered files were unchanged and match the copies (SHA-256 `a8b8816e…30dc` and `c4a53379…bbd6`). That's the post-leader-fix movie. All pixel checks use these copies. Output frames 1900–1960 are excluded, as briefed.

Scenes used: merged `work/project/unit-06/Direction-06-Ravi-v1.blend` (Cut 16 frame numbers) vs `Direction-06-Cut16-orig.blend` (byte-identical to `work/cut16/unit-06/Direction-06.blend`), and the RETIMED scene for output-frame text positions. Blender `-t 1`, one process at a time.

## Summary

| # | Check | Result |
|---|---|---|
| 1 | Safe area / text clipping | **FLAG (pre-existing, not from v1)**: nothing touches the frame edge; 4 labels sit 15–34 px inside the 5% title-safe margin |
| 2 | True peak, Option B and Option A | **PASS**: B −1.9 dBTP, A −1.8 dBTP |
| 3 | The 3 new overshoot entries | **PASS (intended)** for the two U6-04 leaders; the third ("house" leader) uses the same mechanism and falls in the excluded range, so it's left to the 1900–1960 re-review |
| 4 | Curve diff of the applied items vs Cut 16 | **PASS**: only the intended objects changed. Differences outside the item windows are colour/rotation values while alpha is exactly 0 |

No fails.

## 1. Safe area and clipping

Method: I projected every text object's bounding box (48 FONT objects) through the active camera at every output frame 1–2346 of the RETIMED scene, counting only frames where the object is visible (object alpha above 0.05). For each object I took its fullest frame and the worst margin across frames at alpha of 0.5 or more. Title-safe means 5% in from each edge, which is the box 64–1216 × 36–684 px. Data: `scratch2/safe_area.json`, `scratch2/texts_rt.json`.

- **Frame edge:** no text is cut. The closest any label comes to an edge is 28.4 px ("boatness" at output F1766, right edge).
- **Inside title-safe:** 44 of 48 pass. That includes all 33 drum engravings (their closest is 7.7 px inside the top line) and the U6-04/U6-07 labels v1 changed (99–130 px clear).
- **Four labels cross into the title-safe margin.** None of them, and no camera curve, was changed by v1 (see §4), so this is Cut 16 layout and not a v1 regression:

| Label | Output frame | Into the margin | Edge clearance |
|---|---|---|---|
| "houseboat" (Follow houseboat) | F795 | 34 px, bottom-right | 30 px |
| "cutter" (Follow cutter) | F651 | 15 px, right | 49 px |
| "boatness" | F1766 | 17 px, right | 28 px |
| "common origin" | F1820 | 16 px, left | 48 px |

- I eye-checked these with the projected boxes drawn on the real frames: `evidence/safe-area-flags.png`. The boxes sit tightly on the glyphs, and every word is fully readable and uncut.
- On a phone, with no overscan, this is safe. I'm flagging it only against the 90% title-safe rule. If it gets fixed, it belongs with the film-wide label decision (it touches "common origin", which is already a Hadi call), not this upgrade.

## 2. True peak

ffmpeg `ebur128=peak=true`, measured on the frozen MP4s and on the built mixes:

| File | Integrated | True peak |
|---|---|---|
| Option B movie (`Unit-06-Ravi-v1.mp4`) | −14.7 LUFS | **−1.9 dBTP** |
| Option A movie (`…-musicA-compare.mp4`) | −14.8 LUFS | **−1.8 dBTP** |
| `work/audio/u6-v1-mix-B.wav` | −14.7 LUFS | −1.9 dBTP |
| `work/audio/u6-v1-mix-A.wav` | −14.8 LUFS | −1.9 dBTP |

Both are ≤ −1 dBTP: **PASS**. The AAC encode adds at most 0.1 dB, on A.

## 3. The three new overshoot entries

The scan has 123 entries for v1 against 120 for Cut 16. The 3 new ones are all `scale[2]`, which is the leader length, on leader objects:

| Object | Window | Length at dot frame | Final length | Alpha at dot frame |
|---|---|---|---|---|
| ID houseboat • leader (U6-04) | F53–72 | 0.0105 at F54 | 0.0053 | 0.023 |
| ID cutter • leader (U6-04) | F72–83 | 0.0097 at F73 | 0.0052 | 0.023 |
| Long label = "house" leader (U6-37) | F1912–1940 | 0.0097 at F1913 | 0.0012 | 0.001 |

Evidence: `scratch2/leaders_v1.json`, `leaders_cut16.json`, `curves_v1.npz`, and `evidence/overshoot-leaders-dot-frames.png` (real frames F52–63 and F71–82).

- **What it is:** on the 3% dot frame, the leader reaches the dot at the label's centre. As the label grows, the leader shortens so it ends at the label's near edge:
  - houseboat: 307 → 193 px on screen over F54–61, with alpha rising 0.02 → 0.77 in step with the label growing;
  - cutter: 277 → 191 px over F73–80.
- So the leader stays attached to the label throughout. It's the intended "leaders stay attached" behaviour of U6-04, not a length overshoot.
- **In the frames:** on the dot frame (F54/F73) the line is barely visible, a hair-thin line at alpha 0.02. From F55/F74 it ends cleanly at the small word and follows it out as the word grows. Nothing flashes and nothing overshoots past the label.
- The large one-frame pixel steps in those crops (up to ~200 levels) are the word's own glyphs appearing as it grows. The leader's own first-appearance steps were measured by the leader-fix worker at 17.3 and 20.7, under the accepted 52.
- **Verdict: PASS, intended** for both U6-04 leaders.
- **"house" leader:** the curves show the same mechanism, about 127 px on the dot frame to 46 px when full, at alpha 0.001–0.21 over F1913–1915. Its frames are in the excluded range and the leader fix changed its fade, so it isn't judged here. **The 1900–1960 re-review should look at F1913–1916** to confirm the line never visibly pokes past the small "house" word.

## 4. Curve diff of the applied items vs Cut 16

Method: I sampled every F-curve of every action at every integer frame 1–2340 in both scenes (5,400 Cut 16 curves, 5,426 v1 curves), grouped the curves by the object that owns them, and listed every curve that differs (by more than 1e-6) with its frame range. Files: `scratch2/curve_diff_groups.json`, `curve_diff_newgone.json`, `alpha_outside_windows.json`.

- **82 owners changed**, all objects. No material, world, camera or scene curve changed, and **no camera curve changed**.
- 26 curves are new. All belong to U6-04/U6-07 objects (location/rotation keys added for the grow and bounce), and every new curve is constant outside its item's window.
- No curves were removed.

Every changed owner maps to its item, and its changed frames sit inside that item's render window:

| Item | Objects changed | Frames changed |
|---|---|---|
| U6-04 | ID houseboat, ID cutter, both leaders | 51–99 |
| U6-07 | Role houseboat ("a home"), Role cutter ("patrol") | 215–281 |
| U6-11 | 21 drum brass parts: rims, lamps, bars × 3 drums | 456–474, colour only |
| U6-20 | 13 `Head | …` arrowheads | 983–1001, colour |
| U6-21 | `Arc 0 0…11` + `Use 0` ("transport") | 1036–1069 |
| U6-22 | `Arc 1 0…11` + `Use 1` ("sport") | 1105–1131 |
| U6-25 | Nucleus/Pin/Shaft houseboat + runabout; Head houseboat/runabout | 1242–1260, colour. The heads span 983–1260 because U6-20 and U6-25 share them by design |
| U6-32 | Step • original • head/shaft | 1540–1558, colour |
| U6-37 | House (scale 1913–1920, location 1922–1939) + Long label (leader) | 1913–1939 |
| U6-38 | House mean point/core/head/shaft | 2018–2036, colour |
| U6-41 | Average glint + core | 2249–2295 |

The pause items (U6-09, U6-33) change no curves in this scene, which is correct because they are assembly-only. Every one of the 11 visual items is present; none is missing.

**Changes outside an item's window.** RGB colour on ID/Role/House/Long label from frame 1 up to the window start, and the Long label's rotation F1–1909, differ from Cut 16. On every one of those frames the object's alpha is **exactly 0.0** in both v1 and Cut 16 (`alpha_outside_windows.json`), so nothing can be seen. The alpha curves themselves differ only inside the windows. This agrees with the builder's merge check and with the earlier review's pixel match of the 1,907 untouched frames.

**Verdict: PASS.** Only the intended objects changed, and only where they are visible inside their item's window.

## Not checked

- The "house" moment (output 1900–1960), as briefed, including its leader's dot-frame length (§3).
- Safe area for non-text objects (arrows, drum plates). I checked text only. The drum plates sit about 15–20 px from the top edge in the drum shots, which is Cut 16 layout and unchanged.

## Files

- `review/SUPPLEMENT-REVIEW.md` (this report)
- `review/evidence/safe-area-flags.png`, `review/evidence/overshoot-leaders-dot-frames.png`
- `review/scratch2/` holds the frozen movie copies, `sample_scene.py`, and the JSON/NPZ data. The two MP4 copies (~25 MB) can be deleted once Unit 6 is locked.
