# section-zero-b001-020.json — notes (Beats 001–020, 0:00.000–2:01.433)

Muse built this on 2026-12-10, overnight. Batch 4 is Beats 016–020, 1:21.267–2:01.433. It is a faithful rebuild of the current cut with no polish changes. Status: awaiting Hadi's review, not pushed.

This file extends `section-zero-b001-015.json`. That file is kept as the batch-3 record.
- **Beats 001–015 picture:** every third frame over 0–1458 and 1460–2435 (813 frames) rendered with this JSON (player unchanged) and compared byte for byte with the batch-3 renders. 792 were identical on the first pass. The other 21 — 4 in the B009 push cross-fades (1122, 1125, 1143, 1158) and 17 in B011–B015 — were re-rendered with this JSON and with `section-zero-b001-015.json` in the same render batch (same frame grouping): all 21 came out byte-identical. The first-pass differences were render-batch grouping (Chromium raster nondeterminism, max 1–6/255 on a few pixels; the B009 cross-fade quirk) and older-vintage frames in the batch-3 `sys_png` folder, not scene changes.
- **Beats 001–015 audio:** bit-identical from 0 to 81.2667 s (every sample of the batch-3 mix).

## Where each decision lives
- **Assets** (`assets/opening/...`):
  - ChatGPT's 1D-Approved package images and voice takes 16, 17, 19 and 20 are used unchanged.
  - New `review-source/voice-18-revised.wav` is ChatGPT's revised B018 take, the one heard in the cut ("Move it left and the size number gets smaller…"). The JSON plays it from 0.175 s for 7.235 s, the same silence crop ChatGPT's audio pass applied.
  - New `muse-derived/score-bed-b016-020.wav` is a **STAND-IN** music bed: the cut soundtrack from 81.267 to 121.433 s with the fitted voice takes subtracted. Same approach as batches 1–3. The real score is not placed.
  - **Re-used STAND-INs (no new art this batch):** `canoe/yacht/galleon-stone-glazed`, `yacht-selected-glazed` and `yacht-print-motor`. They dress the size stations, the trial carriage and the recap, because the cut uses the same cut-only art there.
- **JSON, editorial layer:** B016–B020 now have `visual.layers` (each with its why), `on_screen_text` (read from the cut frames), `audio.clips`, voice and music notes, and `status`. Inferred text is marked "draft: needs Hadi" (296 such fields in the file).
- **JSON, rendering layer:**
  - **`teaching` layer / `teaching-surface`:** gains ChatGPT's 1D nodes for the size line: `ordinal-guide` (wooden size guide with the index arrow, era wings and the B018 pickup/shoe/die/impressions), `size-station-canoe/yacht/galleon` (cards, plaques and prints), the `c. 1600` era tag, the order register and reader, and `closing-atlas` (leaf and key cards, keeper, ribbon). Batch-3 nodes are unchanged; new ones are inserted after their 1D sibling.
  - **Restyles (JSON boxes + stand-in assets):** `rank-word-canoe/yacht/galleon`, `recap-recognized-yacht` and `rank-print-yacht`, centred on the 1D box with measured offsets. In the station row the cut's motor yacht is 1.10× the comparison-card cut-out (178×161.5), the galleon plaque sits 1 px lower and the canoe plaque 0.5 px left (phase correlation on static cut frames).
  - **New group `ordinal-index-grow`** (inside `ordinal-index`, holding the arrow body and shadow): a `scale` track that makes the size arrow grow as it travels right — 1.00 at canoe, 1.53 at yacht, 2.06 at galleon — exactly as in the cut (the 1D arrow stays small). Scale = 1 + 0.002 × distance travelled, keyed on the same 1/60 s grid as the arrow's x track, about the arrow centre. Measured by scaled template fits on cut frames 2604–2840.
  - **B018 arrows (`era-travel-left/right`):** the cut's left arrow shortens as the marker travels left and its head shrinks to 0.55 before closing at 99.57 s; the right arrow stays as a 13 px stub (the 1D fully closes it), regrows on the way right and closes at 102.0 s. Keys converted from the measured `beat-018.json` arrow tracks (left: length/83 → stretchX, size → stretchY; right: length/80 capped at 1 → stretchX; cut time → 1D time through the teaching clock). Rail-strip MSE over B018 drops 5% (never worse than 0.3 dB at any sampled frame).
  - **`era-folio-carrier` clock:** the cut unfurls the `c. 1600` tag 10 frames earlier and about 1.5× faster than the 1D, then holds; this node-level clock reproduces that without moving anything after it.
  - **`teaching` clock:** the batch-3 end-hold pair moves from 81.2667 to 81.25 s (frames ≤ 2437 still read the same 1D time), then 9 measured pairs: lag (cut − 1D) 1.4333 s through B017, a 5-frame skip at 96.95 s → 1.2667 s for B018, a 16-frame skip at 103.98 s → 0.7333 s for B019, an 11-frame skip at 111.78 s → 0.3667 s for B020, and an end hold on the 1D's last frame (120.4333 s) from 120.8 s. Lags agree with the voice offsets (audio fit) and with region lags on the moving parts.
  - **`audio`:** `voice-16` at 81.466667 s, `voice-17` at 89.666667, `voice-18` (revised, sourceStart 0.175) at 96.933333, `voice-19` at 104.666667, `voice-20` at 112.6, and `score-bed-4` from 81.2667 to 121.4333 s. Gains fitted by least squares (×0.7071 stereo factor, as before). Times are 6 decimals, sample-exact at 48 kHz.
  - `duration` is 121.4333. Same 17 root layers. Grade unchanged.
