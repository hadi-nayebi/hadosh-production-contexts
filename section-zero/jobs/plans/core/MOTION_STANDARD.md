# MOTION_STANDARD: one speed and easing range per kind of move

Video-agnostic baseline for every unit of every video. Source: Hadi 2026-12-20 23:15: "consistency across speeds… identify bad camera movements, bad visual animations, random motion variables, things moving in an unnatural way… visible through the JSON or the Blender rendering."
Measured basis: the live Units 1–4 JSON at 7ad9797f526. That is 710 tracks and 804 continuous moves, sampled at film frames with the player's own easing (`~/workspace/scratch/u1u4lock/motion-audit/audit.py`).
Stage units: 1280×720 stage px, ×1.5 for 1080p. Speeds are the peak of a move unless stated otherwise.

| Kind | Measured now (p10 / median / p90) | Standard | Ease |
|---|---|---|---|
| Camera move (views pose, shared camera, 3D eye) | 0.03 / 0.27 / 2.2 s; linear per-frame starts | ≥1.5 s per move. One continuous path per shot. Speed never steps by more than ×1.5 between frames. | Zero speed at both ends: `["trapezoid",0.25]`, or `spline` with first and last keys at rest. Never `linear` from or to rest. |
| 2D object glide (x/y) | peak 12 / 86 / 519 px/s; median by unit U1 128, U2 36, U3 87, U4 70 (×3.5 spread) | 0.6–1.2 s per move. Peak 60–180 stage px/s (90–270 at 1080p). Exits off frame ≤400 px/s. | `standard` in-out. A prop that lands uses the unit's declared landing signal, such as a bounce. |
| Rotate | 11 / 25 / 219 °/s | 15–45 °/s, ≥0.4 s | `standard` |
| Scale emphasis | 0.07 / 0.7 / 6.8 per s | ≤ ±12 % per move, ≥0.25 s. Squash only from a declared bounce signal. | `smooth`, or the signal itself |
| Fade in/out | 0.17 / 0.53 / 1.3 s | 0.35–0.6 s. Under 0.2 s only for a declared cut or flash, such as the camera-shutter capture. | `smooth` |
| Reveal / wipe | 0.07 / 0.43 / 1.11 s | 0.3–0.6 s | `smooth` ends |

## Rules
1. **One move = few keys with an ease, never per-frame baked keys.** 135 of 209 motion tracks in Units 1–4 are dense per-frame `linear` keys imported from the old cut. That is where the hidden "random motion variables" live: wobble, reversals and speed steps that no one can read in the JSON. Re-express each as 2–4 keys with a named ease or `interp:"spline"`, so the motion is visible and checkable.
2. **No stop inside a move.** A same-direction move split over several keys uses `interp:"spline"` or `linear` interior keys. With the default `smooth` on each segment, the object stops at every interior key.
3. **No reversal inside one move.** An exception is an anticipation or bounce that the node declares (`why` names it).
4. **Nothing slides against the camera.** Every node in a shot rides the same shared camera, warp or space.
5. **Speed consistency.** The same kind of move in a different unit stays inside the same band. A deliberate exception is declared in the node's `why`.
6. **Gate.** `audit.py` runs as a train gate. Starting as a warning, it fails a fragment change that adds a jump, hard edge, stutter, reversal or out-of-band speed to a motion track that isn't declared.
