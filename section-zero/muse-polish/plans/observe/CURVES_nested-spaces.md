# CURVES — roads to infinity and asymptotic merges (P029 v3, J0032, f7fb9109) — PROTOTYPE SPEC

Hadi 00:53 EST: keep the video's existing clean arrow style. Draw only lines and arrows, with proper thickness, in 3D. Curves come from real equations: tangent-type, so roads run to infinity and highway merges are smooth asymptotic joins. Everything comes from data. Generator: `3d-proto/gen_spaces.py` (seed 29). Data: `3d-proto/data/*.json`. Proof: `3d-proto/proof/`.

## 1. One lane of a road to infinity (u ∈ [0, 1))
```
x(u) = k · tan(π/2 · u)          distance along the road axis a; goes to ∞ as u → 1
w(u) = w0 · (1 − u)              lateral offset from the bundle centre line
     ⇔ w(x) = w0 · (1 − (2/π)·atan(x/k))     reaches 0 only asymptotically, never kinks
r(u) = C0 + a·x(u) + o·w(u)      C0 = lane start on the axis, a = unit axis, o = unit lateral direction
```
- **Why tan/atan:** with uniform steps in u, the far end crowds into one point under perspective, so the road visibly runs off to a vanishing point. The lanes close in like 1 − (2/π)·atan(x): they never touch and never kink.
- **Parameters:**
  - k = 1.6 sets how soft the merge is: a bigger k gives a longer, gentler join.
  - u_max = 0.985, so x ≈ 42·k.
  - Samples are taken as u = u_max·(i/n)^0.8 with n = 36, slightly denser where the lane bends.
- **Far end:** the last ~15 % of u must fade (opacity ∝ 1 − smoothstep(0.85, 0.985, u)). Without it the finite end shows as a hard cap, which is visible in proof v3c at the top left. **To do** on the 3D layer (an R item, §5).

## 2. Arrow → on-ramp → lane (one curve per member, drawn tip-first)
1. **Shaft:** a straight line from the tip (the member's local 3D position on the 3 reel properties) back to its tail Q.
   - The tail is **not** at the local origin: Q = −a·b + o·1.15·w0, with b ∈ [1.5, 1.9] (seeded).
2. **On-ramp:** a cubic Hermite from Q to the lane start S = C0 + o·w0, with C0 = −a·(b + h) and h = 1.3.
   - The tangents match at both ends, so the join is C1:
     - m0 = h·1.2 · unit(Q − tip), which carries the shaft on.
     - m1 = h·1.2 · unit(dr/du at u = 0) = unit(a·k·π/2 − o·w0).
3. **Lane:** §1 with axis −a (the bundle runs away from the boats toward "things people make").
4. **Lateral side o:** the tip's own lateral direction, (tip − a·(tip·a)) normalised, ± 0.15 rad of seeded jitter.
   - Shaft, ramp and lane then lie almost in one plane, so no ramp crosses the bundle and there are no S-bends.
   - Proof v3b (random sides) had S-bends; v3c does not.
5. **Bundle thins into one line:** from u ≈ 0.55 all lanes sit within about one line width of each other. From there ONE road is drawn on the centre axis in the B027 arrow style (6 px + 1.6 px highlight). Before that, each lane is drawn at ray width.
6. **Optional, later:** a small damped wiggle where a new member joins, Δw = A·e^(−x/λ)·sin(2πx/P), ending inside one lane width. Not built.

## 3. Thickness: measured from the live scene (1280×720 frame, fragments b026-030 / b031-035)
| Element | Live layer | 720p (1280×720 / 720×1280) | 1080×1920 (×1.5) |
|---|---|---|---|
| Boat arrow shaft (B027–B030) | `arrow-galleon-shaft` 6 px rgb(95,62,22) + 1.6 px highlight rgb(166,126,76), dy −0.9 | 6 + 1.6 px | 9 + 2.4 px |
| Boat arrow head | `arrow-galleon-head` 16 × 13 px, fill rgb(122,84,44) | 16 × 13 | 24 × 19.5 |
| Word-map ray (B031–B035) | `ray-canoe-shaft` 2.6 px rgb(96,78,45) | 2.6 px | 3.9 px |
| Ray head | `ray-canoe-head` ≈ 10.6 × 7 px, rgb(88,68,36) | 10.6 × 7 | 15.9 × 10.5 |
| Unlabelled members (new) | — | 0.75 × ray = 1.95 px, rgb(120,104,76); head 8 × 5.2 | 2.9 px |

- **Depth rule:** w_px(z) = w_ref · z_ref / z, clamped to [1.5 px (TOOL-3DLINE floor), 1.6 · w_ref].
- **Proof route:** SVG strokes have constant width, so the proof splits each curve into 5 depth bands. TOOL-3DLINE should do this per segment (`widthByDepth`).

## 4. Data → geometry (nothing placed by hand)
- `boat_space.json` holds:
  - 12 boats that already have word chips, plus 30 seeded unlabelled members;
  - 8 properties (size, speed, cost, age, material, cargo, crew, range);
  - 3 reel spins (size/speed/age → cost/material/cargo → speed/crew/range).
  - Local position = (value − 0.5) × 2.0 on the 3 picked properties, precomputed per spin as `local[spin]`.
  - A spin re-shape is the tip moving between `local[s]` and `local[s+1]`. The curve is recomputed each frame from the same equations, and its tail and lane side follow the tip.
- `things_people_make.json`: size / price / age; boat, house, boatness and houseness are labelled; 24 unlabelled members.
- `inventions.json`: novelty / usefulness / complexity. cos("things people make", "inventions") = 0.97, so they read as near-synonymous.
- `world.json`: 6 arms (the locked six branches), 12 lightning-kinked origins per arm. The visited ones are listed.
- **All values are fabricated and illustrative.** They are plausible orderings, not measurements or embeddings. This is stated in every file's `_note`.

## 5. Expressed as TOOL-3DLINE prims (for P032)
- `data/curves_space3d.json` writes each curve as a §3 `polyline` with literal 3D points (far end first, so draw 0→1 grows toward the tip), plus an `arrow` prim on the last shaft segment for the head. This needs nothing beyond v1.2 except:
  - **R-new a, `widthByDepth`:** per-segment w_ref·z_ref/z with clamps. The alternative is accepting a constant width.
  - **R-new b, `fadeEnd`:** opacity ramp over the last part of a polyline's length (§1 far end).
  - **R-new c, analytic road prim (optional, nicer):** `{kind: "road", from: C0, axis: a, lateral: o, w0, k, umax}`, sampled by the player, so a spin can move tips with ONE track instead of re-baking points. Until then the generator bakes polylines per key.
  - P033 already holds R43–R47; the numbers for a–c should be assigned by P032 when it reconciles.
