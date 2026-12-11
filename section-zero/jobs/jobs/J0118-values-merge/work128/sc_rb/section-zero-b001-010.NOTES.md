# section-zero-b001-010.json — notes (Beats 001–010, 0:00.000–0:48.667)

Built by Muse 2026-12-09/10 (batch 2 = Beats 006–010). Awaiting Hadi's review. Not pushed.
Beats 001–005 are pixel-identical to the approved `section-zero-b001-005.json` (every frame 0–608 checked, and the audio 0–20.29 s is bit-identical). That file stays as the approved batch-1 record. This file supersedes it for work from now on.

## Where each decision lives
- **Assets** (`assets/opening/...`): ChatGPT's 1D-Approved package images, sequences and voice takes, unchanged. New:
  - `review-source/dialogue-with-contacts.flac`: the ChatGPT narration+contacts stem. Used only for the B006 line, because its separate take is not in any local package.
  - `review-source/voice-10-revised.wav`: the revised B010 take that is in the cut.
  - `muse-derived/score-bed-b006-010.wav`: **STAND-IN**. It is the cut soundtrack minus the fitted stems.
  - `muse-derived/upright-transformer-warm.webp`: the lettering at full lamp warmth. The JSON fades it in to 16%.
  - `muse-derived/standin/*.webp`: **STAND-INS** lifted from the review cut. They are the lamp bulb (unlit and lit), the glazed canoe/yacht/galleon plaques, the selected yacht plaque and the motor-yacht print. The cut uses art that is in no local package. Each one should be replaced by a rendered asset.
- **JSON — editorial:**
  - B006–B010 `written` holds the narration, the on-screen text and a note on the B007 wording.
  - B006–B010 `visual.layers` lists each layer with its why.
  - B006–B010 `audio.clips` lists the clips; `status` is filled in.
  - The U02 camera rule is updated.
  - New inferred text carries "draft: needs Hadi".
- **JSON — rendering:**
  - Root layers, back to front: room, table, **camera**, **title**, computer, **lamp**, crt-text, crt-light, book, words, numbers, english, count, arrow, writing, **tray**, **teaching**. The new layers are in bold.
  - Each prop root holds its whole 0–48.667 s timeline as per-beat windows.
  - Layer `clock`s map film time to the 1D authoring time:
    - a 17-frame lag from B006;
    - a 6-frame hold at 31.133–31.333;
    - then a 23-frame lag;
    - a 10-frame end hold at 48.333–48.667.
  - The `teaching` clock also keeps the cut's small retime wobble over 38.97–39.73 s, for faithfulness.
  - The **Beat 009 push** is in the shared track `camera-push-pose`, one key per frame from 1098 to 1169. It picks the view of ChatGPT's Blender-rendered camera passes (`views` layers with `interpolate: blend`). The room pass carries per-view homographies.
  - The **computer** during the push is driven by `x/y/scale/angle` keys. They carry it out of frame the way it leaves in the approved push frames.
  - The **tray** gets `x/y/stretch` keys: the cut's tray is about 61% of the 1D render, and grows back to the 1D overhead framing by pose 42.
  - The grade gains a third key (G3) after the landing.
- **Generic player** (`compiler/v2/player.js`): new features are `views` (blend + homography warp), `mask`, `motionPath` segments and `follow {views}`. `follow` is generic but no longer used by this scene. Nothing in the player is specific to Section Zero.
- **Authoring provenance:** `tools/assemble_b006_010.py`. It is run once and writes JSON only. It uses the measurement files `tools/data_b009_push_pose_fit.json` and `tools/data_b009_computer_approved.json`. From here on, the JSON is the source of truth.

## Beat 009 camera push
- The look Hadi locked is even speed, the same first frame (1098) and landing frame (1169), and the same length. The system pose curve is one smooth rise and fall of on-screen speed: smootherstep plus two degree-7 terms, with zero speed and acceleration at both ends.
- It is fitted so the tray framing follows the approved frames. Measured on the system render:
  - Per region (book, table, tray), frame-to-frame speed is smooth, with blips of about 2 px at frames 1139 and 1143, where neighbouring views cross-fade.
  - A whole-frame single-homography measure reads a max jump of 4.6 px (approved preview 1.9, cut 13.65). That measure is inflated because the computer, book and room move on different planes.
- **Route deviation:** this uses ChatGPT's rendered stills along its own 1D camera path, plus a JSON pose track. It does **not** use a GLB 3D layer: the room is a photo with no geometry, so there is nothing to export.
- The cut's push was made by a later ChatGPT build whose camera path differs slightly. Mid-move, the system's background, book and computer sit a little differently from the approved frames. The tray framing matches within a few px through 0:38.0. The first and landing frames match.

## Honest differences vs the cut (B006–B010)
1. **B006 voice** comes from the ChatGPT narration+contacts stem (ncc 0.994). No separate take exists locally.
2. **B007 audio**: the cut has a ~1 s word patch at 28.4–29.4 s that is in no local take. Only the stand-in bed carries it, so B007 audio measures lowest.
3. **B007 narration**: the cut says "the transformers that researchers at Google built". The Doc line stored in the JSON differs. This is noted in the beat's `written.narration_note`.
4. **Music** is a stand-in bed derived from the cut. A real score candidate exists: ChatGPT's `workshop-score.mp3`, which aligns at 0 / −0.2 s. It is not placed yet.
5. **Lamp bulb** and the **glazed plaques / motor yacht** are stand-ins lifted from the cut.
6. **Warm TRANSFORMER lettering** is approximated by a 16% warm overlay.
7. **B009 push** mid-move layout differs, because the camera path differs (see above). The background blur also differs.
8. **CRT "LLM" glyphs** before 22.3 s are the known batch-1 gap. They cost about 2 dB.
9. Sub-frame and 1–2 frame differences remain in the "1, 2, 3…" pulse, the yacht-selected cross-fade (~47.6 s) and the 4 swell (~44.6 s).
