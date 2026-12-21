# Beats 001–005 (0:00.000–0:20.300): faithful rebuild in the video system

Status: **for Hadi's review** (batch 1 of the rebuild, built 2026-12-09). No polish changes. The target is ChatGPT's current review cut (`Section Zero - Direction - Full Review Cut.mp4`, frames 0–608).

## How it is built

| Part | What | Where |
|---|---|---|
| HTML | Generic compiler `system/compiler/v2/player.html` + `player.js` (format `muse-scene/2`). It knows nothing about Section Zero. | text, in git |
| JSON | `section-zero-b001-005.json`: every placement, pose, motion key, per-element clock (retime), the CRT glow, page turns, prop flights, the curl arrow, the colour grade and the audio timing. | text, in git |
| Assets | 156 files: the prop-free workshop still, prop sprites, CRT glare frames, leaf sprites, voice/sfx stems, the music bed. | local, pinned by sha256 in `section-zero-b001-005.assets.manifest.json` |

- **Look (mix approach, static camera):** the background is the photoreal, prop-free workshop still from ChatGPT's 1D-Approved package (`centered-workshop/wide.webp`). Only never-moving dressing (jars, cloth, brush pot) is in it. Every prop that moves or changes (book, leaves, words, computer screen glow, card, pencil, line) is a separate layer driven by JSON. It has not been re-rendered from the `.blend` yet; that's optional, and only needed if Hadi wants a cleaner plate.
- **No video assets** were used in this batch. Everything is stills, SVG, audio, and JSON motion.
- **Timing:** ChatGPT's later edit moved prop timings away from the 1D-Approved timeline. Each element group carries a measured `clock` map (cut time → source time) in JSON, so the retime lives in JSON.
- **Rebuild steps** (authoring tools, provenance only): `tools/convert_1d_opening.py` reads ChatGPT's `timeline.json` as data, then `tools/assemble_b001_005.py` builds the scene. From now on, the JSON itself is the source of truth.

## Match against the current cut

The comparison covers every frame of the 609. Audio SNR compares the stereo mix against the cut's soundtrack.

| Beat | Time | Picture PSNR mean / worst (dB) | SSIM | Audio SNR (dB) |
|---|---|---|---|---|
| 001 | 0:00.000–0:05.267 | 31.9 / 27.1 (f68, WORDS landing) | 0.949 | 38.5 |
| 002 | 0:05.267–0:09.367 | 31.3 / 28.7 (f191, page turn) | 0.952 | 42.8 |
| 003 | 0:09.367–0:14.100 | 32.1 / 28.8 (f291, ENGLISH exit / arrow) | 0.961 | 41.2 |
| 004 | 0:14.100–0:16.267 | 32.8 / 32.7 | 0.963 | 48.2 |
| 005 | 0:16.267–0:20.300 | 32.7 / 32.2 | 0.963 | 39.7 |

How to read these numbers:

- Around 31–33 dB means the frames look the same on a phone, apart from the items below.
- The floor is set by the cut's own H.264 compression and grain. The static background alone scores about 33.7 dB.
- Per-beat numbers: `section-zero-b001-005.match.json`.

## What does not match yet, and why

1. **Page turns** (B002, about 5.8–7.0 s). The cut's leaves curl and bend, a later OpenCV leaf warp in ChatGPT's `opening.mp4`. The system uses the 1D-Approved flat-leaf sprites with JSON turn keys, retimed to the cut. Timing matches; leaf shape doesn't. **Fix:** a curled-leaf asset (pose sprites or a transparent clip rendered from the `.blend`), with timing in JSON.
2. **CRT "LLM" text** (from 1.3 s). It isn't in the 1D-Approved source; ChatGPT added it later. Muse authored it as an SVG asset (`assets/opening/muse/crt-llm.svg`) on the CRT plane, with a left-to-right reveal in JSON. The letter shapes are close, not identical. **Fix:** replace the SVG with the exact glyph art.
3. **Curl arrow, WORDS to "1, 2, 3…"** (B003, 9.6–11.6 s). Also missing from the source. Muse authored it as a JSON vector path with a draw-on track, plus a head sprite that follows the path. The cut's arrow is a shaded 3D extrusion, so shape and shading are approximate. This is the biggest visible difference. **Fix:** a rendered arrow asset (from Blender, with alpha) or a closer path, with timing in JSON.
4. **ENGLISH exit / "1, 2, 3…" entrance** (9.6–11 s). Retimed by clock, with small residual differences in the hand-off.
5. **Prop flights** (WORDS, NUMBERS, ENGLISH, book open, card, pencil, line). Matched with measured piecewise clocks; residual error is about 1–2 frames on some landings.
6. **Colour grade.** The cut's colour jumps at 8.333 s (frame 250), a seam inside ChatGPT's master. It is reproduced as two JSON grade keys; the residual is about 1/255. Hadi may prefer one grade throughout. That would be a polish change, so it is not made here.
7. **Music bed.** The voice and SFX stems are the original files, placed at measured times (sample-accurate). The 1D-Approved `master-score.wav` is **not** the music in the cut: ChatGPT remixed the audio later (`audio_pass.py`). So the bed asset `assets/opening/muse-derived/score-bed-b001-005.wav` is a **stand-in**: the cut's soundtrack minus the fitted voice and SFX stems. It is flagged in the manifest. **Fix:** swap in the original score stem when found (Hadi or the Drive sources); it's a one-line asset change.
8. **One SFX.** At 10.43 s the cut has a different sound than `sfx-numbers`, so that placement was dropped. The sound itself survives inside the stand-in bed.

## Edit round 2026-12-09 evening (pending Hadi)

- **Item 3 above (curl arrow) is replaced.** It is now one Blender-rendered asset: `assets/opening/muse/curl-arrow-atlas.webp` (32 growth poses, made by `tools/blender/make_curl_arrow.py`). Layer `arrow` → `curl-arrow` (type `atlas`, box 470,415 150×195). In the JSON, `pose` 0→31 runs over 9.6–10.4 s, then `opacity` fades over 11.0–11.5 s. To tweak the arrow, re-render the asset; no JSON change is needed.
- **Bounces.** These are JSON `signals` (type `bounce`) anchored on `cues`: `words-land` 2.3, `numbers-land` 2.9333, `english-land` 7.0 and `count-land` 10.4. Each label's `y`, `stretchX` and `stretchY` tracks add the signal; each shadow's `opacity` and `scale` dip while its word is airborne. The bounce shape (2 hops, each 0.3× the one before) is set by the `height`/`ratio`/`hops`/`gravity` fields.
- **Room / table.** Root layers `room` (`set/room.webp`, clean plate) and `table` (`set/table.webp`, cutout). Change the `table` group's `x`/`y`/`scale` tracks to move or parallax it. The two layers stacked give exactly the old plate (pixel-identical). The fill hidden behind the table is an AI image edit (`set/room-fill-source.png`). The table is only visible when moved, and it should be checked then.
- **`set`.** Blender camera, tabletop corners and plane-to-screen homography, and lights, exported from `Centered-Tabletop-Study.blend` by `tools/blender/export_set.py`. It is a reference for perspective; the player does not read it.
- **Directorial layer.** `objective`, `story`, `units` and `beats` (B001–B107) come from the Doc and ChatGPT's json files. B001–005 list their `visual.layers` (each with a why) and `audio.clips`. Check them with `python3 tools/validate_scene.py system/scenes/section-zero-b001-005.json --film-end 736.033`.
