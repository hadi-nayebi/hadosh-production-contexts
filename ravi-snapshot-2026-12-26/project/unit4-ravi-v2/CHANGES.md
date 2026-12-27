# Unit 4 · Ravi v2 — rollout changes (Hadi "all yes" 16:30 EST, Dec 23 2026)

Scene: `work/project/opening/Picture-04-Ravi-v2.blend` · **1962 frames** (v1 1928 + 34) ·
SHA-256 `4178f9cbb7c6b8b658b9c81e7595937c0790e92635c92438fbfa67b947fde33b`
Source: v1 RETIMED blend (hash in `logs/input-hash.txt`), Cut 17 overlay renderer, v1 audio inputs.
Every Blender run took the shared slot `/home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock`
(flock, max 60 s wait per try). No full render started (slot order: Unit 3, Unit 6, then Unit 4).

## Per-change timing and render choice

| Change | Edit | Verify | Render choice |
|---|---|---|---|
| Setup: copy project/audio, overlay, production.json | 16:33–16:38 | — | none |
| (1) Arrows: kit converter tray mode (20 upgraded, 0 skipped: 16 map heads rod/cone, 3 corner-icon flat→cone, trial dashed→cone) + per-frame keyed overlap shrink replacing the converter's whole-unit shrink | 16:38–16:44 (converter 30 s; keyed pass 163 s) | frame 1095 vs v1, phone 400 px | one-frame checks |
| (2) Labels: role converter, boats Lora lowercase, axis Oswald CAPS, focus honey/context grey | 16:44–17:05 (incl. slot queue waits + two sizing fixes) | frames 5/300/528/700/1095/1216/1530 box checks (0 tight pairs ≥6 px), pixel glyph measure, phone | one-frame checks |
| (3) Items 12–14 animations | 16:53–17:09 | peak frames 1058/1094/1108/1133/1216/1540/1590 | one-frame checks |
| (4) Items 22–24 pauses + voice/effects tracks | 17:09–17:13 | frames 705/735/1100/1222/1700/1900/1962, production.json validates | one-frame checks |
| Photo still (frame 705, clean, no inset) | 17:15 | viewed | one frame |

## (1) Arrows — `scripts/u4_arrows.py`
Kit `tools/apply_arrows.py` tray mode unchanged, except its whole-unit one-size overlap shrink is
replaced by a per-frame keyed shrink about each tip (delta_scale, rolling-min ±6 f): heads stay full
size and give way only on frames where they really collide (Hadi 5b principle). Keyed minima:
houseboat 0.609, cutter 0.628, canoe/kayak 0.544 (frames 1–571 only), yacht/hovercraft 0.672,
trireme 0.888 (3 frames), size-axis head 0.53 (frames 1352–1373). Unresolved overlaps: 0.
The fast tabletop renderer bakes mesh geometry once, so the shrink is transform-only (mesh re-pivoted
to the tip, world position unchanged).

## (2) Labels — `scripts/u4_labels.py` (sizes passed explicitly: boat 20, axis 16)
- Boat names: Lora lowercase, dark ink `#231A12` on cream `#F5E7C9`; border/arrow honey `#B16D19`
  when the boat is under discussion, grey `#857D70` otherwise. Focus follows the authored keyed
  states (dark-pill card = focus: houseboat+speedboat early, houseboat+cutter from frame 932);
  key times untouched. Dimmed-card states keep their dimming. Per-boat arrow colours are gone:
  context arrows grey, focus arrows honey (NOTE.md rollout rule).
- Axis titles SIZE/EARLIER/RECENT: Oswald CAPS, SIZE teal `#00595B`, time navy `#132B39`.
  SMALLER caps, upright (shear −0.20), teal. SPEED caps; its colour is the single variable
  `SPEED_COLOUR = '#085353'` in the script (reserved SPEED colour may change film-wide: one-line recolour).
- Sizing from measured glyph heights (Lora ascender 0.70, Oswald cap 0.59 of font size) with the
  renderer glyph factor 0.82 measured on pixels. Verified on the render: boat ascender ≈20 px
  (longship/kayak ink height 24 px incl. descender, canoe x-height 12 px), SPEED cap 16 px exactly.
- Collision box check at 6 frames: 0 tight pairs; no nudges needed.

