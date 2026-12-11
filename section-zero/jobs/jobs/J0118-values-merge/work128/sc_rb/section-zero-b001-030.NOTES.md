# section-zero-b001-030.json — notes (Beats 001–030, 0:00.000–3:13.733)

Muse built this overnight on 2026-12-10. The scene file was written at about 06:53 EST (11:53 UTC). The first worker stopped at 07:12 EST because of a temporary model error, and a second worker finished the checks, the clip and these notes at about 07:47 EST (12:47 UTC). Batch 6 is Beats 026–030, 2:37.967–3:13.733, the rest of Unit 3's "two numbers" section:
- the line becomes a plane (B026);
- arrows are drawn from the centre to each boat (B027);
- the canoe and kayak are added (B028);
- their arrows point almost alike while the yacht's points a different way (B029);
- "why directions help" (B030).

It is a faithful rebuild of the current cut with no polish. **Status:** awaiting Hadi's review, not pushed.

This file extends `section-zero-b001-025.json`, which is kept as the batch-5 record.

## Nothing before 157.967 s changes
- **Audio:** the b001-030 mix is byte-identical to the b001-025 mix for all of 0–157.9667 s (the b001-025 WAV is an exact byte prefix of the b001-030 WAV).
- **Picture:** 683 frames from Beats 001–025 were rendered from both JSONs with the same player and identical frame lists, in clean folders (`scratch-b6/idA`, `idB`). That is every 7th frame from 0 to 4738, plus 4736–4738.
  - 681 frames were byte-identical.
  - The other two, 1148 (the B009 push cross-fade) and 3815 (the B021 tilt cross-fade), are the known render quirk of the `views` layer, not a scene change. Re-rendering the **same** scene file gives different bytes on those frames from run to run: `idB` and `idB2` differ at 1148, and `idA` and `idA2` differ at 3815, even though each pair used the same JSON. A re-render in groups of three moved the differences to 1155 and 3808 instead.
  - I tried a generic player change: waiting for the shown stills to decode before capture. It did not make these frames deterministic, so I reverted it, and the player is byte-identical to batch 5's.
  - So the quirk affects every `views` cross-fade (B009 push and B021 tilt), with differences up to about 1 dB PSNR on a frame. It does not affect any other layer type.
- The runabout's slide left, which starts in B025, is finished by keys appended after 157.967 s.

## Where each decision lives
- **Assets:**
  - **ChatGPT art, unchanged:**
    - `ceramic-direction/assets/atlas/kayak.png`, `kayak-shadow.png` and `canoe-shadow.png`, from the Ceramic-Direction package.
    - Take `cost-and-phrase-source/cont-takes/30.wav`, from the Cost-and-Phrase-Source package.
  - **Muse-derived:** `muse-derived/b026-030/canoe-hull.webp`. This is ChatGPT's tilt-end canoe still cropped to the hull, with the pixels unchanged.
  - **STAND-IN music bed:** `muse-derived/score-bed-b026-030.wav`. It is the cut soundtrack minus the placed voice, for 157.967–193.733 s. The real score is still not placed.
  - **No new stand-in art.** The three plane labels are still the batch-5 STAND-IN decals, and the motor yacht is still a crop of ChatGPT's `yacht.png`.
- **JSON, rendering layer:** everything sits inside the `two-numbers` root layer.
  - **`plane-marks`, the B026 projections:**
    - `size-line`: the old size line is drawn again over the axis.
    - `runabout-size-ring`.
    - `size-column-solid`: the galleon and yacht are joined by a solid column, drawn up and then down.
    - `recent-row-solid`: the yacht and runabout are joined along their row. It fades to a faint trace that stays.
    - The size-axis highlight is dimmed when B026 starts.
  - **`arrows`, B027–B030:**
    - The `origin-dot` pops in just before the arrows leave the centre.
    - Galleon, yacht and runabout arrows (B027) have a light stripe and dim in B029.
    - Kayak and canoe arrows (B029) are solid and gain a light centre stripe from about frame 5610.
    - `arrow-yacht-again`: the yacht's arrow is redrawn over its dimmed copy.
    - Each arrow is a group angled from the measured origin. Shaft `draw` and head `x` follow the tip extent measured on the cut, frame by frame.
  - **`pulses`:**
    - The centre ring (B028).
    - The yacht ring (B029).
    - The kayak and canoe pin rings, plus the dashed `pair-ellipse` that gathers the kayak and canoe (B030). It stays faint after the cut's splice at frame 5724.
  - **`vessels`:**
    - `kayak-set` and `canoe-set`: image, contact shadow, dashed leader and pin ring, positions tracked on the cut.
    - The yacht swells by 14% and settles back in B029 ("It's larger").
    - Runabout slide keys.
  - **Stage `grade`:** keys for the cut's splice brightness steps at frames 5368, 5617, 5637 and 5724–5726, the same method as batch 5.
  - **`audio`:**
    - `dialogue-b026-027`, `dialogue-b028` and `dialogue-b029`: ChatGPT's clean dialogue stem, with the cut's measured offsets of +3.5, +3.9 and +4.4 s.
    - `take-30`, 186.37–192.69 s: B030 uses ChatGPT's separate take, because that is what the cut plays (ncc 0.998). The stem's own B030 line is an older wording.
    - `score-bed-6`: the STAND-IN bed.
  - `duration` is 193.7333. There are still 19 root layers.
