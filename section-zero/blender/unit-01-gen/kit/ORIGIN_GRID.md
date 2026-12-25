# kit/origin_grid.py: the local origin grid

> **Superseded for new work (Dec 24, 2026 23:06): use `kit/grid_asset.py` (GRID_ASSET.md): one stored asset kit/assets/grid.blend, linked into each unit, one Collection Instance per grid on its Hub, sparse grid_alpha keys. `bake_objects` below is the per-frame bake that bloated Unit 5 to 4.5 GB.**

**Standard (Hadi, Dec 23, 2026 19:20/19:39; redefined Dec 24, 2026 11:55–12:15).** A grid belongs to an origin and shows only while the view is in that origin's space. It is a visual grammar, not one fixed word: the look is shared, everything else is decided per grid for its scene. Research and numbers: `origin-grid/RESEARCH.md`; current per-scene plan: `origin-grid/grammar/GRAMMAR-PLAN.md`; full rule text: `~/workspace/custom-skills/section_zero_standards/SKILL.md` (grid as a concept, grid grammar).

**Shared by every grid (same everywhere, kit constants):** fading XY grid plus a Z axis at the origin, line style and colours, pulse-ring look, smooth dissolve inside the frame (no visible line end, frame edge ≤3/255), and **constant contrast while the grid is on**.

**Decided per grid (Spec inputs, never film-wide numbers):** which origin (`role`), appear/leave, duration, number of pulses and their words (zero, one or more), open and exit lengths, size (`L`), orientation (axes). Module `DEFAULT_*` values only fill what an event leaves unset; none of them can move, shorten, lengthen or refuse an event.

**Transitions between spaces** (G-HANDOVER in GRAMMAR-PLAN) are two overlapping events, one per origin: the distant/common grid holds while the camera slides to the tips, the local grid builds on landing, the distant grid dissolves on landing. Superseded: "the common origin never gets a grid" (Dec 23) — a common-origin grid is allowed where the plan declares it.

## One event = one `Spec`

```python
import sys; sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit')
import origin_grid as og
sp = og.Spec(origin, (x_axis, y_axis, z_axis), L,      # world point, local frame, median arrow length (= grid size)
             appear=1650, pulse_word=None, leave=1900,   # declared frames for THIS grid
             pulses=[1674],                              # () none, [word_frame, ...], or
                                                         # [dict(word=, peak_after_word=, pulse_len=), ...]
             cap='event',                                # default: one brightness cap for the whole event
             role='local',                               # 'local' or 'common' (which origin's space; reports/review)
             open_to_full=None, exit_thin=None, exit_retract=None, retract_len=None,   # per-event timing, None = default
             words=[(a, b), ...],                        # spoken word frames: exit may not start inside a word
             env='computer', z_axis=True, quiet=[(a, b)], name='u5-bend')
```

`origin` and `axes` can be callables `f -> value` (moving origin, e.g. the Unit 5 look-back fork). `pulse_word` is the old single-pulse form; `pulses` wins when given.

**`Spec.check()` refuses only objective faults:** leave not after appear; negative lengths; exit starting before appear; a pulse word spoken before the grid appears; an explicitly declared pulse starting before appear or ending after leave; the bright part of a pulse inside a quiet range; the exit starting inside a spoken word. **It never forces timing:** the old 70–100 frame window is gone. `min_hold` (default 60) and `settle_after` (default 20, with `sentence_end`) only add advisory notes to `sp.notes`. Undeclared pulse defaults are clipped to fit inside the event, and a default exit is scaled down to fit a short event. `allow_long` / `short_hold` are accepted for old callers; `short_hold` is kept as the builder's stated reason.

**Defaults (fill-ins only):** pulse 54 f, peak 4 f after the word; open to full 36 f; exit thin 18 f + retract 24 f (retract length 14 f).

## Adapter 1: keyed objects in an existing .blend (Units 5 and 6 rollout scenes, workshop and Cycles scenes)

```python
rep = []
og.bake_objects(bpy.context.scene, [sp1, sp2, ...], report=rep)   # all events of the unit in ONE call
```

