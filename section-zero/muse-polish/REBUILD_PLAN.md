# Section Zero: rebuild plan for the video system

Status: **proposal, pending Hadi's approval.** Written by Muse on 2026-12-09.

## The rule

The deliverable is the **video system**, not an MP4:

- A **video-agnostic HTML compiler** reads scene JSON and draws each frame.
- **Every decision lives in the JSON.** That covers placement, timing, animation curves, speed, camera moves, styling, labels, stems and shadows.
- The JSON points to `assets/`. Assets may be static images, textures, 3D models, fonts and audio only.
- The MP4 is only a headless capture of the HTML.
- "If it is not in the JSON, it doesn't exist."

The following are **not allowed as deliverables**:

- baked animated video plates
- Python/OpenCV pixel patches
- retimed frame passes

Scope:

- The rebuild covers the **whole current cut**: 0:00–12:16.033, Beats 001–107. Beats 069 and 070 are archived and absent from the cut.
- **Polish fixes** apply to 0:00–9:23.833 (Beats 001–086).
- Beats 087–107 are rebuilt **faithfully as they are now**, ready for later iteration.
- Narration and score audio stay exactly as recorded and are referenced as audio assets.

## 0. Progress (batch by batch, five beats at a time; Hadi reviews each batch)

| Batch | Beats | Status |
|---|---|---|
| 1 | 001–005 (0:00.000–0:20.300) | **APPROVED by Hadi 2026-12-09 21:49.** `system/scenes/section-zero-b001-005.json`. Picture 31.3–32.8 dB PSNR per beat, audio 38–48 dB SNR. Open items in `section-zero-b001-005.NOTES.md` (page-turn leaf curl, curl arrow, CRT glyphs, stand-in music bed). |
| 2 | 006–010 (0:20.300–0:48.667) | **Built 2026-12-10 (overnight), awaiting Hadi's review.** `system/scenes/section-zero-b001-010.json` (extends batch 1; 001–005 unchanged). B009 push = JSON pose track over ChatGPT's rendered camera views (not GLB: room has no geometry). Numbers, stand-ins and differences in `section-zero-b001-010.NOTES.md`. Clip: B006-010_system_vs_cut.mp4. |
| 3 | 011–015 (0:48.667–1:21.267) | **Built 2026-12-10 (overnight), awaiting Hadi's review.** `system/scenes/section-zero-b001-015.json` (extends batch 2; 001–010 unchanged, verified). Picture 33.6–34.9 dB average per beat, audio 65.8–76.0 dB. Player gains generic `cord` and `sweep`. Stand-ins and differences are in `section-zero-b001-015.NOTES.md`. Clip: B011-015_system_vs_cut.mp4. |
| 4 | 016–020 (1:21.267–2:01.433) | **Built 2026-12-10 (overnight), awaiting Hadi's review.** `system/scenes/section-zero-b001-020.json` (extends batch 3; 001–015 unchanged, verified). B018 faithful from the 1D trial nodes (checked against beat-018.json). Arrow growth and era-tag timing keyed in JSON. Numbers, stand-ins and differences in `section-zero-b001-020.NOTES.md`. Clip: B016-020_system_vs_cut.mp4. |
| 5 | 021–025 (2:01.433–2:37.967) | **Built 2026-12-10 (overnight), awaiting Hadi's review.** `system/scenes/section-zero-b001-025.json` (extends batch 4; 001–020 unchanged except the "[8]" card in B020's last 11 frames). Tilt = JSON pose track over ChatGPT's registered tilt stills (no generic perspective layer needed: the plane marks are screen-space paths from a measured homography). Player gains generic node `grade`, path `fill`, stroke `dash`. Picture 31.9–32.6 dB average per beat, audio 79 dB. Stand-ins and differences in `section-zero-b001-025.NOTES.md`. Clip: B021-025_system_vs_cut.mp4. |
| 6 | 026–030 (2:37.967–3:13.733) | **Built 2026-12-10 (overnight), awaiting Hadi's review.** `system/scenes/section-zero-b001-030.json` (extends batch 5; 001–025 unchanged, verified). Projections, arrows, pulses, canoe/kayak and moves are re-authored in JSON from cut measurements (no package). B030 plays ChatGPT's take 30, as the cut does. Player unchanged. Picture 30.8–32.0 dB average per beat, audio 59–75 dB. Differences in `section-zero-b001-030.NOTES.md`. Clip: B026-030_system_vs_cut.mp4. |
| 7 | 031–035 (3:13.733–3:58.000) | **Built 2026-12-10 (overnight), awaiting Hadi's review.** `system/scenes/section-zero-b001-035.json` (extends batch 6; 001–030 unchanged, verified). The word map (chips, rays, capsules, coloured rays, guides, slide) and the B033 flash/print are re-authored in JSON from cut measurements (no package). The 14 chips are STAND-IN crops of the cut, and the print shows the system's own frame. B034–B035 (start of U04) are still the flat oblique tray, so no 3D was needed. B032–B033 voice has no clean take (heard through the bed). Player unchanged. Picture 26.7–29.8 dB average per beat, audio 62–68 dB. Differences in `section-zero-b001-035.NOTES.md`. Clip: B031-035_system_vs_cut.mp4. |