- **Beat 018 (faithful, label riding on the marker):** built from ChatGPT's 1D trial nodes (`trial-single-word-carriage` carrying `rank-word-galleon`, `trial-telescoping-pickup`, `trial-brass-shoe`, `trial-spring-die`, impressions), retimed by the teaching clock. `beat-018.json` (muse-scene/1, the proven faithful rebuild) was used as the **reference**: tracking the galleon label in cut and system over cut frames 2902–3141, the system is within 0–1 px of the cut at every sampled frame (left to 512, back to 856), matching beat-018.json's measured keys. Its v1 `line`/`arrow` types are not in player v2, and the 1D nodes already match, so its stills were not ported (porting would add a second copy of the same prop). `beat-018.polish.json` (galleon fix) is NOT in the main scene; it stays pending Hadi.
- **Generic player:** unchanged this batch (byte-identical to the batch-3 `player.js`).
- **Generic tool change:** `tools/translate_1d_nodes.py` now also bakes ChatGPT's 1D-only `stationIndex` + `stationProgress` into a plain x track (offset blended linearly between station stops, sampled every 1/60 s); a node that already has its own x gets a parent `<id>-index` group (only `recap-reader`). Every 1D node using it starts at or after 1D `size-more` (81.23 s), outside the batch-3 window, so batch-3 output is unaffected.
- **Authoring provenance:** `tools/assemble_b016_020.py` (run on the final data) with `tools/data_b016_020_measured.json` (every measured number + why). Measurement scripts: `scratch-b4/dtw.py`, `reglag.py` (clock), `afit_b4.py` (audio), `arrowfit.py` (arrow growth), `subpx.py`/`elfit.py` (restyle offsets), `gtrack.py` (B018 label). From here on, the JSON is the source of truth.

## Match (cut vs system; PSNR on full 1280×720 frames; audio SNR on the mix)
| Beat | Time | Picture avg | Picture worst (frame) | Audio SNR |
|---|---|---|---|---|
| B016 | 81.267–89.633 | 34.38 dB | 29.35 (2555, card drop) | 80.8 dB |
| B017 | 89.633–96.733 | 33.30 dB | 30.28 (2766, era tag unfurl) | 67.9 dB |
| B018 | 96.733–104.7 | 31.94 dB | 31.16 (3004, label moving right) | 67.7 dB |
| B019 | 104.7–112.467 | 33.27 dB | 31.73 (3227, recap plaque swap) | 61.6 dB |
| B020 | 112.467–121.433 | 33.83 dB | 30.81 (3642, "[8]" fade-in (B021)) | 73.7 dB |

