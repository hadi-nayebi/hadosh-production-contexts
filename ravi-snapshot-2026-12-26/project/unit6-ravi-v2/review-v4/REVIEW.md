# Review — Unit 6 · Ravi v4 (origin grid D2 + v3b arrowhead fix)

Reviewer: review worker, 2026-12-24 00:00–00:12 EST (05:00–05:12 UTC). No Blender, one ffmpeg at a time, `-threads 1`.
Film: `unit6-ravi-v2/deliver/Unit-06-Ravi-v4.mp4` (sha256 932062c4…). Reference: `Unit-06-Ravi-v2.mp4`.

## VERDICT: FAIL

Two fails, both fixable in the scene without touching the audio or the length:

1. **The three dashed axes no longer fade. They pop off in one frame at f671.** In v4 they stay at full brightness from the grid's exit (~f594) until f670, then disappear between f670 and f671. In v2 they faded out over about f578–590.
2. **The 5→6 join still has a head jump.** The houseboat and cutter heads are now equal (the v2 swap is gone), but both get about 38% bigger at the cut. Unit 5 ends at overlap factor 0.449; Unit 6 starts at 0.618.

Everything else passes: the grid event itself, the f515 mask boundary, no grid at the common origin or the end frame, audio, length, and no arrowhead flicker.

## Checks

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | Format 2346 fr / 1280×720 / 30 fps | PASS | `review_check.py 6`: `{'w':1280,'h':720,'fps':'30/1','frames':2346}` |
| 2 | Audio identical to v2, mix untouched, loudness | PASS | decoded PCM sha a6c2ae504cc3 = v2 (15,014,400 bytes); mix sha 9cd47832a22b; −14.76 LUFS / −1.94 dBTP |
| 3a | f1 unchanged vs v2 | PASS | mean 0.164, >8: 1,466 px, all on the houseboat/cutter heads (the v3b head fix, expected) |
| 3b | f2346 unchanged vs v2 (script) | Script FAIL → **reviewer PASS (no grid)** | mean 0.517, >8: 15,839 px. The diff sits only on the house arrowheads: v3b head factors make the heads smaller than in v2. There are no grid lines in the frame (full frame and gain checked, strip tile f2346). The script's bar assumed a grid-only change. **Note for Unit 7:** Unit 7 must start from the v4 end frame (smaller house heads), not from v2. |
| 4 | Join 5→6 (U5 **v5** f3095 vs U6 v4 f1) | **FAIL (head jump)** | mean 0.281 (v2: 0.335), luma step 0.013, max 197 at (670,520). Biggest diff blob is 523 px at x654–698, y506–532: the houseboat (teal) and cutter (blue) heads. Max head width U5 end 12/14 px → U6 f1 16/19 px. Factors: U5 `factors-v4.json` houseboat and cutter at f3095 = **0.449263**; U6 `factors-v3-kit.json` at f1 = **0.618081** (×1.376). The pink head blobs (544–575, 178–219) are encode-level only. Crop: `crops/join56-U5v5last_U6v4f1_diffx3_U6v2f1-3x.png` (U5 end · U6 v4 · diff×3 · U6 v2). |
| 5 | D2 f547/f560: grid behind axes, drums/arrows on top, pulse on "dimensions", line ends dissolve | PASS | The grid reads faintly at 400 px (f547 tile). The added grid light peaks at **f564** and the v2 axis glow at f563, against "dimensions" starting at f560. Brightness falls off smoothly with radius (5.0 → 2.3 → 1.0 → 0.4 → 0.15/255 from the hub outwards) with no step. Gain ×3 full frame shows no hard end and no oval boundary: `crops/f0547-full-gain3.png`. The drums mask the grid and the arrows draw over it. |
| 6 | Grid/axes exit together, no pulse in the "axes?" pause | Grid PASS · **axes FAIL** | Grid gone by f590 (the expanding ring is still fading at f590, gone by f600). "axes?" is at f385 and the next word "We" at f432. The grid's first light is f505, so it is quiet through the pause. **But the axes:** lit px on the vertical axis column (x636–645, y380–550) in v4 = 246–250 from f576 to **f670**, then **28 at f671** (the remaining 28 px are the arrow shafts, as in v2). v2: 246 at f576 → 22 by f591. The pop reads clearly at 400 px: `crops/axes-pop-f590-f672-phone400.png`. |
| 7 | Common origin: glow only, no grid; end frame no grid | PASS | f1830 v4 and v2 identical in layout, glow only (strip tile). f2346: no grid (3b). |
| 8 | Arrowhead flicker (encode) | PASS | Houseboat/cutter f380–470: lit-pixel size per head in v4 is 472–531 (teal) and 566–664 (blue), max frame step **0.8% / 1.5%** (slow drift with motion). The same metric on v2 gives steps of 142% / 101% and 28 steps over 10% per head, so the metric does catch the known flicker. Factor in that range is constant 0.618 for both (~27 px per build). Whole-unit one-frame-pop scan (`popscan.py`, both encodes): in the known-bad window f395–459 the pop pixels drop from 17,635 (v2) to **61** (v4). v2's other head pops (f902, 906, 1127–1177, 1334–1335) are gone in v4. v4's only new "pops" are f562–590, and the overlay shows they are the grid's expanding pulse ring moving outward (`crops/f0569-pop-excess-red-v4_green-v2.png`), not a head. No new head pops anywhere. Bake log: `key-time changes 0`, heads changed px 0. |
| 9 | Labels | PASS (unchanged from v2) | Houseboat/cutter labels and drum words are the same as v2. The cream drum words flag stays open for Hadi (below). |
| X1 | **f515 mask boundary** (line Py, build estimate ~3.6/255) | **PASS, invisible** | v4, gain ×4 and grid-only diff ×10 at 4× around the hub for f510, f515 and f520: `crops/f0510|f0515|f0520-hub-4x_v4_gain4_diff10.png`, 6× zoom `crops/f0520-zoom6x-759_285.png`. At f515 the grid lines are 2–5/255 above the background, barely visible even at 4× without gain. Where a line passes under an arrow shaft or a dashed axis, it stops behind the shaft and continues at the same brightness on the other side. No notch or step is visible at 4×, not even with ×4 gain, and nothing is visible at 400 px, where the grid is not yet legible at f515. The automatic line-profile steps (max 2.3/255 at f510) come from 1-px staircase aliasing of slanted lines, not from mask edges. |

