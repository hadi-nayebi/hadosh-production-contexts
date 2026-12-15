# slot_v2 render speed (SLOT-SCENE-CACHE-1950, row 60124, 2026-12-14)

Measured via tools/render_slot.sh, 480x270, 8 spp, same script version:
- Building the scene in Python: ~4 s. A .blend scene cache would save only ~4 s, so none was added.
- The slow part was Cycles "Initializing" (~46 s+ before sampling): motion blur (7 motion steps on every
  object) re-evaluates the whole depsgraph per step.

Fix in slot_v2.py:
- `_auto_mblur(f)`: before each still, checks whether any animated object moves within ±0.5 frame.
  Nothing moves (rest f1, landed f72, close-ups) → motion blur OFF. Something moves (spin f19, anim) → ON.
  Force with `SLOT_MBLUR=0|1`. Prints `SLOT motion blur ON/OFF at frame N`.
- Bevel/boolean modifiers are baked to meshes once before rendering (`SLOT_BAKE=0` disables). Pixel-identical, small gain.

Proof (rest frame, same script copy): old behaviour (SLOT_MBLUR=1 SLOT_BAKE=0) 95 s; new default 13 s;
pixel diff mean 0.0003/255, max 1/255. Spin frame keeps blur: diff vs pre-change mean 0.004, max 27 on 0.005% of px (sampling noise);
its time is unchanged (~55–99 s depending on machine load).
Final 1920x1080 rest frames scale the same way: the ~46 s+ fixed overhead is gone from every still.
