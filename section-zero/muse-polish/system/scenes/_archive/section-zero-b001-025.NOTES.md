# section-zero-b001-025.json — notes (Beats 001–025, 0:00.000–2:37.967)

Muse built this overnight on 2026-12-10 (finished about 06:15 EST / 11:15 UTC). Batch 5 is Beats 021–025, 2:01.433–2:37.967, the opening of Unit 3 ("two numbers"): the tray tilts, becomes a plane with a size axis and a history axis, and the galleon, yacht and runabout get two-number addresses. It is a faithful rebuild of the current cut with no polish. Status: awaiting Hadi's review, not pushed.

This file extends `section-zero-b001-020.json`, which is kept as the batch-4 record.

## The one change before 121.433 s
The cut fades in the galleon's "[8]" card at the bottom right during B020's last 11 frames (3632–3642). It belongs to B021, so it is built here (`coordinate-tags/tag-galleon`, opacity keyed from frame 3632). Nothing else before 121.433 s changes. Two notes:
- In those frames the cut is also about 4 levels darker (a splice in the cut, frames 3637–3642). That darkening is **not** reproduced, because it would change B020's picture. PSNR there: 31.7 dB (frames 3630–3636: 33.96).
- Identity check of everything else in Beats 001–020: see "Identity checks" below.

## Where each decision lives
- **Assets** (`assets/opening/...`):
  - **ChatGPT package art, unchanged:** `ceramic-direction/assets/two-numbers/{workshop,dictionary,cover,tray-shadow,tray,guide,size-rail,era}/NNN.webp` and the canoe/galleon camera stills, poses 8–76 (693 files, 17 MB, from Ceramic-Direction-Editable.zip). `ceramic-direction/assets/atlas/speedboat.png`, `yacht-shadow.png`, `speedboat-shadow.png`.
  - **Voice:** `workshop-mix-source/voicework/clean-dialogue.wav`, ChatGPT's clean dialogue stem (from workshop-mix-source.zip). Fit to the cut: ncc 0.996, gain 0.979.
  - **Muse-made (`muse-derived/b021-025/`):** `motor-yacht.webp` (crop of ChatGPT's 3D-continuation `yacht.png`); the tag plate pieces `badge-plate-body/-cap`, `badge-open/-suffix/-close` (drawn to ChatGPT's era.py design so the card can widen).
  - **STAND-INs (lifted from the review cut, frame 4739):** `standin/label-size.webp`, `label-longer-history.webp`, `label-more-recent.webp`. Each should be replaced by a typeset label.
  - **STAND-IN music bed:** `muse-derived/score-bed-b021-025.wav` = the cut soundtrack minus 0.979 × the voice, 121.433–157.967 s. Real score not placed.
- **JSON, editorial layer:** B021–B025 have `visual.layers` (each with its why and props), `on_screen_text` read from the cut, `audio.clips`, voice/music notes and status. Inferred text is marked "draft: needs Hadi" (270 such fields in the file).
- **JSON, rendering layer:**
  - **`tilt-pose` track** (scene `tracks`): the camera pose per frame, fitted to the cut background (ChatGPT pose 8.4 at 3776 → 76 at 3828).
  - **`two-numbers` layer** (below the teaching layer): `tilt-set` (ChatGPT's tilt stills as `views` layers cross-faded along `tilt-pose`, with a node grade VG that matches them to the cut), `plane-marks` (grid, tints, size axis, the galleon's size trace, the dashed size column, ring, the dashed "recent" row — all screen-space paths built from the measured plane homography), `vessels` (canoe and galleon views during the tilt, then the galleon image with its nudge and rise; `motor-yacht-set` and `runabout-set`, each image + shadow + pin), `history-axis`, `plane-labels`. The group's grade undoes the stage grade, so colours in it are final screen colours.
  - **`teaching-handoff`** (new wrapper around the old `teaching` layer): opacity 1 → 0 over cut frames 3776–3785, measured on the plaque region. The `teaching` clock gets one more hold pair so the 1D timeline holds on its last frame during the handoff instead of running past its closing cut.
  - **`coordinate-tags`** (top): `tag-galleon` ([8] opens to [8, −5] and rides the tilt) and `tag-galleon-risen` (returns under the galleon and rides up with it). Positions are per-frame keys from the measured formulas.
  - **Stage `grade`:** 8 new keys from 121.4167 s reproduce the cut's brightness steps at its splice points (frames 3643, 3646, 3654, 3776–3830 ramp, 3887, 3913, 4464). Per-channel gain + offset fitted on the static background between the cut and a render without them.
  - **`audio`:** `dialogue-b021-023` (121.5–136.1 s, stem from 124.4 s), `dialogue-b023-025` (136.1–157.967 s, stem from 139.6 s), both gain 0.979; `score-bed-5` (121.433–157.967 s, STAND-IN).
  - `duration` 157.9667; 19 root layers (was 17).
- **Generic player additions** (`compiler/v2/player.js`, documented in its header): node `grade` (a colour matrix for one subtree), path `fill`, stroke `dash`. Nothing Section-Zero-specific.
- **Validator:** a beat's layer may now name any node in the layer tree, not only a root layer. 0 errors, 0 warnings.
- **Authoring provenance:** `tools/assets_b021_025.py` (assets), `tools/measure_b021_025.py` → `tools/data_b021_025_measured.json` (every measured number), `tools/assemble_b021_025.py` (writes the scene). Measurement scripts in `polish/scratch-b5/` (track.py, gradefit.py, cmp.py). From here on, the JSON is the source of truth.

