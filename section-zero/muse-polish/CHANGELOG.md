# Muse polish — changelog

Base: `section-zero/opening-1d` @ `2e35928`. Review cut: *Section Zero - Direction - Full Review Cut.mp4* (12:16.033, 22,081 frames @ 30 fps).
Nothing here has been applied to the Drive review cut. Each entry stays **pending Hadi's approval** until he signs off on the before/after.
Rule: every fix lands as JSON for the video system (see README). Python/OpenCV outputs are visual references only.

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
