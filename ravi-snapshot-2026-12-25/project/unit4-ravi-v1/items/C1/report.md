# C1 — tray name tags: shrink out, grow back, leaders draw on (U4-04, U4-25)

Status: done, code-verified only (no render, per brief). Test copy:
`work/project/opening/Picture-04-C1.blend`. Render range to declare: **F1–25, F560–630**.

## Count correction (measured)
Ten tags are in the tray and shrink: canoe, coracle, runabout, kayak, carrack,
longship, galleon, hovercraft, yacht, trireme. **Cutter has no tray presence**
(its Word is parked at F21, first appears in the return), so the return is
**11 tags** in the four groups 564 (canoe/coracle/runabout), 579
(kayak/carrack/longship), 594 (galleon/hovercraft/yacht), 609 (cutter/trireme).
Cutter gets the same grow treatment — leaving it fading would be a different
entrance for the same asset type in the same group.

## What changed
- **Shrink out F3–16** (14 frames inclusive): each `Word | <vessel>` scale
  1.0 @F3 → 1e-5 @F16, Bezier auto-clamped (kit exit), into the Word origin at
  its tray position. Invisible parking at F21 (scale 1e-5 + location jump to
  the tip position) kept exactly.
- **Grow back**: Word scale 0.02322 (= 3% of the unchanged return scale 0.774)
  @group start → 0.774 @start+14, in place at the tip. Label style/size untouched.
- **Leaders draw on**: each `B039 | Fine leader <vessel>` empty (origin measured
  at the filament's base end) scale 1e-5 before → 0.03 @start → 1.0 @start+14.
- **Carrack tray leader**: `Leader | carrack` thread was the only tray leader and
  the only other F3–19 fade; it shrinks F3–16 with its tag and never returns.
- **Fade mechanism removed, not just bypassed**: all 90 object-colour alpha
  curves deleted (alpha = 1), hide_render/hide_viewport keys replaced with
  matching visibility on originals *and* Clear-plate copies, `dissolves` custom
  props deleted from all 90 children, and the compositor Mix socket keys deleted
  (factor 0). Every dissolve span in Unit 4 belonged to C1, so no fade remains
  in either the fast renderer (originals: alpha/hide/scale) or a native
  compositor render. `visible_shadow` keys left as approved.
- Objects touched: 113 (11 Word + 11 fine-leader empties + carrack Leader empty
  + 90 tag/leader children incl. Clear-plate copies) + scene compositor socket.
  No materials edited. Full list in `touches.json`.

## Curve proof (apply.py asserts + sampled values, identical profile per tag)
- Shrink F3–16 (canoe): 1.0, 0.983, 0.936, 0.865, 0.774, 0.670, 0.558, 0.442,
  0.330, 0.226, 0.135, 0.064, 0.017, 1e-5 — monotonic, max = 1.0, no overshoot.
- Grow F564–578 (canoe): 0.02322, 0.067, 0.120, 0.182, 0.249, 0.320, 0.393,
  0.465, 0.534, 0.599, 0.656, 0.704, 0.742, 0.766, 0.774 — monotonic, lands
  exactly 0.774, never above.
- Leader draw F564–578: 0.03 … 0.989, 1.0 — monotonic, no overshoot.
- Before: Word scale CONSTANT keys (1:1.0, 21:1e-5, start:0.774) with alpha
  fade F3–19 / start–start+14 on every child. After: keys above; alpha curves gone.
- Location still during shrink and grow (asserted per axis): no exit drift,
  grow in place. Parked scale 1e-5 at start−1; scale 0.774 and leader 1.0
  still evaluated at F1908 (no stale keys past the new end; audited before edit).
- Before/after F-curve diff over the whole scene: 295 curves changed
  (90 colour deleted, 90 hide_render, 45 hide_viewport, 69 scale, 1 compositor),
  **zero changes outside the declared touches** (asserted in apply.py).
- Idempotent: second run on the applied copy reports 0 changed curves.
- `curve_scans.py` F1–40: blinks 0→0, overshoot 0→0, exit-drift 30→0
  (the 30 were the old F21 scale+location parking jump; now shrink completes
  at F16 while location is still, parking jump is invisible).
  F550–640: blinks 4→4 and overshoot 24→24, identical before/after and none
  on C1 objects (pre-existing Head/Length carrack scale blinks — not C1).

## Notes for coordinator
- Shared-batch render frames: F1–25 and F560–630 (F1–97 are camera-move frames).
- The dissolve view-layer/collections and Clear-plate copies remain in the file
  (harmless: Mix factor 0, copies background-excluded in the fast renderer);
  pruning them is a scene-wide tidy, not needed for correctness.
- Times in `times.json` (edit includes inspection/design; apply run itself ~3 s).