## What to fix (build worker, scene only; audio and 2346-frame length untouched)

- **Axes fade (F1):** restore a real fade on the three dashed axes. The objectively correct exit is the same fade shape as v2, ending with the grid's last light: start fading on "once." (f578) and be gone by ~f594–600, together with the grid. The `axis fades stretched 49` step in the bake seems to have lost the alpha ramp, leaving full alpha until a hide at f671. Inspect those 49 alpha F-curves around f578–671 before changing anything. Proof: the axis-column lit-px series must fall smoothly to ~22–28 by ~f600, with no single-frame step above ~15%.
- **Join head (F2):** in Unit 6, ease the houseboat and cutter head factor from **0.449263 at f1** to 0.618081 over about 30 frames (≤1.1% per frame, under the kit's 6% cap), or hold 0.449 for the whole opening overlap episode. Both stay equal. Re-run `size_jumps` (must stay 0) and compare U5 v5 f3095 with U6 f1: head widths must match within ±1 px.
- After both fixes, re-render the changed ranges (f1–~40 and ~f570–680) or the whole unit. Re-check f1/f2346, the join, and the axis series.

## Flags for Hadi (not fails; carried from the brief, nothing new from the grid)

- **Unit 6, ~1:00–1:01 (f1800–1830), "it still points the same way":** both step arrows flare (fallback C). Readable at 400 px. Options: accept C, or restage the moment. Recommendation: accept C, because it reads at phone size and restaging costs a render for no clarity gain.
- **Drum words:** the drum words are cream, while the axes use bright tints. Unit 6 ~0:01–0:45, drums SIZE / AGE / SPEED and PRICE / CAPACITY / TIME ABOARD on dark glass. The reserved violet would be unreadable there (about 0.8:1 contrast). Options: keep cream, or tint each word to its axis colour. Recommendation: keep cream (about 7:1 contrast, 16 px).
- Minor, judge in motion on the joined film: the gold flare at f1830 is blown flat for ~10 frames, the end-on head bulbs at f2190, the glow plateau, and the camera swing. The stills show nothing new broken.

## Files
- Phone strip (400 px tiles) of the changed moments: `Unit-06-v4-review-phone-strip.png` (also in `crops/`).
- Crops: `crops/` (listed above). Script output: `origin-grid/build-final/review-prep/out-u6/`. Note: `results.json` there is incomplete because the script crashed on an int64 JSON dump after all checks printed (the dump bug is harmless to results; fix: cast with `int()`).
- Pop-scan tool and data: `popscan.py`, `popscan-v4.json`, `popscan-v2.json`. Working frames: `work/`.
- Housekeeping: `/tmp` (512 MB tmpfs) was 100% full during this review. I moved my frames to `review-v4/work/`. Most of the space is `/tmp/c2` (371 MB, another worker's). Renders or encodes that write to `/tmp` may fail until it is cleared.
