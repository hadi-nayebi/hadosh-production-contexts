# U5-PHOTO-REEXPOSE (Unit 5 F12), Dec 26 2026

Two print photos in Unit 5, now wired in `unit5-build/spec/photo.json` (backup of old file in `before/`):

- **Memory 01 (B033 print)**: the Unit 3 GEN re-exposure already reviewed right way (U3-PHOTO-REEXPOSE-2), `work/u3-photo-reexpose/` (capture frame 2966 of Unit 3 GEN c05). Same picture Unit 3 (locked) shows. Not re-rendered.
- **Memory 02 (B040 print)**: re-exposed from the real Unit 4 GEN C1 build `unit4-build/Picture-04-GEN-c01.blend` (sha eb1a4de36cb5, saved 17:08) by `photo_reexpose_u4.py`, which reuses the Unit 3 method (derive_capture_frame on shutter blades = children of Flash; rig hidden via unit3 hide_rig; blend never saved).
  - Capture frame **697** on the current Unit 4 build = **688** on the retimed Unit 4 (manifest field capture_frame_retimed_1950). Derived from the blend's own evaluated dump in `unit4-build/dump-gen-c01/` (the script refuses if dump sha != blend sha). Blade coverage per frame is in the manifest.
  - Sign proof: `B007 | LANGUAGE MODELS` render-visible, 8/8 bbox corners in frame, 289/303 of its letter vertices unoccluded. Looked at the final still by eye: the sign reads clearly, centred behind the labels and the arrow fan on the tray.
  - Images: `B040-exposure-final.png` (1280x720, kit preset samples) and `B040-exposure-draft.png` (512x288, samples 1); `manifest-B040.json` binds blend sha, frame, camera, rig, sign proof, image shas.

## Logs
- `reexpose.log` (OK line), `reexpose-run1-refused.log` (first run refused: my occlusion test sampled bbox points, and a text sign's bbox is mostly gaps between letters, so 21/45 measured letter coverage, not occlusion; fixed to rays to the letters' own vertices).
- `probe_spec.log`: both prints pass kit/photo_apply.validate_spec, image shas match manifests, no v7 capture referenced; three bad specs refused by name.
- `dryrun.log`: Unit 5 dry run PASS after the change. `props_images.log`: props library prints = materials `Print / B033-exposure.png` / `Print / B040-exposure.png` (v7 dump surfaces `Memory 01 • the tray`, `Memory 02 • speed`).

## For the reviewer
- MIN_UNOCCLUDED 0.5 is my own threshold (refuse only when most letters hidden), not from a reference; the still was also judged by eye.
- The prints[] entries carry `name` (+ `gen_frames`) beside the photo_apply keys; the applier must strip them (probe does). No Unit 5 build has applied them yet: apply after the chunk blend that shows each print is built (Unit 3 pattern, apply-after-build).
- If the Unit 4 picture at the capture instant changes before Unit 4 lock (e.g. C1 must-fixes), photo 02 must be re-exposed; the manifest sha binding makes a stale print detectable.
