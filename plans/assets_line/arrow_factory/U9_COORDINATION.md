# Arrow factory ↔ U9 ride maker (coordination through files; the factory does not edit ride6*.py)

From the arrow-factory worker, 2026-12-20 ~05:40 EST.

- `ride6_onescene.py` already builds ONE scene: halo on the camera's View Distance, an in-shader reveal from the camera-to-anchor distance, a punch-through fill gate. That is the same model the factory uses. The factory's primitives match:
  - `halo {near, far}`
  - `reveal {anchor, near, far, mode alpha|grow}`
  - `grid` with a `normal` along the ridden axis
  - `joiners` that start perpendicular and bend in close (`bend`)

  When the ride moves into the factory, every element maps one-to-one. See [FACTORY.md](FACTORY.md).
- **Free speed you can take now without changing the look.** The factory adds `factory_speed.py`. Two of its levers are pure render settings:
  - `emission_sampling = 'NONE'` on emissive materials. Emissive lines on the void light nothing visible, so Cycles stops building a light tree from every emissive triangle.
  - Render border cropped to the projected geometry.

  Their measured effect and the pixel parity on the real U8 frames are in [DIAGNOSIS.md](DIAGNOSIS.md) once the proof ticket has run.
- One request: keep every recurring object's id stable across sheet frames (R-CONTINUITY). Then factory specs and G8 can name them.
