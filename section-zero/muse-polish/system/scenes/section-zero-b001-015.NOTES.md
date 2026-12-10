# section-zero-b001-015.json — notes (Beats 001–015, 0:00.000–1:21.267)

Muse built this on 2026-12-10, overnight. Batch 3 is Beats 011–015, 0:48.667–1:21.267. It is a faithful rebuild of the current cut with no polish changes. Status: awaiting Hadi's review, not pushed.

This file extends `section-zero-b001-010.json`. That file is kept as the batch-2 record.
- **Beats 001–010 picture:** I sampled every third frame from 0 to 1458 (487 frames). Each was rendered twice: once with the new player and this JSON, once with the batch-2 player and the b001-010 JSON.
  - 483 frames came out byte-identical.
  - The other 4 (1101, 1110, 1137 and 1158) are all inside the B009 push cross-fades. I re-rendered them in 5 separate runs with the new player and this JSON. In 4 runs they came out byte-identical to the batch-2 player with the b001-010 JSON. The fifth run differed on 2 of them.
  - The batch-2 player on its own also gives different bytes for those frames depending on the render batch (up to 29/255 on a few pixels). That is Chromium raster nondeterminism in the homography cross-fade, not a scene change. Details are in `section-zero-b001-015.match.json`.
- **Beats 001–010 audio:** bit-identical from 0 to 48.667 s (2,336,000 samples).

## Where each decision lives
- **Assets** (`assets/opening/...`):
  - ChatGPT's 1D-Approved package images and voice takes 12–15 are used unchanged.
  - New `review-source/voice-11-revised.wav` is ChatGPT's revised B011 take, the one heard in the cut ("So one number can serve as a name tag.").
  - New `muse-derived/score-bed-b011-015.wav` is a **STAND-IN** music bed: the cut soundtrack from 48.667 to 81.267 s with the fitted voice takes subtracted. It is the same approach as batches 1 and 2. The real score is not placed.
  - New `muse-derived/standin/anything-word-glazed.webp` is a **STAND-IN** cut-out lifted from the review cut (frame 2330 over clean frame 2425). It is the ivory "anything" plaque in B015. The 1D package only has a tan stone version.
  - **Re-used batch-2 STAND-INs:** `canoe/yacht/galleon-stone-glazed` and `yacht-print-motor`. They now also dress the comparison cards in B013–B015, because the cut uses the same cut-only art there.
- **JSON, editorial layer:**
  - B011–B015 now have `visual.layers` (each with its why), `on_screen_text` (read from the cut frames), `audio.clips`, voice and music notes, and `status`.
  - Inferred text is marked "draft: needs Hadi".
- **JSON, rendering layer:**
  - **`teaching` layer:**
    - Its child `teaching-surface` is now ChatGPT's whole 1D teaching surface. That covers the name-tag loop, the clear slip lifting the plaques away, the scan glints on 2/4/8, the folding brass rule, the measure ticks, the comparison cards, the canoe/galleon trade, the "anything" setting tool and the receipt glint.
    - The batch-2 restyles are applied unchanged, plus the batch-3 ones listed above.
    - Its `clock` is extended with 8 measured pairs. Lag (cut minus 1D) is 1.1 s through B012, then a 10-frame hold at 56.133 s gives 1.4 s for B013. A 4-frame skip at 64.0 s gives 1.2667 s for B014, and a 5-frame hold at 71.667 s gives 1.4333 s for B015. The end hold runs from 79.767 s.
    - Every clock pair up to 48.667 s is unchanged.
  - **Shared tracks** added: `brass-unfold-angle` and `brass-rule-height`. `list-leaves-y` and `list-leaves-tilt` were already in the scene. The jaw track was folded into x keys. All 1D cues these nodes use were already in the scene's `cues` (batch 2 copied the full cue list), so no cue values changed.
  - **`audio`:**
    - `voice-11` (revised) at 48.841667 s, `voice-12` at 52.033333, `voice-13` at 57.933333, `voice-14` at 64.8, `voice-15` at 72.766667, and `score-bed-3` from 48.6667 to 81.2667 s.
    - Gains were fitted by least squares (×0.7071 stereo factor, as in batch 2).
    - Start times are written to 6 decimals, which is sample-exact at 48 kHz. See the self-review section.
  - `duration` is 81.2667. Same 17 root layers. Grade is unchanged (G3 holds).
- **Generic player** (`compiler/v2/player.js`). Nothing in it is specific to Section Zero; it adds two general features:
  - Node type **`cord`**: a loop of string drawn between two other layers by id (`from`, `to`), with tracks `length`, `catch` and `bow`, plus `sag`, `free` and `strokes`. It is drawn after all layers have moved in the frame.
  - Track **`sweep`**: a soft band mask passing across a layer (the glint), with an optional `sweepShape`.