## 1. How the current cut is made (inventory)

| Source | What it is | Can it reproduce the current cut? |
|---|---|---|
| `section-zero/index.html` + `video.json` + `direction.json` on `section-zero/opening-1d` @ `2e35928` | Generic "Quadrillion player": 835×469, 127.567 s, older hook line | **No.** It is the early 1D build. |
| `Section-Zero-1D-Approved-Editable.zip` (Drive) | Real HTML/JSON project: `timeline.json` with tracks and curves, `.blend` scenes (Workshop-Assets, One-Number-Workshop, Stoneware-Tray, Transformer, …), per-beat WAVs, `camera.json` per shot | Covers only 0–120.5 s, with **different art** from today's cut (a sailboat instead of the motor yacht, serif labels). Mean abs pixel difference vs the cut at B018 is about 17/255. |
| `direction/full-review/*.py` + `restored-review.md` | The 12:16 review cut is a **chain of Python/OpenCV/PyAV passes over earlier MP4 masters**: opening master (frames 0–9136), houseboat-to-house master, "prior" revisions, plus repair, restore and handoff scripts. Beats 069/070 were cut, which shifts the clock 12.8 s after 7:32.600. | This is the shortcut route Hadi rejects. Used here only as a description of the current state. |
| Later Drive ZIPs (Straight-Up, Vector-space, Workshop-3D-flower, 3D-continuation, grounded-computer, computer/Direction chain, Text-Calculator-Editable, Full Review Source, Cost and Phrase Source) | Mostly patch scripts plus MP4 inserts, with some editable scenes | Mostly unexamined beyond listing. They may contain usable 3D/JSON source for later ranges. |

**Conclusion:** there is no single source today that renders the current cut. The cut itself is the only complete reference. The rebuild therefore treats the review cut as the **target to match** and re-authors each beat as JSON.

## 2. Target structure (on this branch)

```text
section-zero/muse-polish/system/
  compiler/compiler.html     # generic page: ?scene=<json>  (no Section Zero logic)
  compiler/compiler.js       # generic layer types, curves, bindings, camera
  capture/capture.py         # headless capture: scene JSON -> MP4 (records only)
  scenes/beat-NNN.json       # faithful rebuild of each beat
  scenes/beat-NNN.polish.json# proposed fix for that beat (only where a polish item exists)
  scenes/film.json           # (to come) ordered list of beats + audio track = the whole video
  scenes/assets/...          # static images, textures, glTF models, fonts, audio
```

### Compiler features

These already exist in `compiler.js`:

- **Layer types:** image (anchor, scale, opacity, inset face box, drop shadow), line (outline, highlight, reveal, end cap), arrow (shaft, head, outline, size).
- **Value forms:** constants, keyframe tracks (`hold`, `linear`, `ease`, `smootherstep`, `bezier:`), `bind` to another layer's anchor, and `add`. So a stem can follow the label and marker without code.
- **Camera:** a 2D camera with x, y and zoom tracks.

To add as beats need them, each still generic:

- `plane` layer: a homography or perspective plane, for the oblique tray in Beats 022–035.
- `scene3d` layer: three.js with glTF models, line arrows and labels, with camera eye, target, FOV and a `progress` track along a path.
- `text` layer: font asset with string, size and colour.
- `audio` entry in `film.json`.
- `film.json` sequencing.

## 3. Proof slice: Beat 018 (1:36.733–1:44.700, frames 2902–3141)

`scenes/beat-018.json` rebuilds the beat entirely from JSON plus 5 static images:

- a tray still with the moving actors removed
- the galleon label sprite
- the size-marker sprite
- two pressed-impression sprites

The JSON drives the following:

| Element | What the JSON controls |
|---|---|
| Label | descent and ride, as keyframes measured from the cut |
| Marker | travel left and then right |
| Arrows | left and right lengths and sizes, as JSON vectors |
| Brass pickup stem | reveal over time, with a yoke cap, bound label→marker |
| Thin size tick | fade-out |
| Impressions | timed fade-ins |
| Label shadow | the soft drop shadow |

Faithful-render match versus the review cut, over all 240 frames, after a headless capture:

| Measure | Value |
|---|---|
| Whole-frame PSNR | mean **37.2 dB** |
| PSNR in the moving region (x 440–1120, y 340–530) | mean **32.6 dB**, worst **28.6 dB** (frames 2910–2915, the brass pickup drop, which is approximated) |
| Mean abs error in that region | **2.8/255** |
| For scale: one wrong-position frame vs the right one | about 27 dB |

The fix is in `scenes/beat-018.polish.json`. **It is pending Hadi's approval.** The JSON differs from the faithful version only in:

- **Label size and placement:** the label scales to 0.76 as it lands, and its face bottom sits about 9 px above the marker. Wood shows above and below the label before the rail.
- **Shadow:** the soft drop shadow is unchanged.
- **Stem:** the leader stem is **amber** `[236,163,38]` with a dark outline, bound from label bottom-centre to marker top. The teal and brass yoke is removed, and the stem is drawn above the label shadow.

There is a before/after clip (proposed on the bottom, plus a half-speed replay) in Muse's files: `B018_json_before_after.mp4`.

## 4. Beat 009 camera push (Doc comment #6): LOOK APPROVED 2026-12-09

Hadi approved the *look* produced by `tools/b009_retime.py`: an even-speed push, the same first and landing frames, frames 1098–1169, same length. That script is a **visual reference only**. The look is now recorded as a JSON camera curve in `scenes/beat-009.camera.json`: `progress` 0→1 with a single `smootherstep` ease between the existing start and landing poses.

**It cannot be rendered yet.** The push moves through the photoreal 3D workshop, so it needs the 3D scene (blocker B2 below).

## 5. Beat map for all 107 beats

Each range is classified as follows:

- **2D**: reproducible with the current compiler, static stills and sprites.
- **2.5D**: needs the generic `plane` layer.
- **3D-simple**: three.js lines, labels and simple models. Fully JSON-driven and realistic to match.
- **3D-photoreal**: the Blender-rendered workshop or low-poly rooms. Needs glTF assets and is a fidelity risk.

