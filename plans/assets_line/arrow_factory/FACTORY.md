# Arrow factory — how builders submit a spec

Hadi 2026-12-20 05:13 (R-BLENDER-FACTORY) + 05:14 (ness ride = one long scene, halo, distance reveal, punch-through).
From U5's computer-space entry on, arrows/origins/grids/joiners are ONE Blender asset family rendered here.
Code: this folder. Design + two critiques: [DESIGN.md](DESIGN.md). Measured overheads + speedup: [DIAGNOSIS.md](DIAGNOSIS.md).

## Submit
```
F=~/workspace/goals/section-zero-polish-through-language-space/hidden_files/assets_line/arrow_factory
python3 $F/factory.py submit my_shot.json --prio hadi-gate|beat-fix|asset
python3 $F/factory.py status
```
- Never start Blender yourself for factory work. `submit` validates the spec, queues it, and starts at most one
  runner per priority. The runner holds ONE blender_lock ticket at that priority. That ticket drains every queued
  spec in one Blender process.
- Fair share: a worker gives the slot back between frames when a higher-priority ticket waits. It also gives it back
  once it has held the slot past one 20 min quantum while any same-priority ticket waits, however fresh that ticket
  is (quantum on the holder, fixed 2026-12-20: the old rule also made the waiter wait 20 min, so a fresh ticket
  behind a long holder waited an extra 20 min and the hold was unbounded). Minimum hold is 2 min. Running
  renders are never killed. The runner re-queues behind the waiters and resumes from `<spec>.progress.json`.
  Non-factory tickets do not yield: chunk them (u7fix 30-frame chunks) so one ticket is ~one quantum or less;
  `blender_lock.py status` flags holders past 25 min with same/higher-priority work waiting.
- Output: `<out>/<name>-f0000.png` (RGBA, transparent by default) and `<out>/<name>.proj.jsonl`. The proj file holds
  one line per frame with your named 3D points projected to normalised screen x, y and depth. Use it to place 2D tag layers.
- Identical frames are rendered once. The cache key is code + render + objects + camera + per-object state, so a held
  camera or repeated frame is a file copy.

## Spec (one file = one continuous shot, any length)
```json
{"factory": 1, "name": "u9-ride-a", "prio": "hadi-gate", "out": "frames/u9-ride-a",
 "render": {"res": [960, 540], "samples": 16, "denoise": true, "transparent": true,
            "glow": {"mix": 0.0, "size": 8, "thr": 0.5}, "profile": "fast", "clip_end": 5000},
 "frames": [0, 299],
 "camera": {"interp": "smooth", "keys": [{"f": 0, "eye": [1.4,-40,0.8], "target": [0,60,0], "lens": 35},
                                         {"f": 299, "eye": [1.4,1570,0.8], "target": [0,1680,0], "lens": 35}]},
 "objects": [
   {"id": "ness", "kind": "arrow", "pts": [[0,-50,0],[0,1600,0]], "col": "#ffb84a", "r": 0.08, "nohead": true,
    "halo": {"near": 60, "far": 260}},
   {"id": "grid-boat", "kind": "grid", "center": [0,400,0], "normal": [0,1,0], "half": 30, "n": 10, "col": "#38ff6b",
    "edge_soft": 0.45, "reveal": {"anchor": [0,400,0], "near": 50, "far": 170}},
   {"id": "join-boat", "kind": "joiners", "origin": [0,400,0], "axis": [0,1,0], "n": 14, "length": 70, "bend": 0.8,
    "col": "#7fb8ff", "reveal": {"anchor": [0,400,0], "near": 40, "far": 150, "mode": "grow"}},
   {"id": "tag-boat", "kind": "card", "image": "tags/u09-tag-boat.png", "pos": [2.5,396,2], "height": 1.2,
    "reveal": {"anchor": [0,400,0], "near": 30, "far": 90}}],
 "proj": {"origin-boat": [0,400,0]}}
```
`frames`: `[a,b]` inclusive range · `{"start","end","step"}` · `{"list":[...]}` · or a list of more than 3 numbers.

### Primitives (`kind`)
| kind | what | key fields |
|---|---|---|
| `arrow` | one arrow (tube + cone head) along a polyline | `pts`, `r`, `head` [len, radius] or `nohead`, `grow` |
| `arrows` | many arrows as ONE object (clusters, the 13, fans) | `items: [{pts, r?, head?, grow?}]` |
| `joiners` | joining lines into a local origin, starting perpendicular to the ridden axis, bending into it close in (phantom origin) | `origin`, `axis`, `n`, `length`, `bend` 0..1, `spread`, `seed` |
| `grid` | local-origin grid in a plane, soft radial edge; the ridden arrow punches through its centre | `center`, `normal`, `half`, `n`, `edge_soft` |
| `glow` | emissive core sphere | `c`, `r`, `strength` |
| `dashes` | dashed line | `from`, `to`, `n` |
| `card` | 2D image card kept face-on to the camera (lettering stays 2D) | `image`, `pos`, `height` |

### Controls on any object
- `style`: `lit` (U8 library arrow look, the default for arrows), `glass` (U9 joiner: transparent body + Fresnel rim),
  `emit`, `grid`.
- `col`, `strength`, `alpha`.
- **`halo: {near, far}`**: a per-pixel fade on the camera's view distance. A long line dissolves ahead into the dark
  and its tip is never seen. There is no fog volume, so it adds no render cost.
- **`reveal: {anchor, near, far, mode}`**: a distance-driven reveal. The object is hidden while the camera is farther
  than `far` from `anchor` and fully shown inside `near`, with a smoothstep between. `mode: "alpha"` fades it in;
  `mode: "grow"` draws it in along its length. Retiming the camera never breaks a reveal.
- **`keys: [{f, alpha?, grow?}]`**: hand-keyed fades and growth, combined with reveal.

## Rules for builders
1. One recurring object = one `id` in every spec that shows it (R-CONTINUITY). Register it in OBJECTS.json yourself.
   The factory renders objects and never edits beat JSON or the registry.
2. One continuous camera move = one spec with camera keys. Do not write one spec or ticket per frame.
3. Use `samples` ≤ 64 (the spec is refused above that). Denoise stays on. There is no motion blur.
   Resolution by use: 480×270 for sketches, 960×540 for checks, 1280×720 or 1600×900 for layers that ship.
4. `profile`: Parity passed 2026-12-20 (DIAGNOSIS.md): `fast` (border crop to projected geometry) is the default, 5.7x CPU on sparse U8 arrow layers; set `persist` per-spec for bit-exact old settings.
5. Old per-beat scripts keep working through blender_lock unchanged. Move a shot to the factory when you next touch it.
- **`keys: [{f, swing?, move?}]`** (added 2026-12-20 U6): `swing` 0..1 lerps each arrow item's `pts` toward its `pts2` (same object regroups to a new direction, never a crossfade); `move: [x,y,z]` is a keyed location offset (copy slides back, machine exits).