- **Converted to plain JSON at authoring time** (`tools/translate_1d_nodes.py`): ChatGPT's 1D-only features `stationTransfer` (2 nodes), `jawTravel` (4) and `opposedLight` (1). They became ordinary `x` and `opacity` keys, so the player needs no special code for them. The 1D `tagLoop` and `glazeSweep` became `cord` and `sweep`.
- **Authoring provenance:**
  - `tools/assemble_b011_015.py` was run once and writes JSON only. Measurements are recorded in its comments.
  - Measurement scripts: `scratch-b3/dtw.py` and `clockfit.py` (clock), `afit_b3.py` (audio).
  - From here on, the JSON is the source of truth.

## Match (cut vs system; PSNR on full 1280×720 frames; audio SNR on the mix)
| Beat | Time | Picture avg | Picture worst (frame) | Audio SNR |
|---|---|---|---|---|
| B011 | 48.667–52.133 | 34.88 dB | 34.60 (1534) | 70.4 dB |
| B012 | 52.133–57.367 | 34.53 dB | 28.35 (1583, slip lift) | 69.2 dB |
| B013 | 57.367–64.667 | 34.13 dB | 27.50 (1924, yacht card drop) | 65.8 dB |
| B014 | 64.667–72.8 | 33.72 dB | 30.34 (1987, label trade) | 70.1 dB |
| B015 | 72.8–81.267 | 33.58 dB | 29.03 (2380, cards clear) | 76.0 dB |

About 34–35 dB is the noise floor on static frames (grain, grade and compression). Batch 2 was 33.4–34.8 dB average outside the push.

Audio SNR is high partly by construction: the stand-in bed is the cut minus the fitted voices. The meaningful checks are that the voice takes match at ncc 0.997–1.000 and that the fitted gains are flat across channels.

## Self-review (about 20 minutes, strict)
**What I checked**
- Contact sheets of cut / system / ×3 difference at about 40 moments across B011–B015.
- The PSNR per frame.
- Per-region lags at every dip.
- Audio SNR per second.
- That nothing visible before 48.667 s changed: the surface pruned to ≤47.567 s in 1D time diffs to 0 lines against batch 2, the render identity check above, and audio bit-identity.
- The validator: 0 errors and 0 warnings, 291 draft fields.

**What I fixed** (all in JSON or assets)
1. The B013–B015 comparison cards showed 1D art: a sailing yacht and tan serif plaques. They now use the batch-2 glazed and motor-yacht stand-ins (JSON restyle). B013 went from 32.8 to 34.1 dB average, B014 from 26.0 to 33.7, and B015 from 25.9 to 33.6.
2. The "anything" plaque was tan stone in the system and ivory glazed in the cut. It now uses a new STAND-IN asset plus a JSON box.
3. Audio start times were rounded to 4 decimals, which put four voices 2 samples late (SNR about 15 dB). They are now 6 decimals, sample-exact, giving 65.8–76.0 dB.
4. An earlier render pass had two render loops writing the same frames, giving a mixed vintage. All frames from 1880 to 2437 were deleted and re-rendered from the final JSON.

**What still differs** (honest list)
1. **Moving-card transients**, 1–4 frames long: the yacht card drop around 64.1 s, the canoe/galleon lift and trade around 65.3–67.7 s, the canoe exit around 73.4 s, and the cards clearing around 79.2–79.5 s. The cut's cards sit up to about 19 px off for a few frames. Per-region lags agree with the measured clock, so this is a small motion difference in ChatGPT's later export, not a clock error. Fixing it would mean re-keying those card tracks to the cut. I left it unkeyed as a faithful-rebuild item; tell me if you want them keyed.
2. **Glazed stand-in labels** are 2 px off the cut's lettering on some cards (B014/B015 canoe label). They are cut-outs from the station pose reused on the cards.
3. The **clear-slip lift** around 52.8 s has a 1-frame difference in squash at its peak (28 dB for 3 frames). The known rim-exit glitch about 0:52.8 is in the cut and reproduced as-is. The other one, about 1:19.1, is the cards leaving past the rim, also as in the cut.
4. **`little-catch` sfx** (1D cue tag-tag +0.055 s) is not clearly in the cut (ncc 0.22 at its slot). It is not placed as its own clip; whatever is there plays inside the stand-in bed.
5. **Music** is the stand-in bed. The real score is pending Hadi.
6. **Stand-ins:** the glazed plaques ×3, the selected-yacht plaque, the motor yacht, the "anything" plaque, and the lamp bulb from batch 2. Each should be replaced by a rendered asset.