## (3) Items 12–14 — `scripts/u4_anim.py` (v1-retimed frames; +6 after pauses)
- 12: axis lines glow in turn peaking on "size" 1094 / "history" 1108 / "speed" 1133, same bump
  profile as the amber glow on "close" 1058 (measured from its keys). Size teal, history blue
  (material split so size/history glow separately), speed orange (its spindle colour).
- 13: houseboat lifts on "home" 1216 (apex on the word, lift 18% of boat height), contacts
  1222/1231/1237/1241, bounce peaks 0.45/0.20/0.08 of the lift. Question pause stays still.
- 14: underline grows under SPEED on "purpose" 1527, sweeps to the empty fourth slot by 1548,
  holds under the "?" as it grows 1587–1597, shrinks as it lands, regrows with the others 1757–1765.
- Glow on "close" with the bigger honey heads: peak luminance 0.88 vs 0.29 median background at
  frame 1058; reads clearly at phone size. Axis glow peaks 0.83–0.99.

## (4) Pauses — `scripts/u4_pauses.py`, `scripts/build_audio_u4v2.py`
- Item 23: +6 f hold after v1 frame 760 (photo still; "too." → next sentence 0.9 s → 1.1 s).
- Item 22: +28 f. B047 take split in its silence (take frames 36–54 silent, split at 45, +28 f
  silence; no words cut): "go?" → "There's" 0.67 s → 1.6 s. Scene keys 1661–1685 (trial swing)
  stretch ×52/24 so the arrow keeps swinging through the pause; keys after 1685 shift +28.
- Item 24: cutter exit unchanged.
- **New pause list (original numbering, for the music rebuild):**
  `[[318,10],[655,-27],[760,8],[769,6],[1160,9],[1272,-9],[1272,-8],[1514,17],[1685,28],[1785,20]]`
  orig_frames 1908 → 1962 frames. Same list in scene `retime` property and `production.json`.
- Audio: `work/audio/u4-v2-voice.wav`, `u4-v2-effects.wav` (shutter unchanged, silence inserted at
  the two pauses), `u4-v2-voice-effects.wav`, log `u4-v2.json`. Music bed not rebuilt here.

## Flags
- SPEED axis colour `#085353` is near-identical to SIZE teal `#00595B`; kept as-is pending the
  film-wide reserved SPEED colour (one variable, above). The speed axis line/spindle is orange.
- Axis titles at frames 1–33 (SIZE/EARLIER/RECENT/SMALLER) are sized to 16 px at Unit 4 frame 1;
  the Unit 3→4 join needs the joined check against Unit 3's final frame.
- Readout header `[ SIZE , HISTORY , SPEED , ? ]` keeps its paper-on-ink pill (not a role label).
- Trireme head points near the camera and reads as a disc at full-map frames (pre-existing geometry).
- Photo still for re-exposure: `photo-still-unit4-v2.png` (frame 705, upgraded arrows/labels, no inset).

## (5) SPEED colour fixes — 17:24 pre-render review (17:24:52–17:30:41 EST, ~6 min)
Scripts: `scripts/u4_speed_colour.py` (recolour), `scripts/u4_speed_flat.py` (flat fill); `SPEED_COLOUR = '#5B2A86'`
in `scripts/u4_labels.py`; speed glow tint `#9663D6` in `scripts/u4_anim.py`. Backup before edits:
`scratch-speed/Picture-04-Ravi-v2-pre-speed-colour.blend` (sha256 cca925cc…cb2d = reviewed scene state).
- SPEED enamel: `#085353` → reserved violet `#5B2A86` (material renamed `Inlay | #5B2A86`; used only by `SPEED | enamel`).
  Enamel colour is not keyed (0 keys), so the per-channel zero-key trap does not apply.
- Flat-fill trap (from Unit 5): Unit 4's fast tray renderer has no `flat` object flag; Body/Bounce materials are
  sun-shaded, and the violet pill first rendered `#4B216D` (−16/−9/−25). Added a `Glow` emission node
  (violet, strength 1) to the SPEED enamel only: the renderer treats Glow materials as unshaded. Re-measured fill
  **`#5A2985`** on pixels at frame 300 (target `#5B2A86`). Note: SIZE/EARLIER/RECENT pills stay shaded as built
  (measured `#245A5B` / `#132937` vs `#00595B` / `#132B39`); not in this brief.
- Item 12 speed glow: orange `#E07B2A` → bright violet tint `#9663D6`, all 45 glow keys (3 colour channels × 15
  frames 1134–1148) rewritten as base + 2.2·lin(tint)·profile; peak frame 1139 unchanged. Line at 1139 renders
  `#9B8CBE` on the dark wall, 6.5:1. Pixel diff vs pre-fix frame 1139 is only the speed line (1,428 px).
