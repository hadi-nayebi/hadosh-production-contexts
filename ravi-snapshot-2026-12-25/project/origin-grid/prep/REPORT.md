# Origin-grid prep bakes — report (Dec 23, 2026, ~20:55 EST)

Prep only. Real scenes untouched (SHA-256 re-checked against `real-scenes-sha-before.txt`: v4 `bf2926ed…`, v3b `a4498264…`, unchanged).
Scratch bakes: `u5/u5-grid-baked.blend` (38.4 MB compressed), `u6/u6-grid-baked.blend` (14.7 MB compressed).
Proofs in `proofs/`: before/after pair at each pulse peak, 400 px version, labelled 3× line-end crop. No markers/rings drawn on top — the ring in frame is the baked pulse itself.

## Soft edge (Hadi 19:51 + fade review)
- `light.Renderer` cannot do per-vertex alpha: its geometry is xyz+faces only and its material is the object colour. So the kit now bakes **96 constant-alpha pieces per side** (equal brightness steps, step = peak/96, last piece exactly 0), brightness smoothstepping to 0 over the outer 65% of the oval, width tapering to zero at the tip (no 1 px floor, no blunt cap). Masks ramp over 0.55 normalised units everywhere along a line.
- Object count: **7,726 grid objects** per scene (38 lines × 200 pieces + 38 parent empties + 64 ring + 23 Z dashes + 1 head), ordinary objects + linear keys, no drivers/handlers/kit import at render time. Alpha keys simplified to 0.25/255.
- Kit selftest rerun: **PASS** (a–h), soft-edge worst step **1.75/255** (limit 2), worst end **0.03/255** (limit 3), 28 line ends measured.
- The dashed Z ruler keeps its tick ends — it is a ruler, not a grid line. **Flag for Hadi.**
- `kit/ORIGIN_GRID.md` updated (counts, fade rule, mask ramp, selftest h, B/D2 timings).

## Events, timings and why (for Hadi)
- **U5 A1** f303–537, pulse on "plane." (peak 486). Leave moved 543→537 so the grid exit finishes before the photo-02 crossfade starts (f538): one fade, not two. Old datum grille (26 `Datum` objects, the grid under the star at f470) switched off for render — replaced, not stacked.
- **U5 A2** f694–880, pulse on "next." (peak 717), quiet (772, 833) = "boats?" pause padded by 14.
- **U5 B** f1648–1726, pulse rides **"local"** (peak 1680), not "origin", so the ring clears the "identical" sweep at 1725. Origin follows the fork from far point to local origin.
- **U5 C** f2895–2990, pulse on "origin." (peak 2927). First bake was nearly invisible (67 changed px at 400 px): arrows point at the camera so median on-screen arrow length foreshortens the grid, and a dark outline object (`Mean • shaft edge`) was wrongly setting the brightness floor. Fixed: C scaled ×4.5 from the fan extent, floor excludes outline objects. End hold 2995/3045/3095 pixel-unchanged (max diff 0.0) in first bake; rechecked on rebake.
- **U6 D2** f505–594 (standard event; ring 539–593 so leave 594, not 590), pulse on "dimensions" f543 (peak 547), quiet (358, 428) padded. 49 axis fade-outs stretched (alpha values only, key times unchanged) so no axis vanishes before the grid leaves. Drums mask only via `Drum … housing` rects. 2,346 frames, markers and audio untouched (no audio strips in scene; audio is external mix).

## Measurements per event (peak frame; line-only difference, integrated across width, 9 px smoothing)
| event | peak contrast /255 | worst near-end step (≤2) | worst end last-5px (≤3) | boundary oval max / frac>3 | heads changed px | label max diff | 400 px changed>3 / max |
|---|---|---|---|---|---|---|---|
| U5 A1 | 127.3 | 5.34 ✗ | 9.0 ✗ | 1.0 / 0 | 14 | 1.0 | 4146 / 97 |
| U5 A2 | 26.6 | 1.41 ✓ | 3.48 ✗ | 0.07 / 0 | 0 | 0.0 | 2502 / 162 |
| U5 B | 27.9 | 0.17 ✓ | 0.0 ✓ | 0.0 / 0 | 5 | 0.0 | 5474 / 167 |
| U5 C | 41.4 | 1.54 ✓ | 2.62 ✓ | 85.0 / 0.007 | 0 | 0.0 | 2238 / 186 (was 67 / 11) |
| U6 D2 | 94.2 | 1.71 ✓ | 0.0 ✓ | 0.72 / 0 | 0 | 1.0 | (rebake) |

- A1/A2 fade fails are foreshortening, not steps: the failing line ends are 14–22 px long on screen (plane near edge-on, edge-on min 8.0° over A1/A2), so the whole fade compresses into a few pixels; last pixel itself is 0.0. Boundary check passes everywhere (no visible contour). **Decision for Hadi if he wants A1/A2 dimmer or the plane left as the data frame dictates.**
- C plane is 8.2° from edge-on: even scaled up it reads as a shallow oval/cross with a pulse, not a full plane. Numbers after rebake below.
- Heads: silhouette pixel count changes 0–14 px of ~4,800–6,800 (grid behind heads at edges); labels unobscured (max diff ≤1/255 inside label rects).
- Existing curves: key times unchanged in both units (0 of 9,619 U5 / 5,528 U6 pre-existing fcurves changed; U6 axis alpha *values* stretched as approved). Drivers 0, handlers 0.
- Bake reports (floor_min / masked pieces / edge-on min): A1 0.024 / 124,247 / 8.0°; A2 0.286 / 81,671 / 8.0°; B 0.415 / 5,788 / 71.5°; C 0.279 / 0 / 8.2°; D2 0.491 / 91,154 / 90°.

## Real run (rehearsed, not run)
`origin-grid/prep/apply_real.sh`: bakes U5 v5 (from v4) and U6 v4 (from v3b) with `--real` (orphan purge + compress=True), runs `cut17-prep/rollout/risks/probe.py` on each, lists sizes, then `render_v4_full.sh <v5> deliver/Unit-05-Ravi-v5.mp4` and `render_v3_full.sh <v4> deliver/Unit-06-Ravi-v4.mp4`. Object/curve counts before/after are logged by each bake script (`*-bake-log.json`) to confirm compression-only size change.

## Timing
Started 19:44, estimate 35 min, stop 70 (20:54). Overran: three selftest iterations on the fade metric, 96-piece bake cost (U5 bake+proofs ≈12 min), one killed U5 run (mask ramping was O(n²) in Python; vectorised), floor bug + C scale rebakes, render-slot contention. Remaining at report: U5 rebake with C fix (~12 min once slot free) + final numbers.