About 34–35 dB is the noise floor on static frames (grain, grade, compression). Audio SNR is high partly by construction (the stand-in bed is the cut minus the fitted voices); the meaningful checks are the voice fits: ncc 0.998 (16), 0.998 (17), 0.985 (18, revised take), 0.997 (19), 0.996 (20).

## Self-review (about 20 minutes, strict)
**What I checked**
- Contact sheets cut / system / ×3 difference across B016–B020; 40-px tile error maps on static and moving frames; per-region lags at each dip.
- Arrow position + scale fits (cut vs system), the B018 galleon-label track against the cut and beat-018.json, sub-pixel plaque/print offsets.
- Audio bit-identity to 81.2667 s, voice ncc, audio SNR per beat. Validator: 0 errors, 0 warnings.
- The 1D render (source frames 2370–3614) as the reference for what the cut changed.

**What I fixed** (all in JSON or assets)
1. The size arrow stayed small in the system; the cut grows it with the size it points at → new `ordinal-index-grow` scale track (JSON).
2. The `c. 1600` tag unfurled 10 frames late and slower → node clock on `era-folio-carrier` (JSON).
3. The station motor yacht was the comparison-card size (cut is 1.10× bigger) and 3.5 px low → JSON box. Galleon plaque 1 px high, canoe plaque 0.5 px right → JSON boxes. Static-frame PSNR went from about 31 to about 34 dB.
4. B018 arrows were the 1D shapes (left full length until it snaps shut; right fully closed during the left move) → keyed from beat-018.json (JSON). The right arrow's head-size change was tried and dropped: scaling the whole wing thinned the shaft and matched worse.
5. Took the measured lag skips (96.95, 103.98, 111.78 s) and the end hold from the DTW cost table, then confirmed with voice offsets.

**What still differs** (honest list)
1. **"[8]" label at the very end:** the cut fades in a small "[8]" card at the bottom right from frame 3632 (121.07 s), the opening of B021. It is not in the 1D B016–B020 nodes; it belongs to the next section's source. **Batch 5 must own frames 3632–3642** (it will change the last 11 frames of B020).
2. **Recap clasp colour (B019, ~3141–3226, about 25 frames):** the cut's clasp tying the 4 counter to the yacht plaque is pale cream; the system uses the 1D tan brass clasp. Cut-only art; a STAND-IN cut-out or a rendered clasp would fix it.
3. **Recap plaque cross-fade** (2 frames, ~3226): the cut swaps green→ivory with a dithered dissolve; the system cross-fades.
4. **Card drop transients in B016** (~2548–2560): the dropping galleon plaque and yacht card are 2–4 px and a few frames off during the drop (same kind of transient as batch 3; left unkeyed).
5. **B018 arrow heads:** the cut draws its arrows with a fixed-size head on a fixed-width shaft; the 1D wing is one image, so stretching shortens the head too. Visible as a slightly smaller head on the shortened left arrow, about 2–3 px. A proper fix is a generic arrow node type in the player (or separate head/shaft assets).
6. **Riding galleon label shadow** (B018–B020): the label is aligned to the cut within 0.05 px, but its drop shadow is a little heavier along the bottom and right edges (1D shadow under a stand-in cut-out that has its own shadow).
7. **Glazed stand-in lettering** differs by a pixel from the cut on canoe/yacht plaques (cut-outs from another pose).
8. **Cue-timed small sfx** (1D little-catch etc.) are not separate clips; whatever is in the cut plays inside the stand-in bed. Residual bumps around 85.3, 103.3, 108.3 and 116–117 s are inside the bed.
9. **Music** is the stand-in bed; real score pending Hadi.
10. **Stand-ins in this batch:** glazed canoe/yacht/galleon plaques, selected-yacht plaque, motor yacht (all re-used from batch 2). Each should be replaced by a rendered asset.
11. **B018 sits about 2 dB below the other beats (31.9 dB average).** Its error map is diffuse (no 40-px tile carries more than about 2.5% of the error): the small arrow-head and label-shadow differences above, plus the stand-in lettering. It is not a timing error; the label and marker track the cut within a pixel.