- **JSON, editorial layer:** B026–B030 have `visual.layers`, each with its why and props, plus `on_screen_text` read from the cut, `audio.clips`, voice and music notes, and status. Inferred text is marked "draft: needs Hadi"; there are now 297 such fields in the file. B027's voice note records Hadi's comment #19: the cut says "to each boat", and the queued wording "to each word" needs a new cloned-voice take.
- **Player:** unchanged; it is byte-identical to batch 5's.
- **Validator:** 0 errors, 0 warnings. 107 beats, 10 units, 16 motifs, 19 root layers.
- **Authoring provenance:**
  - `tools/assets_b026_030.py` (+ `.meta.json`) prepares the assets.
  - `tools/measure_b026_030.py` writes every measured number, with its reason, to `tools/data_b026_030_measured.json`.
  - `tools/afit_b026_030.py` does the audio fit.
  - `tools/data_b026_030_editorial.json` holds the editorial text.
  - `tools/assemble_b026_030.py` writes the scene.
  - Measurement scratch is in `polish/scratch-b6/`.
  - From here on, the JSON is the source of truth.

## Where the art came from
This stretch, like batch 5, has **no editable package**: only MP4s. Every line, arrow, ring, move and timing is re-authored in JSON from measurements on the review cut. The kayak, the shadows and the canoe hull are ChatGPT's own art. The voice is ChatGPT's dialogue stem plus take 30.

## Match (cut vs system)
Picture is PSNR on full 1280×720 frames, every frame 4739–5811. Audio is the SNR of the mix.

| Beat | Time | Picture avg | Picture worst (frame) | Frames < 28 dB | Audio SNR |
|---|---|---|---|---|---|
| B026 | 157.967–165.067 | 31.95 dB | 31.78 (4837) | 0 | 66.6 dB |
| B027 | 165.067–169.7 | 31.93 dB | 31.41 (5086) | 0 | 65.3 dB |
| B028 | 169.7–176.767 | 31.23 dB | 31.15 (5195) | 0 | 75.1 dB |
| B029 | 176.767–186.1 | 31.28 dB | 31.07 (5536) | 0 | 74.8 dB |
| B030 | 186.1–193.733 | 30.83 dB | 30.69 (5725) | 0 | 59.2 dB |

- **Picture:** the curve is flat, with no transient dips. A tray-region scan every 3rd frame found no frame more than 1.2 dB below the median. The slow drop from about 32 to about 30.8 dB comes from static differences that add up as more marks go on the plane (see the list below), not from timing.
- **Audio:**
  - The best lag is 0 samples for every beat.
  - The voice fit is ncc 0.996–0.998.
  - The SNR is high partly by construction, because the stand-in bed is the cut minus the voice.
  - B030 scores lowest (59 dB). It is the one beat that plays a separate take (take 30, at a fitted gain of 0.58) rather than the stem; it still sounds the same as the cut.

## Self-review (strict)
**What I checked**
- Every frame's PSNR, plus a tray-region scan for transients.
- Side-by-side cut / system / ×4 difference sheets at 4760–5800, including close-ups of the yacht swell (5386–5422), the arrows, the origin dot and the pins.
- 40-px tile error maps on four frames, and the error share per element.
- Audio prefix byte-identity, per-beat lag and SNR.
- Picture identity, re-run to separate the renderer quirk from real changes.
- Validator.

**What was fixed while building** (first worker, all JSON):
- Arrow angles were refined by fitting the shaft centre lines.
- The arrow stripe styles were matched to the cut: striped in B027; solid, then a late stripe, in B029.
- The splice brightness steps became grade keys.
- The B030 voice was switched to take 30 after the stem's line didn't match the cut.

**Tried and dropped:** a generic player change that waits for stills to decode before capture. It didn't remove the `views` cross-fade quirk, so I reverted it.

**Considered, not changed:**
- The origin dot is about 20 levels lighter than the cut in its core, and the pin rings are slightly lighter and thinner.
- Each of these is about 1% of a frame's error. They are within measurement noise of the cut's grain, so I left them rather than guess.

## What still differs (honest list)
1. **Static mark differences add up** as the plane fills: picture goes from about 32 dB (B026) to about 30.8 dB (B030). The largest shares are the dashed galleon–yacht column and the yacht's foot/shadow (about 4–6% of the error each; batch-5 elements), then the origin dot and the pins (about 1% each). Everything else is grain spread over the frame.
2. **Batch-5 carry-overs, not changed** because they sit before 157.967 s and batch 6 continues their look:
   - The runabout is about 4 px low, with a filled pin dot where the cut shows a ring and a darker shadow.
   - The green galleon-size highlight shows at full strength from 4725, where the cut has it at about 0.3.
3. **The `views` cross-fade render quirk** (B009 push, B021 tilt): frame bytes vary from run to run on cross-fade frames, by up to about 1 dB. It needs a deterministic image-raster path in the capture. That is a generic player/capture task.
4. **Plane labels** are still STAND-IN decals.
5. **Small sfx** are not separate clips; they play inside the stand-in bed.
6. **Music** is the stand-in bed. The real score is still pending.
7. **B027 wording:** the cut says "to each boat". Hadi's comment #19 queues "to each word", which needs a cloned-voice take; this is out of scope for a faithful rebuild.

## Clip
`~/workspace/your_files/section-zero/B026-030_system_vs_cut.mp4`: cut on top, system below, with the system's own sound. It is 35.8 s, 720×814, and 1073 frames (157.967–193.733 s). The stacking and labels were done with ffmpeg only.
