# Unit 4 v4b — grid lines dissolve inside the picture (prepared, NOT run)

Flag (unit4-ravi-v2/review-v4/REVIEW.md): v4 holds line widths through the fade, so lines that run off the frame are
still lit at the edge (right 33–53/255, left ≤20). Hadi 19:50: no visible end or boundary.

**Method: pull the fade's zero point inside the frame, only where a line leaves it** (`apply_edge.py`).
new fade = v4 fade × smoothstep((m − 12 px) / 120 px), m = the smallest distance from that point of the line to any
frame side over every grid frame 77–1802 (sampled every 3). Lines and points that never get near the edge keep
exactly the v4 value. Key times, key values and mesh geometry asserted unchanged (only the `fade` attribute).
Why not a C-style uniform shrink: it changes the approved grid's size and spacing on screen (and needs the scale keys
changed); the edge ramp leaves the approved Unit 4 look untouched everywhere except the last ~130 px before the edge.
Ramp 120 px: max brightness step ≈ peak × 1.5/120 ≈ 1.5/255 per px at peak 120/255 (limit 2).

**Prediction** (`predict.py` → `predict.json`, code only, from the prep isolation renders at f176/f491; approximate):
edge columns v4 → v4b: f176 right 49.5 → 0.2, left 23.0 → 0.1; f491 right 57.0 → 0.4, left 6.9 → 0.1 (limit 3).
Grid light kept 97.7 % / 98.2 %. 538 of 2,438 line points get the ramp.

**Not yet measured** (Blender slot held by the Unit 5 render at 23:05): the proof run renders grid-only v4/v4b at every
30th frame 77–1802 + f176/491/697, empty plate and full f491/f697; `measure_edge.py` then gives edge levels per frame,
steps within 200 px of the edge, light kept per frame (incl. the small-grid phase after f543, where the static ramp
also darkens those outer points), and `proof/crop3x-f491-right-v4-v4b-diff.png`.

Run (one Blender entry, ~1 min est.):
  cd ~/workspace/projects/section-zero-blender
  PROOF=$PWD/origin-grid/prep-u4b/proof PFRAMES=$(python3 -c "print(','.join(str(f) for f in sorted(set(list(range(77,1803,30))+[176,491,697,1802]))))") bash origin-grid/prep-u4b/u4_v4b_edge.sh apply
  python3 origin-grid/prep-u4b/measure_edge.py origin-grid/prep-u4b/proof unit4-ravi-v2/render-v4b/apply-v4b.json origin-grid/prep-u4b/measure.json
If proof/v4-full/f0697.png ≠ proof/v4b-full/f0697.png at the right edge: run step `b040` before `render`, and Unit 5
photo 02 (538–706) needs the new print too.
Then: bash origin-grid/prep-u4b/u4_v4b_edge.sh render splice deliver  (exit 75 = slot busy, rerun).
Estimate (measured from v4 tonight: render 77–1802 5 min 22 s, splice+verify ~2 min): ≈ 9 min, + ~1 min b040 if needed.
