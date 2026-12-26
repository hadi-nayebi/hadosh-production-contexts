# Workshop set: one linked environment for every workshop unit

`kit/workshop_set.blend` is the workshop as a single static set: room, workbench,
brush jar, dictionary, CRT terminal + keyboard, ceramic tray, the shared
"Window wash" sun, and the **LANGUAGE MODELS sign as real geometry at rest scale**
on the back bench. It was extracted from the Unit 3 v2d scene (frame 2700 rest pose)
by `kit/build_workshop_set.py`; all beat collections and all animation were removed.
`kit/check_set.py` proves it: linking the set into an empty scene and rendering
matches the same set rendered from the Unit 3 source exactly (mean difference
0.00 levels, identical brightness histogram, mean 111.71).

Why the sign needed restoring: in the Unit 2–3 scenes the sign's parent sits at
scale 0.0001 because the fast backdrop plate carries the sign in the picture.
In a linked set that would mean no sign, breaking Hadi's rule (the sign appears
in Unit 1 and never disappears). Here it is scale 1, where Unit 1 left it.

## How a unit scene uses it

1. **Link, don't append.** File → Link → `kit/workshop_set.blend` → Collection →
   **Workshop set**. (In code: `bpy.data.libraries.load(path, link=True)` with
   `dst.collections = ['Workshop set']`, then link it into the scene collection,
   as `kit/check_set.py` does.) The set stays one file: fix the workshop once,
   every unit that links it gets the fix.
2. **Add your own camera.** The set carries the wide workshop camera only so the
   set file renders as itself. A unit scene adds/animates its own camera and
   points `scene.camera` at it; the linked camera is never the render camera.
3. **Library overrides, only where listed.** To move the whole set or hide a
   subcollection, make a library override on the Workshop set collection.
   The dictionary root, CRT root and tray root may be overridden so a unit can
   animate them (they are flight origins). Nothing else gets overridden.

## What must never be overridden

The environment look is identical in every workshop unit (Hadi's decision standard),
so these are not per-unit choices:

- the **Window wash** sun: energy 2.87, colour (1.0, 0.93, 0.82), angle 0.0105,
  rotation (0.6879, 0, −1.1325) — shadows must match across units;
- the **LANGUAGE MODELS sign**: never hidden, shrunk, moved or recoloured;
- set **materials** (Body diffuse + Bounce emission contract; the fast tray
  renderer reads Glow/Body/Bounce only);
- the **render preset** (`kit/render_preset.py`) and Standard view transform.

If the workshop itself must change, change it in `workshop_set.blend` (rebuild with
`kit/build_workshop_set.py` from the then-current unit scene, or edit and re-run
`kit/check_set.py`), never as a one-unit override.

## Fast tray path note

Units 2–4 render tray actors over a Cycles backdrop plate of this workshop.
A backdrop plate for a new unit is one Cycles render of the linked set from the
unit's held camera; the sign is in the plate because it is in the set.
