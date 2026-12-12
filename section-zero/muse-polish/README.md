# section-zero/muse-polish

This branch (`muse/section-zero-polish`) is owned by **Muse** (Hadi's assistant, "Ravi"). It is separate from ChatGPT/Codex's work on `section-zero/opening-1d`, and nothing is pushed to that branch or to `main`.

- **Base commit:** `2e35928a19bd3673af55a205a3292cd97a2cf620` ("Restore both Direction language reveals and remove river effects"), the tip of `section-zero/opening-1d` on 2026-12-08 04:51 UTC.
- **Reference cut:** *Section Zero - Direction - Full Review Cut.mp4* (Drive `1J58Q0n5RBjmZ6C7s0Ny1NGmpLBzTovR3`), MD5 `9302c465ab6e107fee6fce15a5380913`, 12:16.033, 22,081 frames at 30 fps.

## The rule (Hadi, 2026-12-09): the deliverable is the video SYSTEM

- A **video-agnostic HTML compiler** (`system/compiler/`) reads scene JSON and draws every frame. It contains no Section Zero logic.
- **Every decision lives in the JSON:** placement, timing, animation curves, speed, camera moves, styling, labels, stems, shadows. The JSON points to `assets/`.
- **If it is not in the JSON, it doesn't exist.**
- **Three-way split (Hadi, 2026-12-09):** (1) `assets/` = any audio, video, image, visual or audio effect, including GLB models exported from Blender, music and sound effects; (2) JSON = every decision about how those assets appear, move, time, light and sound; (3) HTML = a video- and task-agnostic compiler. Generic reusable abstractions (scene containers, layer types, easing, a generic 3D/GLB layer, camera rig) may live in the HTML, nothing specific to Section Zero.
- Video assets are allowed, including **pre-rendered clips without backgrounds** (transparent: WebM VP9 alpha or PNG sequence rendered from Blender with alpha), layered by the compiler. Their placement, in/out points, timing and any retime live in the JSON. Where motion can be described in JSON instead, JSON is preferred.
- Blender `.blend` files are kept only as source provenance. Their embedded Python scripts are never run by the system.
- The MP4 is only a headless capture of the HTML (`system/capture/capture.py`).
- No Python/OpenCV pixel patches as deliverables. Anything made that way (`tools/b009_retime.py`, the Beat 018 OpenCV mock-ups) is a **visual reference only**.
- This branch will be linked in the video description, so it must hold the **whole video** this way, end to end.

## Edit rule (Hadi, 2026-12-09)

**Any change to the video is applied only by (a) re-rendering or replacing an asset, or (b) adjusting the JSON. Nothing else.** No edits to the compiler for one video, no pixel patches on rendered output, no hand-edited MP4s.

## Look: the mix approach (Hadi, 2026-12-09 17:06)

- **Camera holds still** (for example the wide workshop in Beats 001–005): a photoreal Blender-rendered **still background** (rendered without any props that animate) is an image asset. All props, animations, reflections and page turns sit on top, driven by JSON.
- **Camera moves** (for example the Beat 009 push, Beats 036 and 048): the exported GLB in the generic 3D layer, with the camera path in JSON.

## Scope (set by Hadi, 2026-12-09)

- **Rebuild:** the entire current cut, 0:00–12:16.033 (Beats 001–107), as compiler + JSON + assets.
- **Polish fixes:** only 0:00–9:23.833 (Beats 001–086). The video is almost done, so this is minor polish, with no restructuring.
- **Beats 087–107** (text calculator onward) are rebuilt faithfully as they are now, ready for later iteration.

## Working rules

1. Nothing outside `section-zero/muse-polish/` is changed on this branch. `section-zero/opening-1d` and `main` are never touched.
2. Each beat has a faithful `scenes/beat-NNN.json`. A proposed fix is a separate `scenes/beat-NNN.polish.json`, pending Hadi's approval until he signs off on the before/after.
3. Narration and score audio are never regenerated. Wording changes are listed as voice takes for Hadi's cloned voice.
4. Google Doc comments are replied to and resolved only after Hadi approves the result.

## Assets are part of the deliverable (Hadi, 2026-12-10)
- This branch is the final deliverable (linked in the video description): HTML compiler + scene JSON + `system/scenes/assets/`. Every binary the scene JSONs reference is committed here at the exact path the JSON uses, so the video builds completely from this branch. Google Drive ("Hadosh Studio - Muse") is only Muse's workspace for rendering and working copies.
- `system/scenes/*.assets.manifest.json` pins each asset by sha256.
- Assets marked `STAND-IN` in the JSON/manifest (cut-outs lifted from the review cut) are placeholders, to be replaced with clean, high-quality assets in the final round.
- Intentionally NOT on this branch: the stand-in music beds (`assets/**/muse-derived/score-bed-*.wav`) and all sound-effect clips (`sfx-*.wav`, `tray-impact.wav`). They are being removed in the final round (Hadi, 2026-12-10) — the soundtrack is clean voice takes + the real score only. The scene JSON still references them until the final-round audio pass removes those clips, so the soundtrack is incomplete on this branch until then.

## Files

- `system/compiler/v2/VARIANTS.md`: **A/B variants** (Hadi 2026-12-11 21:29) — a stretch can hold several versions (`variants` in the scene JSON: fork/rejoin beat, one inline option = the timeline, other options = complete containers with own transcript/audio/caption/picture). The live player offers them (3-2-1 countdown before the fork, "watch the other version" at the rejoin, `?alt=group:option` links); final render plays the inline default only. First group: `system/scenes/section-zero/alt-b040.json`.
- **Batch 1, Beats 001–005 (for Hadi's review):** `system/scenes/section-zero-b001-005.json` (the scene), `.NOTES.md` (match numbers + what does not match yet), `.match.json`, `.assets.manifest.json` (sha256 of the 156 local binary assets). Open `system/compiler/v2/player.html?scene=/scenes/section-zero-b001-005.json` from a local web server rooted at `system/`.
- `system/compiler/v2/`: compiler v2 (format `muse-scene/2`, DOM-based, generic): node types group / image / sequence / atlas / video / path; per-subtree `clock` retime; motion, reveal, blur, turn, pose, draw and motion-path tracks; animated colour grade; JSON audio list.
- `system/capture/capture2.py`: headless capture of a v2 scene to MP4. Picture from `player.html`; sound rendered offline by `compiler/v2/audio.js` (`MuseAudio.renderOffline`), the same Web Audio graph the live player plays, so the mix exists only once.
- `tools/audio_mix_reference_ffmpeg.py`: reference test only (independent ffmpeg re-implementation of the mix, to cross-check audio.js).
- `system/scenes/opening-1d-source.json`: ChatGPT's 1D-Approved opening converted to `muse-scene/2` (provenance input for the batch-1 scene).
- `tools/convert_1d_opening.py`, `tools/assemble_b001_005.py`: one-off authoring tools (read ChatGPT's timeline as data; never run ChatGPT code). `tools/match_frames.py`, `tools/beat_match.py`, `tools/make_manifest.py`: measurement and manifest tools.
- `REBUILD_PLAN.md`: inventory, target structure, beat map for all 107 beats, effort estimate, blockers and risks.
- `system/compiler/compiler.html`, `compiler.js`: the generic compiler. Open `compiler.html?scene=/scenes/beat-018.json` from a local web server rooted at `system/`.
- `system/capture/capture.py`: headless capture to MP4.
- `system/scenes/beat-018.json`: Beat 018, faithful rebuild. `beat-018.polish.json`: proposed galleon fix (pending).
- `system/scenes/beat-009.camera.json`: approved Beat 009 look, recorded as a JSON camera curve (not renderable until the 3D scene exists).
- `system/scenes/assets.manifest.json`: sha256 pins for the binary assets (committed under `system/scenes/assets/`).
- `CHANGELOG.md`: decisions and status per item.
- `AUDIT.md`: beat-by-beat audit of Hadi's comments.
- `tools/b009_retime.py`: **visual reference only** (OpenCV preview of the Beat 009 look). Not part of the system.
