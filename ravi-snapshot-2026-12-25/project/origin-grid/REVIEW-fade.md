# Review: grid line fade (Hadi, Dec 23 19:50 — "disappear and fade out not sharply end")

Reviewed on paper, no Blender, about 20:04–20:10 EST. Both prep workers were still
editing while this was read (`kit/origin_grid.py` changed 19:59 and again 20:07;
self-test re-ran 20:07), so numbers below are the state at reading time and the
kit verdict is "not yet proven", not "cannot work".

## 1. Kit fade math (`kit/origin_grid.py`) — profile PASS, rendered step FAIL so far, 3 FLAGs

What the code does now:

- `FADE_START = .50`: brightness is `1 - smoothstep((rho - .5) / .5)` in oval
  radius rho, reaching **exactly 0 at rho = 1**, zero slope at both ends of the
  fade. No clip, no step in the underlying profile.
- Per line that is the outer **50% of the half-length** for centre lines
  (Px, Py), more for offset lines (x+3: 64%, y+5: 69%), and the whole line for
  the outermost (x+7, y+11: 100%, peak factor a0 = 0.16 / 0.08). Meets the
  "outer ~45%" requirement on every line.
- The fade is realised as 24 constant-alpha pieces per side cut at equal
  brightness steps: adjacent pieces differ by exactly a0/24 = 4.17% of the
  line's peak alpha, the last piece sits at a0/48 = 2.08% and then geometry
  ends. Equal steps are the right shape (no step is bigger than any other),
  but it is still a staircase, and 4.17% of peak is not automatically under
  2/255: any line whose peak contrast exceeds about 48/255 has segment steps
  over 2/255 by construction, and on a near-black background sRGB gamma makes
  the last steps bigger in displayed values than the alpha fraction suggests.
- Width: taper `fall**1.48` (0.65 at rho .5, 0.37 at .7, 0.15 at .85, 0.03 at
  .95) **floored at 1.0 px** (`MIN_LINE_PX`). So width does not reach zero; the
  tube ends in a blunt 1 px cap and brightness alone carries the dissolve.
  That is a defensible anti-aliasing choice, but it means the end test is
  entirely about the last piece's alpha (a0/48), and for principal axes
  (2.6 px full width, peak alpha .6 computer / 1.0 workshop) that cap is the
  most likely visible terminus.
- Grow/retract are safe: the whole line scales, segment alphas are unchanged,
  so the moving end always carries the last piece's 2% alpha, never a bright
  cut. Exit alpha ramps over the last 3 frames on top of the retract.
- Ring: thickness eases to 0, alpha ramps out over the last 2 frames; no end.
  Z ruler dashes have blunt ends by design (axis vocabulary); if Hadi meant
  literally every line, the dashes need his exemption, not a silent pass.

Evidence against it as it stands: the kit's own soft-edge self-test
(`origin-grid/selftest-softedge/results.json`, 20:07 run) **fails**:
worst smoothed step 11.41/255 (limit 2), worst end pixel 6.07/255 (limit 3),
peak contrasts 65–116/255. Part of that is measurement ripple (see §2), but
peak contrast that high guarantees real segment steps of ~3–5/255. To pass
2/255 at these peaks the fade needs roughly twice the pieces, a lower peak
alpha, or per-vertex alpha interpolation instead of constant pieces.

FLAGs:

- **Masks can still cut.** `soft_masks` ramps label/head masks only inside the
  fade zone. In the inner region a mask value is one number per piece
  (inner pieces are ~1/8 of the half-length, tens of px), taken from a 12 px
  (label) / 6 px (head) distance ramp evaluated per piece. Adjacent inner
  pieces near a card or head can therefore differ by a large alpha step —
  a sharp end in the middle of a line, exactly what the standard forbids.
- **`kit/ORIGIN_GRID.md` is stale**: it still says 38 lines × 8 segments, 392
  objects, and never mentions the fade. The kit now builds 56 pieces per line
  (2,216 objects in the self-test). The doc must be updated before builders
  rely on it.
- Outer lines are dimmed twice (per-line brightness factor and a0 from the
  oval), so the grid's effective edge sits well inside the oval. Consistent,
  but it is a look change Hadi should see in the proof, not discover later.

## 2. The line-end measurement — FAIL as specified and as implemented in situ

The idea (contrast against local background, bound the step and the last
pixel) is right. The numbers and the sampling are not sound for a 1.5 px line:

- **In a real frame it measures the scene, not the line.** Unit 4's
  `check_lines.py` run: all 38 lines FAIL before *and* after the fade, worst
  step 258/255, worst last pixel 130–232/255, peak "contrast" 120–220/255.
  The max within ±2 px across the line picks up crossings, arrows, labels and
  backdrop highlights; the ±6 px background samples land on neighbouring grid
  lines, bloom halo, shadows and backdrop texture. On the workshop backdrop
  this check can neither pass a good fade nor catch a bad one.