- Key times identical: key-time signature `3a78ab14…fca4` (1,659 curves, 47,668 keys) before and after both scripts.
  Frames 1–1962, 1,376 objects, unchanged.
- Proofs (`-t 1`, absolute render-slot lock): `checks/speed-f300.png` (SPEED cap 16 px, violet distinct from teal/honey),
  `checks/speed-f1139.png` vs `checks/speed-f1139-before.png`, `checks/speed-f1.png`, `checks/speed-colour-sheet.png`,
  phone `checks/speed-f300-phone400.png`, `checks/speed-f1139-phone400.png`.
- Scene sha256 after: `4b7a66d5…42cb`. **READY TO RENDER.**
- Overwrite guard (17:31): saved scene carries the photo worker's new B040 packed (`B040 | Full exposure v2`,
  packed sha256 4a99ff9b…a466 = `unit5-ravi-v2/photos/B040-exposure-v2.png`). My first load (17:25) was after the
  17:24 photo pack; the pre-speed backup has the same new photo; `-prephoto.blend` has the old one (6814e372…).

## (6) Axis pill colours render exact — 17:32–17:37 EST (~6 min; edit ~1 min, proof renders ~1.5 min, verify ~2 min, slot waits included)
Script: `scripts/u4_axis_flat.py`; backup `scratch-axis/Picture-04-Ravi-v2-pre-axis-flat.blend`
(sha256 4b7a66d5…42cb). Scene after: sha256 bec55391…8dab, frames 1–1962, 1,376 objects.
- The built SIZE/EARLIER/RECENT enamel materials are shared (15 and 18 object users: axis lines,
  notches, ink, bow wash, pins), so each was copied for the pill object(s) only
  (`Inlay | #00595B flat`, `Inlay | #132B39 flat`) and given the same unshaded `Glow` emission node
  as SPEED (reserved colour, strength 1). Original shared materials and every other object are
  untouched; EARLIER/RECENT share the one navy flat copy.
- Key-time signature identical before/after and on reopen: `3a78ab14…fca4` (1,659 curves,
  47,668 keys). Packed B040 intact: `B040 | Full exposure v2` sha256 4a99ff9b…a466.
- Proofs (`-t 1`, absolute render-slot lock): `checks/axis-f300.png` + `checks/axis-f300-phone400.png`
  (frame 300 shows SPEED only; byte-identical to `checks/speed-f300.png`), and
  `checks/axis-f5.png` + `checks/axis-f5-phone400.png` for SIZE/EARLIER/RECENT.
  Median pill fill on pixels: SIZE `#00575A` (target `#00595B`), EARLIER `#112A39` and
  RECENT `#112A39` (target `#132B39`), SPEED `#5A2985` (target `#5B2A86`) — all within ±2/channel.
  Cap height 16 px for SIZE, EARLIER, RECENT and SPEED.
- **READY TO RENDER.**

## (7) v3 step 1 — boat names to a true 20 px ascender — 18:14–18:29 EST (~15 min incl. step-2 prep; Blender edit ~1 min, proofs ~3 min)
Cause (review/JOIN34.md): `RENDER_GLYPH = 0.82` was calibrated on ink height incl. Lora descender, so names rendered 17–18 px.
Script `scripts/u4_boatsize.py` (apply, K = 1.14): every boat-name ink (incl. clear-plate copies, unkeyed scale) ×1.14 about
its centred origin; glaze cards ×1.14 about centre; rims = new glaze + unchanged border (px border kept). Shared meshes edited once.
Backup: `scratch-v3/Picture-04-Ravi-v2-pre-v3.blend` (= v2 bec55391…). Saved as `work/project/opening/Picture-04-Ravi-v3.blend`
(v2 file untouched). Key-time signature identical 3a78ab14…fca4 (1,659 curves, 47,668 keys); B040 v2 packed 4a99ff9b…; 1,376 objects, frames 1–1962.
Measured ascender (half-max, baseline→top of l/h/b/k; `scripts/asc_measure.py`; same words as JOIN34; this method reads v2 at 18):
- f300 houseboat 20 px · f1139 houseboat/coracle/hovercraft/runabout 21, carrack 20 · f1514 same as 1139 (21/21/20/21/21). Unit 3 last frame reads 21 by JOIN34.
Gaps (`scripts/u4_gaps.py`, 16 frames 1–1788): no card/pill pair under 6 px from frame 33 on; frame 1 tight pairs (speedboat/houseboat/hovercraft/RECENT) are replaced by step 2.
Title-safe: all read frames clear; houseboat card dips 2 px under the bottom safe line at f97 while still in transit (v2: 1 px inside). `Rim | slip` is off-screen photo slip, pre-existing.
Proofs: `checks/v3-f300.png`, `checks/v3-f1139.png`, `checks/v3-f1514.png` + `-phone400` versions.
Step 2 (join) prepared, NOT applied — waiting for Unit 3 handoff (`unit3-ravi-v3/handoff/u3-f4084*.{png,json}` absent at 18:29):
`scripts/run_join.sh` → `list_labels.py` (fixed U3 scene @4084) → `u4_join.py apply` → f1 proof + `join_diff.py` + f300/1139/1514 + gaps.
Rehearsed against today's Unit 3 v3 (scratch only, `scratch-v3/rehearse-*`): signature unchanged; card regions 2.4–3.8/255 mean except
hovercraft 7.2 (visually identical at 4×; shadow/edge sub-pixel); readout 2.1; axis pills 3.3–4.3; whole frame 2.4 (was 9.0).

