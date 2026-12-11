# Muse polish — changelog

Base: `section-zero/opening-1d` @ `2e35928`. Review cut: *Section Zero - Direction - Full Review Cut.mp4* (12:16.033, 22,081 frames @ 30 fps).
Nothing here has been applied to the Drive review cut. Each entry stays **pending Hadi's approval** until he signs off on the before/after.
Rule: every fix lands as JSON for the video system (see README). Python/OpenCV outputs are visual references only.

## 2026-12-10 — FINAL ROUND: Beats 001–035 (0:00–4:00.145), PENDING HADI'S REVIEW
- **Scene:** `system/scenes/section-zero-b001-035.final.json`, built only by scripts and reproducible byte for byte:
  - `tools/final_round_fixes.py` builds the motion stage from the batch-7 record.
  - `tools/integrate_final.py` adds the assets, audio, the B007 clock and the snapshot.
  - The batch-7 file `section-zero-b001-035.json` is kept unchanged as the record.
- **Motion and defect fixes (JSON only),** F01–F09 and F99 in `section-zero-b001-035.final.NOTES.md` and `.final.fixlog.json`:
  - B009 keyboard no longer swings over the tray.
  - Teaching-clock stutters moved to still moments.
  - The 'anything' setting tool is one continuous move.
  - Exits fade before the tray rim.
  - No splice brightness jumps (one grade per shot).
  - The received counter is smooth.
  - D2–D8 pops, ghosts, steps and jitter are fixed.
  - Runabout position and pin ring; the galleon highlight is at 33%.
  - Emphasis pulses on spoken names (new generic player signal `pulse`).
  - Every remaining stop-start is rebuilt as one continuous move.
  - New smoothness check in the validator: 0 hits.
- **Assets remade by Muse (asset swaps)** in `system/scenes/assets/opening/muse/final/`:
  - bulb (cold and lit)
  - LANGUAGE MODELS sign and its warm version (final wording, approved)
  - LLM screen
  - motor-yacht print
  - five glazed word tags ("anything" in sans; serif alternative on disk for Hadi)
  - re-inked [8, −5] badge glyphs
  - cream recap clasp
  - three plane labels (bigger canvases, boxes in JSON)
  - 14 word-map chips with real alpha
  - No stand-in art is left in Beats 001–035.
- **Audio:**
  - Voice is one clean file per line; music is the real score only. No stand-in beds, sound effects or stems.
  - The new B007 take (approved) and the new B032/B033 takes are placed.
  - Voice −1 dB. True peak −1.2 dBFS, voice a median 13.8 dB above the score, no clicks.
  - `player.html` plays the same mix through Web Audio (fades and gain keys; tested headless).
- **B007 is 2.145 s longer.** A root clock holds the still moment after LANGUAGE MODELS lights up, so the sign and lamp land on "language models" and Google lands on "Google". Everything after B007 is shifted in JSON (later visuals by 64 frames). The scene is now 4:00.145.
- **B033 print** shows the final scene's own frame (new chips and labels): `snapshot-6322.webp`.
- **Still open:**
  - B033 "Now, back to the tray." has no clean take yet (requested from ChatGPT); its slot is left free.
  - "anything" sans or serif (Hadi).
  - Known `views` cross-fade render quirk at batch-grouping boundaries (frames 1150/4600/6570/7053 in batch-7 numbering).
- **Checks:** validator 0 errors; 40-frame identity pixel-identical; render and before/after on Drive review-clips.