- **Neighbour-pixel steps are dominated by aliasing.** A 1.5 px diagonal line
  changes pixel coverage every step along its length; even the kit self-test's
  integrated, 9-bin-smoothed profile shows steps of 8–11/255. A raw
  pixel-to-pixel limit of 2/255 will fail good fades and train everyone to
  ignore it.
- Implementation bugs in `check_lines.py`: the occlusion flag (`bg_split`) is
  computed but never used in the pass test, so occluded ends fail instead of
  being reported; `None` samples are filtered out before differencing, so a
  "step" can span a gap; the outer 40% of the full span reaches well inside
  the fade (which is the outer 25% of full length for centre lines), into
  full-brightness crossings; the last pixel is a single noisy sample.
- **Luminance only.** An aqua line on a warm backdrop can step in colour at
  constant luma. The check would pass a visible chromatic edge.
- **What passes this check yet still looks sharp:**
  1. An end at exactly 3/255 over a near-black background (bg ~12/255) is a
     ~25% Weber step over one pixel — clearly visible, and it passes.
  2. All line ends sit on one oval. Each end can pass alone while the aligned
     ends together draw the boundary contour Hadi objected to. No per-line
     check sees the collective edge.
  3. A blunt width cap (the 1 px floor) at low contrast: shape edge, not a
     luminance step along the centreline.
  4. Repeated steps just under 2/255: a staircase of contour bands.
  5. Temporal pops — grow/retract sweep, mask changes frame to frame, encode
     banding in the dark gradient. A still-frame PNG check sees none of it,
     and the delivered film is CRF-encoded, not the PNG.

What would make it sound: isolate the grid (render the same frame with and
without it and difference, as the kit self-test already does); integrate flux
across the line's width per 1 px bin and smooth over 5–9 px before bounding
steps; bound the **end flux** (last ~5 px) at ≤2/255-equivalent rather than
one pixel; check per-channel or colour distance, not luma alone; add one
collective check — average contrast in a thin annulus just inside vs just
outside the oval, which must show no boundary; run it on frames decoded from
the delivered encode as well as the PNGs; and check two adjacent frames for
temporal steps at the ends. With isolation + smoothing, step ≤2 and end ≤3
are reasonable limits; without them they are noise thresholds.

## 3. Unit 4 prep (`origin-grid/prep-u4/`) — same profile PASS, "nothing else" FLAG

- `apply_fade.py` uses the identical profile and constants as the kit:
  `fade = 1 - smoothstep((rho - 0.5) / 0.5)`, EX 3.36, EY 2.35, written as a
  per-vertex `fade` attribute on all 36 lines. The fast renderer interpolates
  it barycentrically per sample (`raster.cpp`: `al = a0 + u*au + v*av`, blended
  in linear light), so Unit 4's fade is genuinely continuous — smoother than
  the kit's 24-piece staircase. The Cycles path mixes Glow/Transparent by the
  same attribute. Principal axes get the same profile on their own extent
  (outer 50% to exactly 0 at each end, 48 rings).
- Key times and key values are asserted unchanged by hash inside the script;
  width inside rho < .5 is unchanged to ~1e-10 (`apply-scratch.json`).
- FLAG — it is not literally "nothing else changed": ribbon width beyond
  rho .5 now **holds** at 0.653 × base instead of tapering to zero (deliberate:
  the old taper dropping under the 2×2 sample spacing was the jagged end), so
  lines are wider through the fade zone than in the delivered Unit 4;
  principal axes are subdivided; materials gain nodes. All defensible, all
  visible in principle — Hadi judges the proof frames, and the width hold
  should be named when they are shown.
- FLAG — outer lines dim twice as in the kit (outermost history line peak
  fade 0.508 on top of its existing per-line brightness), so the Unit 4 grid
  will read smaller and dimmer at the edge than the version Hadi approved.
- FLAG — parity: the fast renderer's overlay keeps only the **nearest**
  translucent sample, so crossing faded lines do not accumulate; Cycles
  transparent mixing does. Crossings will differ slightly between renderers.
- No valid end measurement exists yet for Unit 4: `check-after.json` is the
  in-situ check of §2 (all 38 FAIL, dominated by scene content), so the fade's
  ends are currently proven by the profile math and the proof crops only.

## Verdict

- Fade profile (both builds): **PASS** — smoothstep over the outer ≥50% of
  every line's half-length, exactly zero at the edge, no clip.
- Kit realisation: **FAIL as measured so far** (own self-test: step 11.4,
  end 6.1 against limits 2 and 3); needs more pieces, lower peak, or
  interpolated alpha, plus mask ramping in the inner region. Worker still
  editing at review time.
- Measurement: **FAIL** in situ; sound only with grid isolation, flux
  integration + smoothing, colour check, oval-boundary check, and an
  encode-frame pass.
- Unit 4 prep: **PASS** on profile and continuity; **FLAG** width hold,
  double-dimming of outer lines, and renderer parity at crossings for Hadi's
  proof viewing.
