# section-zero/muse-polish

This branch (`muse/section-zero-polish`) is owned by **Muse** (Hadi's assistant, "Ravi"). It is separate from ChatGPT/Codex's work on `section-zero/opening-1d`, and nothing is pushed to that branch or to `main`.

- **Base commit:** `2e35928a19bd3673af55a205a3292cd97a2cf620` ("Restore both Direction language reveals and remove river effects"), the tip of `section-zero/opening-1d` on 2026-12-08 04:51 UTC.
- **Reference cut:** *Section Zero - Direction - Full Review Cut.mp4* (Drive `1J58Q0n5RBjmZ6C7s0Ny1NGmpLBzTovR3`), MD5 `9302c465ab6e107fee6fce15a5380913`, 12:16.033, 22,081 frames at 30 fps.

## The rule (Hadi, 2026-12-09): the deliverable is the video SYSTEM

- A **video-agnostic HTML compiler** (`system/compiler/`) reads scene JSON and draws every frame. It contains no Section Zero logic.
- **Every decision lives in the JSON:** placement, timing, animation curves, speed, camera moves, styling, labels, stems, shadows. The JSON points to `assets/`.
- **If it is not in the JSON, it doesn't exist.**
- Assets are static only: images, textures, 3D models, fonts and audio. No baked animated video plates for anything whose motion or camera is a decision.
- The MP4 is only a headless capture of the HTML (`system/capture/capture.py`).
- No Python/OpenCV pixel patches as deliverables. Anything made that way (`tools/b009_retime.py`, the Beat 018 OpenCV mock-ups) is a **visual reference only**.
- This branch will be linked in the video description, so it must hold the **whole video** this way, end to end.

## Scope (set by Hadi, 2026-12-09)

- **Rebuild:** the entire current cut, 0:00–12:16.033 (Beats 001–107), as compiler + JSON + assets.
- **Polish fixes:** only 0:00–9:23.833 (Beats 001–086). The video is almost done, so this is minor polish, with no restructuring.
- **Beats 087–107** (text calculator onward) are rebuilt faithfully as they are now, ready for later iteration.

## Working rules

1. Nothing outside `section-zero/muse-polish/` is changed on this branch. `section-zero/opening-1d` and `main` are never touched.
2. Each beat has a faithful `scenes/beat-NNN.json`. A proposed fix is a separate `scenes/beat-NNN.polish.json`, pending Hadi's approval until he signs off on the before/after.
3. Narration and score audio are never regenerated. Wording changes are listed as voice takes for Hadi's cloned voice.
4. Google Doc comments are replied to and resolved only after Hadi approves the result.

## Files

- `REBUILD_PLAN.md`: inventory, target structure, beat map for all 107 beats, effort estimate, blockers and risks.
- `system/compiler/compiler.html`, `compiler.js`: the generic compiler. Open `compiler.html?scene=/scenes/beat-018.json` from a local web server rooted at `system/`.
- `system/capture/capture.py`: headless capture to MP4.
- `system/scenes/beat-018.json`: Beat 018, faithful rebuild. `beat-018.polish.json`: proposed galleon fix (pending).
- `system/scenes/beat-009.camera.json`: approved Beat 009 look, recorded as a JSON camera curve (not renderable until the 3D scene exists).
- `system/scenes/assets.manifest.json`: sha256 pins for the binary assets (not in git yet, see REBUILD_PLAN.md B3).
- `CHANGELOG.md`: decisions and status per item.
- `AUDIT.md`: beat-by-beat audit of Hadi's comments.
- `tools/b009_retime.py`: **visual reference only** (OpenCV preview of the Beat 009 look). Not part of the system.