- It builds **10,728 objects** once under the collection `Origin grid`: 38 lines × 280 pieces (`PIECES_PER_SIDE` 140: 96 fade pieces per side plus inner pieces no longer than `MAX_PIECE`, so a label/head mask step stays ≈0.11 of peak) under 38 parent empties that carry the line transform, plus 64 ring pieces, 23 Z dashes and 1 head. Pieces carry alpha keys only (simplified to 0.25/255); parents carry location/rotation/scale. Alpha is 0 and scale near-zero outside the events. Call it once per unit with all the events. Calling it again rebuilds the keys. Everything left in the .blend is ordinary objects and linear keys: no kit import, driver or handler is needed at render time.
- The material is Object-Info emission with alpha, the same recipe as `stage.material()`. `light.Renderer` (Units 5–7) and Cycles both read it. Every object is marked `flat=True` with no shadow.
- It calls `scene.frame_set(f)` on every event frame, because the camera, labels and arrows are read live there.
- Line, ring and Z widths are keyed in **pixels at the origin's depth** (line 1.5 px, principal axis 2.6 px, ring 4 px at its thickest). They stay the same on screen as the camera moves. If you change the camera, bake again.
- **Soft edge (Hadi, Dec 23 19:51: "it has to disappear and fade out, not sharply end").** No line may visibly end. Brightness is 1 inside 35% of the oval radius and smoothsteps to exactly 0 at the oval edge (outer 65%); width tapers to zero at the tip, with no width floor and no blunt cap. `light.Renderer` has no per-vertex alpha (its geometry is xyz + faces and its material is the object colour), so the fade is baked as 96 constant-alpha pieces per side, cut at equal brightness steps: neighbouring pieces differ by peak/96, and the last piece is 0. Label/head masks ramp over `MASK_RAMP` = 1.65 normalised units everywhere along a line, never as a hard cut. The dashed Z ruler keeps its tick ends on purpose: it is a ruler, not a grid line.
- Calm rules applied on every frame:
  - Every element's luminance × alpha is capped below the **dimmest visible arrow shaft** (found by object name: `Ray`, `Vector`, `shaft`, `Arrow`, `Bend`; pass `shaft_floor=` to override). With `cap='event'` (default since Dec 24) the floor is sampled every 3 frames over the held frames (`full_at`..`exit0`) and its minimum is used for **every** frame of the event, so the grid body keeps one contrast while it is on (Hadi 12:09: contrast must not drop). Build and exit fades still ramp smoothly; label and arrowhead masks stay local. `cap='frame'` is the legacy per-frame cap, in which the grid dimmed whenever shafts dimmed. The report adds `event_floor`, `event_floor_frames` and `frames_floor_below_event`.
  - Alpha goes to 0 inside **label cards** (`Tag |`, `Axis word`, `porcelain`, `lettering`, `pill`, `card`, `drum`, …), with 4 px padding and a 12 px soft edge.
  - Grid pieces that pass **in front of an arrowhead** (`Head`, `Tip`, `Cone`, …) fade out over it, so the grid never draws over a head or changes its pixel size.
  - Pass `rects=` or `heads=` callables `(f, cf) -> boxes` if a scene uses other names.
- `report` returns, per event: `cap`, `role`, the minimum edge-on angle (it must be ≥ 15°; if it is lower, keep the data frame and report it, never rotate it for looks), the dimmest shaft floor, and the number of masked pieces.

## Adapter 2: per-frame stage draw (rebuilding Units 5 and 6 from their authoring modules)

```python
og.stage_register(s)                                   # once, after `import stage as s`
# inside the per-frame loop, after s.camera(...):
og.stage_draw(s.f, sp, s, rects=og.stage_rects(s, s.f), shaft_floor=.25, heads=head_boxes)
```

It uses the same meshes and the same `state()` numbers through `s.put`. Coordinates are stage-local; stage decomposes them. The self-test checks that both adapters give identical widths and alphas.

## Pure numbers: `og.state(f, sp)`

`og.state(f, sp)` returns every line's grow, gauge, colour and alpha, plus the ring and the Z axis, at frame f. It needs no bpy, so use it for plots or checks.

## Self-test (run under the render-slot lock)

```sh
flock -w 60 /home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock \
  ~/workspace/tools/blender-4.3.2/blender -b --factory-startup -t 1 --python-exit-code 1 \
  -P kit/selftest_origin_grid.py -- origin-grid/selftest
```

The test builds a synthetic computer-space star and renders it with `light.Renderer`. It checks:
- (a) not edge-on;
- (b) the ring is visible at 400 px;
- (c) no grid pixel lands inside the label card;
- (d) arrowhead pixel sizes are unchanged against no-grid;
- (e) nothing in the grid is brighter than the dimmest shaft;
- (f) adapter parity;
- (g) `Spec` guards;
- (h) soft edge: each line rendered alone, differenced against background, grid light integrated across the line and smoothed over 9 px; near the end (outer 15% of the half length) the smoothed profile may not step more than 2/255 per pixel, and the last 5 px may not exceed 3/255. The full outer-zone step and the interior raster ripple are reported alongside.

Results go in `origin-grid/selftest/results.json`.

`origin-grid/selftest/cycles_check.py` proves adapter 1 in Cycles with the workshop environment.

## Fast bake (`bake_objects(..., fast=True)`, J39, Dec 24, 2026)

Opt-in. The default (`fast=False`) is the old code path, unchanged, so scripts already running or queued are not affected.
Why it exists: J33 measured the old bake at ~1.9 s per frame on every frame of every event (10,640 line pieces, ~21k
projections each frame), including held frames where nothing moves, frames before `frame_start` (e.g. `appear=-60`)
and after `frame_end` (e.g. `leave=frame_end+45`), with rows kept as millions of Python tuples and no progress output.

