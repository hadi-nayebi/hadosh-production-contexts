# REV-U2-FLIGHT-APEX — shortcut (narrow)

Review 06:11–06:16 EST, Dec 25, 2026. No Blender/ffmpeg/full CI; probe under
flock cpu.lock nice 15, reads unflocked. Probe:
unit2-build/scratch/rev-u2-flight-apex/probe.py (own composition/projection
from live spec layout/anim, post-CAM-RIG; FIX1 keys dump for bounces).

## What holds (independently recomputed)
- Rises exactly as claimed: 81.9 / 83.1 / 82.2 / 82.2 / 82.2 / 82.2 / 83.1 px,
  apex_i 7/6/6/6/6/6/6, origin top_y 125.2–133.5, x in frame.
- Scale 0.03 at launch -> 1.0 at apex -> 1.0 at landing, all 3 axes, all 7.
- Landing + bounces: evaluated spec-vs-FIX1 max diff over land..land+40 is
  3e-8..2e-6 (decimation floor); landing spot/frame unchanged.
- Round-trip PASS as claimed; dropped-flight known-bad caught by
  validate_spec ('intended U2-FLIGHT-APEX entry missing/not applied/flights
  differ'), live spec problems [].
- U2-103 collision clear 22.2 px as claimed (origin vs yacht box + 70 px).

## Why shortcut
Check I measures the flight ORIGIN, never the element. At apex the card is
full size (scale 1.0) and its top is head px above the origin (bound_box
measured in Blender, unit2-ravi-v1/logs/apply_u2v1.txt FLY lines). Element
top at apex (origin_top_y - head):
U2-12 -11.8, U2-38 -58.5, U2-40 -14.4, U2-41 -6.4, U2-60 +4.6,
U2-62 -16.4, U2-64 -63.5 px. Six of seven cards are cut by the frame top
around apex (4–9 frames each with top < 6 px, head scaled by grow);
U2-60 sits 4.6 px from the edge. That is the corner-drop defect class the
inventory rows name ("cut by the frame edge"; fix = "per-asset origin +
world-space Z apex that stays in frame").

Root cause: v1 fits() held FULL-SIZE corners in frame on every frame, even
while growing from a dot — correctly diagnosed — but the fix dropped fits()
entirely instead of scaling the corners by the grow factor per frame. At
apex scale is 1.0, so the fit there is real, and rise>=80 + element-in-frame
cannot both hold from the current launch origins (e.g. Rank galleon needs
launch origin y_px >= head 197 + 6 + rise 83 = 286; it launches at 216.6).

## Right way (redo U2-FLIGHT-APEX-2)
Per-asset origin lowered on the dictionary page (kit/origins precedent) so
both hold: rise >= 80 px AND element top >= 6 px inside the frame on every
flight frame, element extent = bound-box head scaled by the grow factor.
Check I measures element top (head as spec data with its source), not only
origin; known-bad = the current origin-only spec must FAIL the new check.
Landing spot/frame and bounces unchanged; pre-launch held location keys and
the round-trip intended window move with the new origin explicitly.
