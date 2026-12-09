# Muse polish — changelog

Base: `section-zero/opening-1d` @ `2e35928`. Review cut: *Section Zero - Direction - Full Review Cut.mp4* (12:16.033, 22,081 frames @ 30 fps).
Nothing here has been applied to the Drive review cut. Each entry stays **pending Hadi's approval** until he signs off on the before/after.

## 2026-12-09 — #6 Beat 009 camera push: smooth speed only — PENDING HADI'S APPROVAL
- **Decision (Hadi, 2026-12-09 14:24 EST):** smooth speed only. No focus blur, no Blender.
- **Scope:** global frames 1098–1169 (0:36.600–0:38.967) only. First and landing frames are the original frames. Frame count and duration unchanged, so nothing downstream shifts. Audio is stream-copied, never re-encoded.
- **Method:** `tools/b009_retime.py`. It measures the existing camera path with frame-to-frame SIFT homographies, then re-samples the same path along one quintic (smootherstep) ease. Each new frame is built from its two neighbouring original frames, warped to the exact in-between position and cross-faded. No new imagery.
- **Measured (same metric, mean grid displacement px/frame at 1280×720):**
  - Before: peak 28.2, largest frame-to-frame speed jump 13.6, 21 jumps > 1.5 (hitch at 0:37.07, surges at 0:37.13, 0:37.40, 0:37.63, 0:37.93).
  - After: peak 15.0, largest jump 1.12, 0 jumps > 1.5. Total camera travel 564.2 → 562.9 (same path).
  - Approved Beat 048 pan (5:00.9 onward, trackable part): largest jump 0.99, 0 jumps > 1.5.
- **Known trade-off:** in-between frames are a blend of two warped neighbours, so very fine detail (stool legs) is slightly softer for a few frames mid-move. Only visible when stepping through frames in my checks; worth Hadi watching at full size.
- **Apply:** `b009_retime.py REVIEW_CUT.mp4 OUTDIR --apply PATCHED.mp4` (re-encodes video at CRF 16, copies audio). Not run on the master yet.
- **Evidence (local to Muse, not in git):** before/after clip 0:34–0:42, speed plot `after/B009_camera_speed_after.png`, `after/B009_measure.json`.

## 2026-12-09 — AUDIT.md correction
- Speedboat label "cut off" note: the cause was Muse's own crop boundary, not a timestamp overlay. Full frame is fine.
