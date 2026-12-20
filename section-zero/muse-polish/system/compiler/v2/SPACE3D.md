# space3d: generic JSON-driven 3D line layer (player v2)

Video-agnostic. Every value below lives in a scene's JSON; nothing about any one video is in `player.js`.
Built by J0040 / P032 (branch `muse/sz-tool-3dline`) to TOOL-3DLINE v1.3.

## 1. Spaces (top-level `spaces`)

```json
"spaces": { "<name>": {
  "camera": { "mode": "lookat|orbit|basis", "type": "perspective|affine", "near": 0.05,
              "drive": <track>, "tracks": { ... } },
  "points": { "<pt>": <vector track> | {"mean": [refs]} | {"add": [ref, [dx,dy,dz]]} },
  "data":   ["<asset key>", ...],          // muse-points/1 data assets merged into points
  "clock":  [[sceneTime, localTime], ...] } }
```

- **lookat**: tracks `eye`, `target`, `up` (default `[0,0,1]`), `roll` (deg).
- **orbit**: `target`, `azimuth` (deg, from +x toward +y), `elevation` (deg), `distance`, `roll`. z is up.
- **basis**: `eye`, `right`, `up`, `view` (unit vectors, e.g. exported from Blender).
- Lens: `f` (px) or `fovY` (deg, default 40); `center` principal point (px, default frame centre).
- Projection (pinhole): `v = P − eye; d = v·view; x = cx + f·(v·right)/d; y = cy − f·(v·up)/d`. Segments are clipped at `near`.
- **affine**: `{"type":"affine","matrix":[[a,b,c],[d,e,f]],"origin":[ox,oy],"scale":k}` → `x = k(ox + a·X + b·Y + c·Z)`; no depth.
- **drive**: one shared track (e.g. a 0→1 `q` with its ease); every camera track is then sampled at q, not time.
- Any track may be a number, a constant vector, keys `[[t, v, ease], ...]` with vector values, or `{"keys": [...], "interp": "log"}` (equal ratios; use for distance/zoom).
- Eases: `linear`, `hold`, `smooth` (unchanged), `standard`, `decelerate`, `accelerate`, `emphasized`, `["bezier",x1,y1,x2,y2]` (CSS cubic-bezier), `["trapezoid", ramp]` (constant-speed middle).
- Point refs anywhere: `"name"`, `[x,y,z]`, `{"mean":[...]}`, `{"add":[ref,[dx,dy,dz]]}`, `"tip:<primId>"` (the drawn tip of a line or arrow).

## 2. The `space3d` node

```json
{ "id": "w", "type": "space3d", "space": "<name>", "box": [x,y,w,h],
  "prims": [ ... ], "depthSort": true, "stagger": {"tracks": ["draw"], "step": 0.067, "order": [ids]},
  "motionBlur": {"shutter": 180, "samples": 5}, "dpr": 1 }
```

Points project in the parent's px (the frame for a top-level node); the canvas is offset by `box`. Items are drawn back to front by mean depth (stable). The usual node fields (time, opacity, tracks, follow, camera) still apply.

### Shared prim fields

| field | meaning |
|---|---|
| `id` | name (for `tip:`, `carry`, `order`, geometry export) |
| `style` | name of an entry in top-level `styles`, merged under the prim's own fields |
| `color`, `width` | single-pass stroke (px). Unstyled default neutral `#808080`, 1.5 (look belongs in JSON `styles`, §6) |
| `strokes` | list of passes, the same model as the `path` node: `{color, width, cap, dash ("6 4"), dx, dy, opacity, blur}`; `dy` = perpendicular offset in px (left of travel), so a bevel stripe stays on the same side at any angle; `blur` px = soft halo pass |
| `edge` | `{color, width}` outline pass under the stroke |
| `minWidth` | legibility floor, px (default 1.5) |
| `widthMode` | `"depth"`: widths, offsets and head sizes scale by `refDepth/depth`, clamped to `[kMin, kMax]` (defaults 0.25, 4): thick 3D lines |
| `dash` | `[on, off]` px; track `solid` 0→1 closes the gaps in place |
| `head` | `{shape: "triangle"|"open"|"cone"|"cone3d", length, width, fill, stroke:{color,width}, size:"depth", refDepth}`; cone3d: `{r, L, rim}` world units |
| `pivot` | `"tip"` (arrows) | `"center"` | `"origin"`: where the `scale` track scales from |
| tracks | `draw` (0→1 grows from the start), `opacity`, `scale` (+ signals: `{base, add:[{signal, out, gain}]}`), `color` (OKLab-interpolated `#hex` keys), `solid`, `headOpacity`, `carry`, `lift`, `dim`, `reduce` |