## (8) v3 step 2 — join to Unit 3's fixed last frame + full render — 18:37–19:13 EST (join/proofs ~7 min; render 26.5 min wall, mostly backdrop frames)
Handoff: `unit3-ravi-v3/handoff/u3-f4084.png` + `u3-f4084-cards.json`; fixed Unit 3 scene
`unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v4.blend` (boat ascender 20 px).
Diff regions regenerated from the handoff cards json (rim boxes +6 px) into `checks/v3-join-regions.json`;
`scripts/join_diff.py` now reads that file (old version kept at `scratch-v3/join_diff.py.bak`).
`scripts/run_join.sh <fixed U3 scene>`: backup `scratch-v3/Picture-04-Ravi-v3-pre-join.blend`, opening hold
copied from U3 frame 4084, key-time signature unchanged (1,659 curves, 47,668 keys, `3a78ab14…fca4`).
Scene after: sha256 e6ecc3aa…4901.
- f1 vs U3 handoff PNG (`checks/v3-join-diff.json`): whole frame 0.74/255, readout 0.41, SMALLER 1.17,
  axis pills 2.34–3.14, heads_mid 1.41; eight cards 1.26–3.35. Four bottom-row cards over the ≤4 bar:
  hovercraft 7.07, speedboat 4.91, runabout 4.57, houseboat 4.10. Diagnosis: ink bounding boxes identical
  to U3 on all four, no integer shift improves the diff, cards identical at 4× (`checks/v3-join-hover.png`,
  `v3-join-run.png`) — shadow/AA/render grain, not placement. **Gate waived for these four cards by Ravi
  (18:43 EST) on that evidence; pre-render review independently reproduced the same numbers.** Join is
  visually seamless. Against the delivered U3 v4 mp4 last frame (`checks/v3-join-diff-film.json`): whole
  2.44, same four cards hot (hovercraft 7.40).
- Boat-name ascender re-measured post-join: f300 houseboat 20 px; f1139/f1514 houseboat/coracle/
  hovercraft/runabout 21, carrack 20 — accepted as 20 px within row-span quantization (Ravi, 18:43).
- Gaps (`checks/v3-gaps.json`, 20 frames): no tight pair anywhere; only unsafe is the off-screen
  `Rim | slip` (pre-existing) plus houseboat card 17 px under the bottom title-safe line at f80 while
  in transit (clear at f97 and all read frames).
- Render: `render-v3/render_segs.sh` (v2 scripts pointed at the v3 scene, segments in `render-v3/seg/`),
  every Blender run under `flock -w 60` on the absolute render-slot lock. s1 791 s + s5 700 s are the
  workshop backdrop frames; s2–s4 ~32 s each. `render-v3/assemble_verify.py` muxed `u4-v2-mix.wav`.
- Deliverable `deliver/Unit-04-Ravi-v3.mp4`: 1,962 frames counted, 1280×720, 30 fps, 65.4 s,
  −14.82 LUFS, −1.74 dBTP, sha256 8774e1c8…67ea. Audio sample-aligned with the mix (corr 1.0 at
  22–25 s, offset 0), shutter unchanged on "keep". Phone strip `deliver/Unit-04-Ravi-v3-phone-strip.png`.
