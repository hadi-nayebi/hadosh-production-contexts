# Arrow factory — design and two critiques (written before the first factory render)

Hadi rulings: 2026-12-20 05:13 (R-BLENDER-FACTORY: one arrow asset family shown many ways, continuous camera, Blender as the asset factory, fast with minimal overhead, images only where needed) and 05:14 (ness ride as one long scene: long extended arrow, halo hides the far end, distance-driven reveal near each local origin, punch-through with perpendicular joiners).

## Draft 0 (the obvious design)
- One `.blend` holding arrow/origin/grid/card objects.
- Per job: start Blender, load the .blend, edit, render, quit.
- Cache by spec hash.

## Critique 1 — check it against the evidence (DIAGNOSIS.md) and the queue
1. **Startup is not the main cost.** The evidence says so:
   - U8 B082.5 arrow layer: 0.18 s scene build, then ~44 s of path tracing for 13 arrows at 1280×720, 10 spp.
   - U9 ride: per-frame render is 58% of the wall time.
   - Draft 0 attacks the wrong term. The factory has to cut **per-sample cost**, and it has to cut it with render settings that do not change the look.
   - The levers are measured, not assumed, in the bench (bench_u8.py, one process, same frames):
     - emission light-sampling off for emissive arrows on the void;
     - render border cropped to the projected geometry;
     - light-path bounces trimmed;
     - persistent data.
   - A lever is adopted only if its pixels match the old output.
2. **A `.blend` as the source of truth is the wrong compartment.**
   - Library objects already live as JSON (u08_scene_lib.json), and continuity gate G8 reads JSON.
   - A binary .blend can't be diffed or reviewed, and it drifts from the JSON.
   - Fix: the look lives in code that copies the existing renderer, so there is one definition.
   - Objects are built from the JSON spec once per spec, not once per frame.
   - The `.blend` is only a saved snapshot for inspection, written on request.
3. **Per-job Blender plus a per-job lock ticket is the queue problem itself.**
   - Status at 05:13: 15 tickets, each paying lock wait, startup and scene build again.
   - Fix: one persistent worker per priority. It holds one ticket, drains many specs and frames, and exits when the job dir is empty.
   - Priority is still blender_lock's: the worker takes its ticket at its own priority.
4. **A persistent worker can starve the queue**, because it never releases its slot.
   - Fix: between frames, `should_yield()` reads `blender.queue/`. The worker gives the slot back (exit 75, runner re-queues) when:
     - a strictly higher-priority live ticket waits, or
     - a same-priority ticket has waited 20 min while the worker held the slot.
   - Minimum hold is 2 min, so one start is amortised.
   - Running renders are still never killed, the same rule blender_lock already has.
5. **Per-frame changes must not rebuild shaders.**
   - Reveal and fade alpha are object custom properties, read by shared materials through Attribute(OBJECT) nodes.
   - So one material serves every object of a style.
   - A per-frame change is a property write; Cycles re-syncs objects, not shaders.

## Draft 1
- `factory_core.py`:
  - look = u08_render_core: lit arrow, suns, glow; plus ride6 glass joiners and the green grid;
  - primitives: arrow, arrows, joiners, grid, glow, dashes, card.
- `factory_spec.py`: validation, camera interpolation, keyed/distance state, cache keys, yield rule. Pure python, unit-tested.
- `factory_speed.py`: render-setting levers, profile-named, applied before every render.
- `factory_worker.py`: one Blender process drains a job dir.
- `factory.py`: submit/status/runner/selftest.

## Critique 2 — check Draft 1 against Hadi's 05:14 ask and the continuity rules
1. **Halo as a fog volume would be slow** (volumes are the most expensive Cycles path) and would tint everything.
   - Fix: the halo is a per-pixel opacity ramp on camera **View Distance** inside the material: `fa_halo_near` → `fa_halo_far`, smoothstep.
   - So a single very long line dissolves ahead with zero extra geometry or samples.
2. **Distance reveal must be decided per frame from the camera, not keyed by hand.**
   - Otherwise every camera retime breaks the reveal.
   - Fix: `reveal: {anchor, near, far, mode: alpha|grow}`; `reveal_value()` is a smoothstep of the camera–anchor distance.
   - Mode `grow` draws joiners in from their far end toward the origin.
3. **Punch-through and perpendicular joiners must be geometry facts, not a camera trick.**
   - The grid is a real object with a normal along the ridden axis.
   - The long arrow passes through the grid's centre.
   - Joiners start in the plane perpendicular to the axis and, with `bend`, curve into the axis only close to the origin (the phantom-origin look, Hadi 23:48).
   - Same object on both sides of the grid.
4. **Camera keys must not stutter at a key on a long ride.**
   - Fix: Catmull-Rom (C1) through the keys, tested for speed continuity.
   - Held key pairs stand still (tested).
   - `linear` is available when exact per-frame cameras exist (the U8 proof).
5. **Cache keys must capture everything that changes pixels.**
   - Key = code hash + render + objects + per-frame camera + per-object state.
   - Planted tests: a camera, state or code change misses the cache.
6. **R-CONTINUITY / G8:** the factory renders objects; it does not register them.
   - Builders still register recurring objects in OBJECTS.json.
   - Specs carry the same object `id` across beats, so one object is rendered from one definition.
   - The factory never edits beat JSON or the registry (task constraint).
7. **Tag lettering stays 2D (R-KIND: face-on).**
   - Fix: `card` = image plane with a Track-To constraint to the factory camera, so it re-projects per frame.
   - Per-frame `proj.jsonl` also gives 2D tag layers their anchor points.

## Adopted (Draft 2 = what was built)
- The five modules above, and `proof/` holding the bench + parity runs.
- Profile default `fast` only after parity passes. Until then the factory default is `persist`, which keeps the existing render settings.
