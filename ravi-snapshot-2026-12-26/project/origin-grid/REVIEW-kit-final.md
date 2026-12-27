# Review: kit soft edge + inner-piece mask step, final check (Dec 23, ~20:50–21:19 EST)

Scope: the two items left open by `origin-grid/REVIEW-kit-fade2.md` before the
Unit 5/6 renders. Kit file checked: `kit/origin_grid.py` as saved 20:32 EST,
sha256 `727ee1f24cb164b78f5ec83d2ae6d90d3fc2dce2cbd72f46d1ada65b843e6338`
(unchanged throughout this review).

## 1. Soft-edge selftest on the final kit — PASS

Re-ran `kit/selftest_origin_grid.py` under `flock -w 60` on the render-slot
lock (got the slot first attempt; 414 s wall, 1 thread). Output in
`origin-grid/review-kit-final/results.json`.

- **Worst step 1.75/255** against the 2/255 limit; **worst end 0.03/255**
  against the 3/255 limit (frame 56, 28 line-sides checked, `h_pass` true).
- Whole selftest PASS (`all_pass` true, 7,688 grid mesh objects,
  brightness worst 0.95 of the dimmest shaft).
- Identical headline numbers to the 20:19 run, so the 20:32 kit save did not
  change the fade behaviour the earlier review measured. The fade2 caveat
  ("re-run on the final kit") is settled.

## 2. Mask step on inner pieces — FLAG CONFIRMED in Unit 5; Unit 6 not yet checked; one bake anomaly

Method (`origin-grid/review-kit-final/check_masks.py`, read-only): baked
segment alpha = A(f) · ms · seg_fade, so the mask factor ms of every inner
piece (segments 96–103) and its neighbours was recovered per frame from the
alpha fcurves, for every line and every event frame. A(f) is recovered as
max(alpha/seg_fade) over near-inner segments, which can only underestimate
A, so every reported step is an upper bound on the true mask step.
Key-simplification tolerance in the bake is 0.25/255 ≈ 0.001 alpha, so steps
are only quoted where peak alpha ≥ 0.05.

### Unit 5 (`prep/u5/u5-grid-baked.blend`, saved 20:44 EST): inner pieces ARE cut

Worst adjacent mask-factor steps at boundaries touching an inner piece
(full data: `origin-grid/review-kit-final/masks-u5.json`):

| Event | Worst step | Where | Mask factors | Peak alpha |
|---|---|---|---|---|
| A1 (f303–537) | **1.00** | f319, line x+2, segs 100→101 (also 98→99) | 1.0 → 0.0 | 0.083 |
| A2 (f694–880) | **0.50** | f720–722, line x-3, segs 103→104 (and 95→96) | 0.5 → 0.0 | 0.153 |
| B (f1648–1726) | **0.50** | f1700, line x-3, segs 103→104 | 0.5 → 0.0 | 0.153 |
| B | **0.414** | f1701, principal line Px, segs 97→98→99 | 0.0 → 0.414 → 0.829 | 0.513 |
| C (f2895–2990) | 0.00 | — (bake report masked = 0) | all 1.0 | — |

Inner pieces are fully masked (ms < 0.02) in 10,690 piece-frames in A1,
4,254 in A2 and 291 in B, so this is not a one-frame corner case.

Two different things are visible here:

1. **The fade2 flag itself, exactly as predicted.** U5 B at f1701, principal
   line Px: one inner piece fully masked, neighbours at 0.414 and 0.829 —
   the 0.228-unit inner piece length divided by the 0.55 mask ramp. Peak
   alpha 0.51, so this is a ~0.21 alpha step at one boundary on the
   brightest, widest (2.6 px) line, mid-line. It will read as a brightness
   kink where the mask edge crosses the principal axis. **The flag is real
   in this film; it is not settled by absence.**
2. **An anomaly in A1/A2 that the current kit cannot produce.** Steps of
   1.00 (A1 f319) and 0.50 with an unmasked fade neighbour (A2 f720–722)
   exceed what `soft_masks` allows: with centres 0.16–0.23 units apart and
   MASK_RAMP 0.55, a fully masked piece caps its neighbours at 0.29–0.41.
   So the 20:44 U5 bake does not reflect the final kit's mask softening
   (the bake process evidently started from an earlier kit state). A U5
   rebake was already running during this review (started 21:06 EST,
   holding the render lock); **do not render from the 20:44 bake, and
   re-run the mask check on the rebaked file** — it takes ~17 s per unit
   when the slot is free:
   `flock -w 60 …/render-slot/blender.lock blender -b origin-grid/prep/u5/u5-grid-baked.blend -t 1 --python-exit-code 1 -P origin-grid/review-kit-final/check_masks.py -- U5 origin-grid/review-kit-final/masks-u5.json`
   After a correct rebake, no step should exceed ~0.42; anything above that
   means the bake still isn't using the final kit.

### Unit 6 (`prep/u6/u6-grid-baked.blend`, saved 20:51 EST): NOT CHECKED

The first checker run failed on 32 segments with no alpha fcurve (constant
zero alpha — `_bake_rows` skips constant channels; the checker now treats
missing as alpha 0). By the time that was fixed, the U5 rebake held the
render lock for the rest of this review's time budget (bounded `flock -w 60`
retries, ~9 min). Unit 6's bake report shows 91,154 masked segment-frames,
so inner-piece cuts are likely there too, but that is not evidence. Run the
same command with `U6` / `masks-u6.json` before the Unit 6 render.

## Proposed fix (builder's call, before the renders)

Subdivide the inner region: `INNER_SEGS` 4 → 12 per side. Principal inner
piece length drops 0.228 → 0.076 units, so the worst mask step at any inner
boundary drops 0.414 → **0.138** of peak, under any plausible visibility
threshold next to the 1.75/255 fade steps. Cost: segments per line
200 → 216 (+8%), grid objects ~7,726 → ~8,334, one rebake of each unit
(already the plan for U5). Alternatives are worse: widening MASK_RAMP to
1.1 only halves the step to 0.21 and dims the grid twice as far from every
card; subdividing only where a mask boundary falls saves objects but adds
per-event geometry complexity for the same visual result. If INNER_SEGS
changes, re-run the soft-edge selftest (it should be unaffected — the fade
zone is untouched) and the mask check on both rebaked scenes; pass mark:
worst inner-boundary step ≤ 0.15 at peak alpha ≥ 0.05 in every event.

## Verdict

- Soft edge on final kit: **PASS** — worst step 1.75/255 (limit 2), worst
  end 0.03/255 (limit 3). Settled.
- Inner-piece mask step: **FLAG CONFIRMED, not settled** — U5 B f1701 Px
  steps 0.414 of peak (alpha 0.51) exactly as fade2 predicted; A1/A2 show
  larger steps (1.00 / 0.50) that prove the 20:44 U5 bake predates the
  final mask softening. Unit 6 unchecked (lock held by the U5 rebake).
  Fix: INNER_SEGS 4 → 12, rebake both units with the final kit, re-run
  `check_masks.py` on both; do not render U5 from the 20:44 bake.