## 2026-12-10 (overnight) — Batch 7: Beats 031–035 rebuilt in the video system — PENDING HADI'S REVIEW
- Scene: `system/scenes/section-zero-b001-035.json` (0:00–3:58.000). It extends batch 6. Nothing before 193.733 s changes: Beats 001–030 audio is sample-identical, and picture identity is in the NOTES. `section-zero-b001-030.json` is kept as the batch-6 record.
- `two-numbers`: the ceramic boats, thick arrows, pulses, dashed rows and tints fade out at the B031 lead-in. The plane names return to full strength and glide to their word-map places.
- New `word-map` layer:
  - The vessel words as chips with thin rays, leaders and points; seven new words arrive one by one (B031, comment #14).
  - The canoe/kayak and canoe/hovercraft capsules (B032).
  - The teal houseboat and amber speedboat rays with running arrowheads (B034).
  - The size guides, the speedboat pulse and the speedboat's slide, with its amber ray following (B035).
- New `snapshot` layer: the shutter flash and the print that shrinks to the corner and slides away (B033–B034).
- No package art exists for this section: the 14 chips are labelled STAND-IN crops of the cut. The print shows the system's own frame 6258. Every line, colour and time is measured on the cut (`tools/data_b031_035_*.json`).
- Splice brightness steps are stage-grade keys. The `word-map` node grade undoes the cut grade baked into the measured colours.
- Audio: ChatGPT's dialogue stem for B031, B033 and B034–B035 (ncc 0.995–0.998). The B032–B033 lines (about 196.4–212.4 s) have no clean take in any package, so they are heard through the STAND-IN bed `score-bed-b031-035.wav`. The real score is not placed.
- Player unchanged. Validator 0 errors.
- **Copied defects (built before Hadi's 09:59 rule, not yet fixed):** D1–D9 in the NOTES, covering splice grade keys, a one-frame name pop, a stop-start glide, a capsule ghost trace, a stuttering slide, print jitter, the flash bump, possible ray-handover pops, and the bed carrying the cut's audio. Each comes with frames, JSON node and fix.
- Match: picture 28.3–29.8 dB average per beat, except B033 at 26.7 dB (flash and motion-blurred print shrink, 6260–6287, worst 19.6 dB). Audio 62–68 dB. Differences and self-review: `system/scenes/section-zero-b001-035.NOTES.md`.

## 2026-12-10 (overnight) — Batch 6: Beats 026–030 rebuilt in the video system — PENDING HADI'S REVIEW
- Scene: `system/scenes/section-zero-b001-030.json` (0:00–3:13.733). It extends batch 5. Nothing before 157.967 s changes. Beats 001–025 audio is byte-identical, and picture identity is verified in the NOTES; only the known `views` cross-fade render quirk shows. `section-zero-b001-025.json` is kept as the batch-5 record.
- `two-numbers` gains, all in JSON:
  - The B026 projections: the size line drawn again, the runabout ring, the solid galleon–yacht column and the yacht–runabout row.
  - The B027 arrows from the centre to the galleon, yacht and runabout, with the origin dot.
  - The B028 canoe and kayak, each with a shadow, leader and pin.
  - The B029 kayak/canoe arrows, the dimming, the yacht's arrow redrawn and the yacht's 14% swell.
  - The B030 pin pulses and the dashed pair ellipse.
- This section has no editable package either. Its layout and timing are re-authored from measurements on the cut (`tools/data_b026_030_measured.json`).
- Art: ChatGPT's kayak and shadows, unchanged; ChatGPT's canoe still cropped to the hull.
- Audio: ChatGPT's dialogue stem with the cut's offsets for B026–B029; B030 uses ChatGPT's separate take 30, as the cut does (ncc 0.998). STAND-IN bed `score-bed-b026-030.wav`; real score not placed.
- The cut's splice brightness steps (frames 5368, 5617, 5637, 5724–5726) are stage-grade keys.
- No new stand-in art. Player unchanged.
- Match: picture 30.8–32.0 dB average per beat (worst 30.69 dB; no frame below 30.5), audio 59–75 dB. Differences and self-review: `system/scenes/section-zero-b001-030.NOTES.md`.

## 2026-12-10 (overnight) — Batch 5: Beats 021–025 rebuilt in the video system — PENDING HADI'S REVIEW
- Scene: `system/scenes/section-zero-b001-025.json` (0:00–2:37.967). It extends batch 4. Beats 001–020 audio is bit-identical (0–121.4333 s); picture identity check in the NOTES. `section-zero-b001-020.json` is kept as the batch-4 record.
- Only change before 121.433 s: the galleon's "[8]" card fades in over B020's last 11 frames (3632–3642), as in the cut.
- New `two-numbers` layer: ChatGPT's registered tilt stills driven by a JSON pose track (the tray tilts toward the viewer), the grid, size axis, history axis, dashed size column and "recent" row, half-plane tints, the ceramic canoe and galleon, the motor yacht and runabout with pins and shadows, and the axis labels. New `coordinate-tags` layer: [8] → [8, −5] and the risen tag. New `teaching-handoff` wrapper fades the overhead tray out as the camera tilts.
- The Dec-3-evening 2D section has no editable package (MP4s only): its layout is re-authored in JSON from measurements on the cut.
- The cut's splice brightness steps are stage-grade keys from 121.4167 s.
- Audio: ChatGPT's clean dialogue stem in two clips (ncc 0.996). STAND-IN bed `score-bed-b021-025.wav`; real score not placed.
- STAND-INs: the three plane labels (decals lifted from the cut). Motor yacht = crop of ChatGPT's `yacht.png`; tag plates Muse-drawn to ChatGPT's design.
- Player (generic only): node `grade`, path `fill`, stroke `dash`. Validator: beat layers may name any node in the layer tree.
- Match: picture 31.9–32.6 dB average per beat (worst 23.9 at the tilt start; 31.5+ everywhere else), audio 79.1–79.8 dB. Differences and self-review: `system/scenes/section-zero-b001-025.NOTES.md`.

## 2026-12-10 (overnight) — Batch 4: Beats 016–020 rebuilt in the video system — PENDING HADI'S REVIEW
- Scene: `system/scenes/section-zero-b001-020.json` (0:00–2:01.433). It extends batch 3. Beats 001–015 audio is bit-identical (0–81.2667 s); picture identity check in the NOTES. `section-zero-b001-015.json` is kept as the batch-3 record.
- `teaching-surface` gains ChatGPT's 1D size-line nodes: wooden size guide and index arrow, the three size stations, the `c. 1600` era tag, the B018 trial (galleon label riding on the marker, faithful), the order register and reader, the leaf/key cards, keeper and ribbon.
- Cut-only motion keyed in JSON: the index arrow grows with the size it points at (new `ordinal-index-grow` scale track); the era tag unfurls earlier and faster (node clock). Teaching clock extended with measured skips at 96.95, 103.98, 111.78 s and an end hold.
- Beat 018: faithful, from the 1D trial nodes; checked against `beat-018.json` (label within 0–1 px of the cut). `beat-018.polish.json` stays out of the main scene.
- Audio: B018 plays the revised take that is in the cut (silence-cropped by `sourceStart`); B016/017/019/020 play the 1D takes (ncc 0.985–0.998). STAND-IN bed `score-bed-b016-020.wav`; real score not placed.
- STAND-INs: re-used glazed plaques, selected-yacht plaque and motor yacht (station sizes/offsets measured). No new stand-in art.
- Player unchanged. Generic tool `translate_1d_nodes.py` now bakes 1D `stationIndex`/`stationProgress` into x keys (no effect on earlier batches).
- Match and differences: `system/scenes/section-zero-b001-020.NOTES.md`.

## 2026-12-10 (overnight) — Batch 3: Beats 011–015 rebuilt in the video system — APPROVED BY HADI 2026-12-10 09:46 EST ("good and clean")
- Scene: `system/scenes/section-zero-b001-015.json` (0:00–1:21.267). It extends batch 2. Beats 001–010 stay pixel-identical (every 3rd frame 0–1458 checked) and their audio is bit-identical (0–48.667 s). `section-zero-b001-010.json` is kept as the batch-2 record.
- `teaching` now carries ChatGPT's whole 1D teaching surface, with all of its timeline in one entry:
  - the name-tag loop;
  - the clear slip lifting the plaques away;
  - the 2/4/8 glints;
  - the folding brass rule and ticks;
  - the comparison cards;
  - the canoe/galleon trade;
  - the "anything" setting tool.
- The `teaching` clock is extended with measured holds and skips at 56.133, 64.0 and 71.667 s, and an end hold from 79.767 s. Pairs up to 48.667 s are unchanged.
- Audio:
  - B011 plays the revised take that is in the cut. B012–B015 play the 1D takes (ncc 0.997–1.000).
  - Gains are fitted, and times are sample-exact.
  - The music is a STAND-IN bed `score-bed-b011-015.wav`. The real score is not placed.
- STAND-INs:
  - The comparison cards re-use the batch-2 glazed plaques and motor yacht.
  - New: `anything-word-glazed.webp`, lifted from the cut.
- Player (generic only):
  - New `cord` node type (a loop of string between two layers) and new `sweep` track (glint band mask).
  - ChatGPT's 1D-only `stationTransfer`, `jawTravel` and `opposedLight` are converted to plain x and opacity keys by `tools/translate_1d_nodes.py`.
- Match: picture 33.6–34.9 dB average per beat (worst 27.5–34.6), audio 65.8–76.0 dB. Differences and self-review: `system/scenes/section-zero-b001-015.NOTES.md`.

## 2026-12-10 (overnight) — Batch 2: Beats 006–010 rebuilt in the video system — PENDING HADI'S REVIEW
- Scene: `system/scenes/section-zero-b001-010.json` (0:00–0:48.667). This one file extends the approved Beats 001–005. Every frame from 0 to 608 is pixel-identical to the approved render, and the audio from 0 to 20.29 s is bit-identical. `section-zero-b001-005.json` is kept as the approved batch-1 record.
- New root layers:
  - `camera`: the B009 push. It uses ChatGPT's Blender-rendered camera passes as `views`, and the shared JSON track `camera-push-pose` sets the pose.
  - `title`: the TRANSFORMER lettering, plus a warm overlay.
  - `lamp`: the bulb. STAND-IN art.
  - `tray`.
  - `teaching`: the rule, the vessels, the plaques, 2/4/8 and the 4→yacht lookup.
- Existing layers extend their timelines through B010. Their clocks were measured from the cut: a 17-frame lag, a 6-frame hold at 31.133 s, then a 23-frame lag and a 10-frame end hold.
- **Beat 009 push (Hadi-locked look):** the per-frame pose is in the JSON. On-screen travel is one smooth rise and fall, with zero speed at frames 1098 and 1169. The first and landing frames are the same as the cut's.
  - The curve is fitted so the tray framing follows the approved frames.
  - The computer's exit is keyed in x/y/scale/angle, measured from the approved frames.
  - Route deviation: rendered stills plus a JSON pose, not a GLB. The room has no geometry.
- Player (generic only): new `follow {views}` option. It is not used by this scene.
- Editorial: B006–B010 layers, clips, on-screen text and status are filled in, with inferred text marked "draft: needs Hadi". U02 gets a camera rule.
- Self-review fixes and the remaining differences are in `system/scenes/section-zero-b001-010.NOTES.md`.

## 2026-12-09 21:49 — Numbers clock straightened — APPROVED BY HADI
- `numbers` group `clock` in `section-zero-b001-005.json`: the bent 13-knot retime (5x too fast, then near-freeze 2.2–2.7 s) replaced by one straight run [0,0]→[2.9333,3.4]. Numbers emerge ~2.47 s and grow steadily to land on `numbers-land`. JSON only. Residual: mid-flight ~0.1 s behind the cut.
- Hadi approved Beats 001–005 (words landing approved earlier the same evening).

## 2026-12-09 (evening) — Batch 1 edit round: bounce, curl arrow asset, room/table split, readable JSON — APPROVED BY HADI 21:49 (room AI-fill still to be checked if the table ever moves)
- **Bounce (JSON only):** scene `signals` `words-bounce`, `numbers-bounce`, `english-bounce`, `count-bounce` (type `bounce`: first hop 20–24 px, each next hop 0.3x, 2 hops, gravity 2400 px/s²) and `cues` `words-land` 2.3, `numbers-land` 2.9333, `english-land` 7.0, `count-land` 10.4. Each word's `y` adds the hop height, `stretchX/stretchY` add a subtle squash at each contact (−8 % / +5 %), each shadow's `opacity`/`scale` dips while the word is in the air. Start times and rest positions unchanged; settling ends ≤0.35 s later than before.
- **Curl arrow (one asset):** `assets/opening/muse/curl-arrow-atlas.webp` rendered in Blender 4.2.23 by `tools/blender/make_curl_arrow.py` (32 growth poses, glossy teal ribbon + head, transparent). Layer `arrow` / `curl-arrow` (type `atlas`) picks the pose over 9.6–10.4 s and fades 11.0–11.5 s. `arrow-head.svg` and the JSON-drawn path are no longer used. Future tweaks = re-render this asset only.
- **Room / table split (assets):** `assets/opening/muse/set/room.webp` (clean plate: no work table; hidden floor, back table legs, stools filled) and `assets/opening/muse/set/table.webp` (table cutout, alpha) by `tools/make_room_table.py`. Root layers `room` then `table` (a prop with its own x/y/scale). room+table reproduces the old plate exactly (identical pixels). The fill comes from an AI image edit of the plate (`room-fill-source.png`); `.blend` has no room geometry, so not a Blender render.
- **Readable JSON:** `tools/tidy_scene.py`: one entry per prop with its whole timeline; root layers named room, table, computer, crt-text, crt-light, book, words, numbers, english, count, arrow, writing; `_readme`; `set` section (Blender camera/tabletop/lights, `tools/blender/export_set.py`); directorial layer `objective`, `story`, `units`, `beats` (B001–B107; layers only B001–005). Validator `tools/validate_scene.py`.
- Player (generic): `signals` + additive track form `{base, add:[{signal,out,gain}]}`; `atlas` layer type.

## 2026-12-09 — Batch 1: Beats 001–005 rebuilt in the video system — FOR HADI'S REVIEW
- `system/scenes/section-zero-b001-005.json` (compiler v2, `muse-scene/2`) reproduces 0:00.000–0:20.300 of the current cut, no polish changes. Per beat PSNR 31.9 / 31.3 / 32.1 / 32.8 / 32.7 dB, audio SNR 38–48 dB. Details and open mismatches: `system/scenes/section-zero-b001-005.NOTES.md`.
- No video assets used. Muse-authored assets: `crt-llm.svg`, `arrow-head.svg` (text); stand-in music bed `score-bed-b001-005.wav` (derived from the cut, flagged).

## 2026-12-09 — Video system proof slice: Beat 018 in HTML + JSON
- Added the generic compiler (`system/compiler/`), headless capture (`system/capture/capture.py`) and `REBUILD_PLAN.md` (all 107 beats).
- `system/scenes/beat-018.json` rebuilds Beat 018 from JSON + 5 static images. Match vs the review cut over 240 frames: whole-frame PSNR 37.2 dB mean; moving region 32.6 dB mean, worst 28.6 dB (brass pickup drop, approximated); mean abs error 2.8/255.

## 2026-12-09 — #11 Beat 018 galleon label and stem — PENDING HADI'S APPROVAL
- `system/scenes/beat-018.polish.json`: label scales to 0.76 as it lands, sitting about 9 px above the marker, so wood shows above and below it before the rail. Same soft drop shadow. **Amber** leader stem bound from label to marker (replaces the teal/brass yoke).
- The earlier OpenCV mock-ups (`B018_101.5_compare_v6`) are visual references only.

## 2026-12-09 — #6 Beat 009 camera push: smooth speed only — APPROVED (2026-12-09)
- **Approved by Hadi 2026-12-09:** the LOOK of the smooth-speed preview (hitch at 0:37.07 gone, same start and landing frames, same length). The approval covers the look only. It is to be re-implemented as a JSON camera curve: `system/scenes/beat-009.camera.json` (progress 0→1, one smootherstep ease, frames 1098–1169). Renderable once the 3D workshop scene exists (REBUILD_PLAN.md B2).
- `tools/b009_retime.py` below is a **visual reference only**, not a deliverable, and is never applied to the master.
- **Decision (Hadi, 2026-12-09 14:24 EST):** smooth speed only. No focus blur, no Blender.
- **Scope:** global frames 1098–1169 (0:36.600–0:38.967) only. First and landing frames are the original frames. Frame count and duration unchanged, so nothing downstream shifts. Audio is stream-copied, never re-encoded.
- **Method:** `tools/b009_retime.py`. It measures the existing camera path with frame-to-frame SIFT homographies, then re-samples the same path along one quintic (smootherstep) ease. Each new frame is built from its two neighbouring original frames, warped to the exact in-between position and cross-faded. No new imagery.
- **Measured (same metric, mean grid displacement px/frame at 1280×720):**
  - Before: peak 28.2, largest frame-to-frame speed jump 13.6, 21 jumps > 1.5 (hitch at 0:37.07, surges at 0:37.13, 0:37.40, 0:37.63, 0:37.93).
  - After: peak 15.0, largest jump 1.12, 0 jumps > 1.5. Total camera travel 564.2 → 562.9 (same path).
  - Approved Beat 048 pan (5:00.9 onward, trackable part): largest jump 0.99, 0 jumps > 1.5.
- **Known trade-off:** in-between frames are a blend of two warped neighbours, so very fine detail (stool legs) is slightly softer for a few frames mid-move. Only visible when stepping through frames in my checks; worth Hadi watching at full size.
- **Reference preview only:** `b009_retime.py` made the preview clip Hadi approved. It will not be applied to the master; the JSON curve replaces it.
- **Evidence (local to Muse, not in git):** before/after clip 0:34–0:42, speed plot `after/B009_camera_speed_after.png`, `after/B009_measure.json`.

## 2026-12-09 — AUDIT.md correction
- Speedboat label "cut off" note: the cause was Muse's own crop boundary, not a timestamp overlay. Full frame is fine.