| Beats | Time | What is on screen | Class | Doc comments in this range |
|---|---|---|---|---|
| 001–008 | 0:00.000–0:36.433 | Photoreal workshop room, desk, CRT, book, floating 3D words (WORDS, ENGLISH, NUMBERS, TRANSFORMER), soft camera drifts; 006/008 cut to the blurred tray close-up | **3D-photoreal** (blocker B2) | Doc #1, #2, #3, #4, #5, #7/8 (Beats 001, 003, 007) |
| 009 | 0:36.433–0:43.967 | Push from room down onto the top-down tray | **3D-photoreal** for the push (frames 1098–1169), then 2D | Doc #6 (look approved, JSON curve recorded) |
| 010–021 | 0:43.967–2:09.367 | Top-down tray on the blurred desk: number line, ship sprites, labels, name tags, ruler, brass rule, arrows, impressions, cards, vectors `[8, −5]` | **2D** (proven by B018) | Doc #10 (012/015), **#11 B018 galleon (fix ready, pending)**, #12 (021) |
| 022–035 | 2:09.367–3:58.000 | Camera tips to an oblique tray; 2D plane graph in perspective (axes, arrows from one centre, ship sprites, label chips) | **2.5D** (the opening camera tilt in 022 is 3D) | Doc #13 (030), #14 (031) |
| 036–048 | 3:58.000–5:07.933 | Tray tilts, speed axis rises, 3D arrows with labels in front of a blurred window room; 048 travels to the computer | **3D-simple** arrows over a **static** blurred-room backdrop image, but 036 and 048 camera travel through the room are **3D-photoreal** (B2) | Doc #15 (036), #16 (037), #17 (038), #18 (043) |
| 049–050 | 5:07.933–5:24.900 | Dark space, framed photo insets of the workshop, arrows lift out | **3D-simple** + static photo images | Doc #19 (049) |
| 051–086 | 5:24.900–9:23.833 | Dark vector space: coloured line arrows, axis labels, wireframe vessel icons, house sprites, clusters, regroupings, faceted language atlases (English/Spanish…, boat/barco) | **3D-simple** | Doc #20–#32 (051–086) |
| 087–105 | 9:23.833–12:00.233 | Dictionary and token panels, text-calculator panels with word chips, the boatness arrow fan, neighbourhood insets, 12,288 dimensions | **2D panels + 3D-simple** fan (rebuild as-is) | none in polish scope (#21 B105, #33 B088 deferred) |
| 106–107 | 12:00.233–12:16.033 | Pull back from the screen into a low-poly computer room, then a low-poly river with a boat | **3D (low-poly)**: needs the room and river models (B2) | none (rebuild as-is) |

## 6. Effort estimate

**This is an ESTIMATE, not a commitment.** Hours are Muse working hours, and Hadi's review time is not included.

| Work | Estimate |
|---|---|
| Compiler extensions (`plane`, `scene3d` with three.js/glTF, `text`, `film.json`, audio) | 15–30 h |
| 2D beats 010–021, about 12 beats at 1–2 h each (measure, cut sprites, author tracks, match) | 15–25 h |
| 2.5D beats 022–035, 14 beats at 2–3 h | 30–45 h |
| 3D-simple 036–105, about 66 beats at 2–4 h (camera matching is the slow part) | 130–260 h |
| 3D-photoreal and low-poly 001–009, 036/048 travel, 106–107 | 40–80 h, **only once B2 is resolved** |
| Assembly, sync with the existing audio, full-length capture, QA vs the cut | 10–20 h |
| **Total** | **roughly 240–460 h** |

Polish fixes come on top of the rebuild, at about 1–3 h each. Wording fixes also need new voice takes.

It is a large job. The 2D proof shows the method works, but the 3D ranges are most of the film.

## 7. Blockers and decisions for Hadi

- **B1**: DECIDED 2026-12-09 16:55: yes, export the `.blend` files with scripts disabled. Original notes: **source files and the security check.** Muse's local checkout of `section-zero/opening-1d` failed an automatic safety check, so Muse has not run any ChatGPT-authored code (the player, `render.py`, the patch scripts). Muse is also not using ChatGPT's `.blend` files yet. Decision needed: may Muse open and export the `.blend` files from the Drive ZIPs to glTF, with Blender's script auto-run off? If not, the 3D scenes must be modelled again from reference frames.
- **B2: the photoreal 3D workshop**: DECIDED 2026-12-09 17:06 (mix: static shots = photoreal still + JSON props; camera moves = GLB layer + JSON camera). Original notes:
  - Blender is **not installed** on Muse's machine.
  - A real-time three.js scene will not match the current Cycles-rendered lighting exactly, even with baked light textures, which count as static assets.
  - Options:
    - (a) accept a close-but-not-identical real-time look
    - (b) allow static pre-rendered **stills** per camera pose, with JSON 2D camera moves only where no parallax is visible
    - (c) accept rebuilding the room as a stylised scene
  - Muse cannot make the Beat 009 push renderable until this is decided.
- **B3: binary assets.** Muse's GitHub route accepts UTF-8 text only. The PNG, glTF, font and audio assets cannot be pushed through it. For now `scenes/assets.manifest.json` pins each asset by sha256. Options:
  - Hadi adds the `assets/` folder himself (or with Git LFS)
  - Muse stores them in Drive and references them there
  - another route that allows binary commits
- **B4: voice takes.** Any wording fix Hadi chooses (e.g. #1, #10) needs new takes in Hadi's cloned voice. Muse has no access to that voice service.
- **B5: B018 galleon fix:** approve or adjust (size 0.76, gap about 9 px, 4 px amber stem).

## 8. Risks

| Risk | Detail |
|---|---|
| Fidelity | 3D-simple beats can match closely only after camera matching. Exact pixel equality with the patched cut is not the goal: the JSON becomes the new truth. |
| Text rendering | Fonts must be shipped as assets. Browser text antialiasing differs slightly from the cut. |
| Capture | Capture speed is about 7–8 frames/s at 1280×720 headless, so the full 22,081 frames take roughly an hour per full pass. |
| Audio | The cut's audio track is used as one asset for the faithful rebuild. Any retime must keep the beat lengths. |
| Parallel edits | ChatGPT's `section-zero/opening-1d` stays untouched. If Hadi edits there in parallel, the reference cut used here could drift. |