## Where the art came from
The Dec-3-evening 2D section (the plane, axes, tags) has **no editable package**, only MP4s. Its layout is re-authored in JSON from measurements on the review cut. The tilting camera views and the ceramic vessels are ChatGPT's own package assets; the voice is ChatGPT's dialogue stem.

## Match (cut vs system; PSNR on full 1280×720 frames, every frame; audio SNR on the mix)
| Beat | Time | Picture avg | Picture worst (frame) | Frames < 28 dB | Audio SNR |
|---|---|---|---|---|---|
| B021 | 121.433–129.367 | 31.93 dB | 23.86 (3778, tilt start) | 24 (all in the tilt, 3777–3829) | 79.1 dB |
| B022 | 129.367–137.1 | 32.61 dB | 31.82 (3990, galleon nudge) | 0 | 79.4 dB |
| B023 | 137.1–144.6 | 32.15 dB | 31.53 (4287, label fade-in) | 0 | 79.4 dB |
| B024 | 144.6–150.5 | 32.16 dB | 31.93 (4363, yacht return) | 0 | 79.3 dB |
| B025 | 150.5–157.967 | 32.06 dB | 31.91 (4614, runabout pulse) | 0 | 79.8 dB |

About 32–34 dB is the noise floor here (grain, grade, compression). Audio SNR is high partly by construction (the stand-in bed is the cut minus the fitted voice); the meaningful check is the voice fit, ncc 0.996.

## Identity checks
- **Audio, Beats 001–020:** the b001-025 mix is bit-identical to the b001-020 mix from 0 to 121.4333 s (every sample).
- **Picture, Beats 001–020:** 534 frames (every 7th frame 0–3631 plus 3628–3642) rendered from this JSON with the new player and from `section-zero-b001-020.json` with the batch-4 player, using identical frame lists in clean folders. 523 were byte-identical. Frames 3633–3642 differ only inside the "[8]" card box (912,560)–(987,612): the intended change. Frame 1106 (B009 push cross-fade) differed on the first pass; re-rendered in both trees with the same frame grouping (1099, 1106, 1113), it is byte-identical. That is the known B009 render-grouping quirk, not a scene change.

## Self-review (strict, about 20 minutes plus fixes)
**What I checked**
- Every-20th-frame render first, then every frame 3630–4739; side-by-side cut / system / ×4 difference sheets; 80-px tile error maps at every dip.
- Template tracks of the yacht, runabout, galleon and tag in cut and system.
- Background colour per frame in the cut (found the splice brightness steps).
- Audio bit-identity before 121.433 s, voice fit, per-beat audio SNR. Validator 0/0.

**What I fixed** (all in JSON or assets)
1. Frames 3650–3770 were 17 dB: the `teaching` clock ran past its last key at speed 1, so the 1D timeline played on past its closing cut and the tray emptied. Added a hold pair (JSON). Now 31–33 dB.
2. The cut's picture steps brightness at splice points (up to 4 levels). Reproduced as stage-grade keys (JSON). +1 to +1.6 dB on affected stretches.
3. The tray handoff faded too early (ChatGPT's handoff still is faster than the cut): re-measured on the cut and keyed (JSON).
4. The galleon wobbles when its size is traced (B022, 3966–4012, up to ±15 px): keyed from a track of the cut (JSON).
5. The runabout's scale pulse (4598–4630) and its slide left at the very end (4710–4739, into B026): keyed from a track of the cut (JSON).
6. Grid minor-line colour fitted to the cut (JSON).
7. Tried: nearest-still pose instead of cross-fade (as ChatGPT's renderer rounds the pose). It matched worse (down to 24.6 dB at 3810), so cross-fade stays.

**What still differs** (honest list)
1. **Tilt start (3777–3829, about 1.7 s): 24–29 dB.** The cut's tilt is ChatGPT's tilt render plus the overhead tray fading out; in the system the tray handoff, the plaques and the views do not line up exactly mid-move (fitted pose every 2nd frame; the cut's mid-move frames are from a different render pass). This is the weakest part of the batch.
2. **Splice darkening in B020's last 6 frames (3637–3642)** is not reproduced (rule: no change before 121.433 s other than the "[8]" card).
3. **Plane labels are STAND-IN decals** lifted from the cut; replace with typeset labels.
4. **Yacht pin and shadow geometry is estimated** (dot offset measured, stick and shadow by eye). Small differences at the yacht's feet.
5. **Grid ends** follow the measured plane homography, not the tray's painted edge; a pixel or two at the ends.
6. **Tag plates** are Muse-drawn to ChatGPT's design; lettering differs by about a pixel.
7. **Small sfx** are not separate clips; whatever is in the cut plays inside the stand-in bed.
8. **Music** is the stand-in bed; real score pending Hadi.
9. **Stand-ins in this batch:** the three plane labels (new). The motor yacht is a crop of ChatGPT's own `yacht.png` (not cut art).