What `fast=True` changes:
1. **Clamped to the scene range.** Each event is visited only from `max(appear, frame_start)` to `min(leave, frame_end)`.
   The state at `frame_start` is computed from `state()` as usual, so a grid that is already at rest there starts at
   rest. The f1 and final-frame values match the old path (proven below). The `cap='event'` floor is still sampled
   over the declared hold, past `frame_end` too, exactly like the old path, so the contrast cap is identical.
2. **Held frames reuse the previous result.** If the camera, origin, axes, `state()`, the floor in use, label rects and
   arrowhead rects are all bit-identical to the frame before, nothing is re-projected. The run is keyed as one held
   stretch (`_bake_rows(..., cont=...)`), so a skipped frame HOLDS its value and never reads as "off".
3. **Compact rows.** One numpy block per computed frame (line pieces float32), keyed object by object at the end.
4. **Progress** every `progress_every` frames (default 50), flushed:
   `[origin_grid fast] <prefix> f<frame>  done/total frames (computed, held)  elapsed s  s/computed frame`.
   The report gains `bake_frames`, `frames_computed`, `frames_held` and `key_write_s`.
5. **Estimates without Blender:** `og.bake_frame_range(sp, fs, fe)`, `og.state_change_frames(sp, fs, fe)` (frames the
   fast bake computes if camera and labels are still; motion adds frames) and
   `og.bake_timeout(frames_left, s_per_frame, factor=1.5)` = frames left x measured s/frame x 1.5.

Equivalence (mocked bpy/mathutils, `origin-grid/fast-bake/test_equiv.py` + `mocks.py`; the pre-J39 kit is kept
there as `origin_grid.before-J39.py`). Both paths ran on the same synthetic scene: an event starting at -40 with a pulse, a
camera move, a moving label, an arrowhead, and a workshop event running past `frame_end`.
- Key simplification off: every visible value on every frame 1..frame_end is identical (max difference 1.2e-7,
  float32 noise), real 280-piece lines included (10,766 objects).
- Normal simplification: transforms, ring and Z are identical. Line-piece colour/alpha differ by at most 0.00098
  (= the existing .25/255 tolerance), because the old simplifier treats f1 as an interior point of a curve that starts
  at -40, and 23 pieces flip between alpha 0 and alpha <= 0.0007.
- Objects that are invisible on every scene frame (scale 1e-9 and alpha 0, e.g. a ring whose pulse lies outside the
  range) can carry a different parked location/colour. Nothing is drawn.
Still to check once in Blender (short, under the slot lock): bake one real scene both ways over a short range and
compare `fc.evaluate` on every grid object (real `mathutils`/`frame_set` instead of the mocks).

## Dashed straight lines (G-HANDOVER) — not in the kit yet

The dashed state of the straight shafts (straight lines from the common origin turn dashed as the camera closes in on the tips, then vanish behind the curved lines on landing) is currently built **per unit**, in `origin-grid/grammar/g3_build_u5v7.py`, not in `origin_grid.py`: 14 dashes per shaft at 55% duty, pieces of the shaft's own mesh and material, alpha-keyed in and out, tip-side dashes vanishing last; plus a glow run along the straight shafts on "straight lines from the distant origin". Move it into the kit when a second unit needs it (Unit 7+ bent-space visits).

## Where each unit uses it

Per-scene beats, frames and TASTE/OBJ labels: `origin-grid/grammar/GRAMMAR-PLAN.md` (17 beats, Units 4–6; Unit 6 now ends on the house local grid, which carries into Unit 7). Unit 4 is drawn by its own renderer, not this kit (see `origin-grid/grammar/U4-CONTRAST.md`). The Dec 23 per-unit list (A1/A2 pulses, B 1648–1726, C peak 2927, D2 f505–594 pulse f543, no common-origin grid) is superseded and kept only in git history.

## Rect cache (opt-in, K1, Dec 24, 2026)
`og.bake_objects(..., fast=True, rect_cache=True)`. Default `rect_cache=False` leaves the J39 fast path's values unchanged.
- Label, head and shaft scans walk a candidate list built once by name and type (`_SceneIndex`), not all scene objects every frame. Hidden, zero-alpha and zero-scale candidates are still skipped on each frame.
- Rects and floor are computed once per frame number and reused by every spec and by the `cap='event'` floor sampling. Custom callables are memoised by frame, so they must depend only on the frame. For custom label patterns with the index, use `og.indexed_rect_fns(scene, label_patterns=...)`.
- Masks skip any rect whose padded screen box is at least SOFT px from the piece's box. The ramp is exactly 1 there, so the output is bit-identical.
- Prints `[origin_grid rects] ...`, which splits rect/floor time from projection+mask time. The report's last entry carries `rect_timing`.
- Proof: `origin-grid/fast-bake/test_k1_rect_cache.py` (mock, PASS) and `k1_check.py` / `run_k1.sh` (real Blender, needs the render slot).