### Prim kinds

| kind | fields |
|---|---|
| `line`, `arrow` | `from`, `to`; `carry {of, to, length:[f0,f1]}` + track `carry` = a parallel copy slid to a point and lengthened |
| `polyline` | `points` [refs], trimmed by `draw` along 3D length |
| `curve` | equation road: `origin`, `dir`, `terms: [{axis, amount, scale, shift, fn}]`, `s: [s0, s1 or "inf"]`, `span`, `samples` (96), `far` (2000), `uMax` (0.995), optional `head`. **P(s) = origin + dir·s + Σ axis·amount·f((s−shift)/scale)**, f ∈ `atan` ((2/π)·atan, asymptotic), `tanh` (asymptotic), `tan` (steep, clamped), `sin`, `x2`, `line`. With `"inf"`, s = s0 + span·tan(u·π/2), so samples reach the vanishing point; drawing stops past depth `far` |
| `bundle` | N roads merging into one trunk: `origin`, `dir`, `roads: [{from, style?, color?, strokes?, head?}]`, `gap` (final lane spacing, world), `laneAxis`, `merge: {at, width, fn: "tanh"|"atan"|"exp"}`, `wiggle: {amp, freq, decay}`, `trunk: true|{style}`, `s`, `span`, `samples`, `far`. Lateral offset of road i: `g_i + (o_i − g_i)·m(s)/m(s_i)`, `m = ½(1 − tanh((s−at)/width))` or `½ − atan((s−at)/width)/π` (centred step: a road starting well before `at` runs straight, then shifts — a lane-change S), or **`exp`** `m = exp(−(s−s_i)/width)` (on-ramp: steepest at the road's start, no inflection, tangent to its lane at infinity — use this for joining roads); `g_i = (rank_i − (n−1)/2)·gap·laneAxis`, where rank_i orders the roads by their start offset along `laneAxis` (lanes keep the start order, so roads never cross; sideways offset is monotone per road); wiggle `amp·(1−m)·sin(2π·freq·(s−at)+rank_i)·exp(−((s−at)/decay)²)` (only on the joined part, never while roads are still converging), amp capped at 0.45·gap (gap 0: all roads wiggle in phase). Keep `merge.width ≥ 0.6 × largest start offset` so the join has no screen-space corner |
| `points` | `set` (from a data asset) or `names`; `mode: "dots"` (`dotPx`, `fill`, `ring`) or `"arrows"` (`from`, arrow fields: one arrow per point, id `<id>:<point>`) |
| `rightAngle` | `at`, `axes: [u, v]`, `size` |
| `frame` | local axes at `at`: `axes` (default xyz), `length`, `colors` |
| `grid` | `plane {origin, u, v}`, `extent [[u0,v0],[u1,v1]]`, `step`, `subdiv`; lines fade out where projected spacing < `minSpacingPx` over `fadeBandPx` (6, 6) |
| `polylineSet` | `asset` (muse-polylines/1), `set`, `at`, `size`, `fills {name: {color, glow, opacity | tracks.opacity}}` |
| `sphereDots` | `center`, `radius`, `families: [{count, seed, color, around, dirs}]`, `spread`, `dotPx`; `reduceSeed` (default `seed`), `reduceFade` (default 0.5: dot of rank r fades over a count window L = max(1, 0.5·r), `[min(r, N−L), min(N, r+L)]`); tracks `lift` (spokes grow from the centre), `reduce` (visible count: dots leave in a seeded shuffled order so the ball thins evenly, each fading, no pops; t2 600→40 over 1.3 s: max alpha step 0.36/frame at 30 fps) |
| `tree` | seeded branching tree: `root`, `levels`, `branch` (n or [min,max]), `trunks` or `dirs`, `length`, `decay`, `taper`, `spread`/`jitter` (deg), `seed`, `maxSegments` (3000), `highlight` [paths like "3.1.0"], `highlightColor` (default `#202020`; width follows the prim's `minWidth` floor); tracks `draw` (grows level by level), `dim` |
| `leader` | `from` (3D), `to: {node, attach:[fx,fy]}`: line to an anchored node |

## 3. Other node fields that use spaces

- `anchor {space, point, offset:[px,px], scale: {refDepth, min, max}}`: the node's origin sits on a projected point (hidden behind the camera). Labels are always image plaques anchored this way, never canvas text.
- `plane3d {space, corners: [P00, P10, P11, P01]}`: the node's box is mapped onto a projected 3D quad.
- `clip3d {space, polygon: [3D refs], tracks: {open}}`: visible only inside the projected outline.
- `edgeFade {left, right, top, bottom}`: px alpha ramps at the box edges.

## 4. Data assets

- `muse-points/1`: `{"format":"muse-points/1", "points": {"name": [x,y,z]}, "sets": {"name": ["pt", ...]}}`. List it in `assets`, then in the space's `data`. Points are read as JSON; nothing is executed.
- `muse-polylines/1`: `{"format":"muse-polylines/1", "sets": {"name": [[[x,y,z],...], ...]}, "fills": {"set": {"name": [[x,y,z],...]}}}`.

## 5. Debugging

`museFilm.geometry(t)` (inside `load()`'s return value): per space3d node, its strokes in frame px; per anchored node, its box.

## 6. Look: the existing arrow style as JSON styles

Measured from the live scene (b026-030 `arrow-*`, b031-035 `ray-*`, `leader-*`, `capsule-*`, `ray-speedboat-amber-*`). See `system/scenes/tests/space3d-style-test.json` → `styles`:

| style | values |
|---|---|
| `arrow-direction` | strokes `#5f3e16` 6 px butt + stripe `#a67e4c` 1.6 px dy −0.9; head triangle 16×13 fill `#7a542c`, stroke `#5f3e16` 1 |
| `arrow-ray` | `#604e2d` 2.6 px butt; head 10×7.2 `#584424` |
| `pin` | dots 3.6 px `#2e5038` |
| `leader` | `#585442` 1.1 px (floored to 1.5) dash "6 4" |
| `capsule` | `#364228` 9.5 round + `#87965c` 6 round |
| `arrow-amber` | halo `#965a2d` 6.5 round (opacity .55, blur 2) + core `#803a18` 3 butt; head 11×9.2 |

## 7. camera_turn: one eased bundle turn about a fixed pivot

A space3d node may carry `camera_turn: {turn: {keys: [{t, k}], yaw_to, tilt_deg, ease, pivot}}`.
The player rotates the space camera about the fixed pivot: `k=1` is the space camera as
authored, `k=0` is tilted `tilt_deg` away from it about the `yaw_to` axis
(`world.right`=[1,0,0], `world.forward`=[0,1,0], `world.up`=[0,0,1] in z-up spaces; or
`axis:[x,y,z]`). `pivot` is `[x,y,z]`, a space point name, or `"junction"` (the space point
`junction` if defined, else the world origin — the common arrow origin). The pivot projects
to the same screen point at every k, so arrows swing about a fixed junction with no dolly.
Keys are read on the node clock; `ease:"smoothstep"` is the player's smooth ease. This never
goes in node `camera` (a named-camera string). `museFilm.geometry(t)` reports `cameraTurnK`
for nodes carrying a turn.
