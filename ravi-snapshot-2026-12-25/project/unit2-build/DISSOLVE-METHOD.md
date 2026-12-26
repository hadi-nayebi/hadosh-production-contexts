# Unit 2 dissolve exits — method (U2-DISSOLVE-RESEARCH, Dec 25 2026 ~02:20 EST)

Research only. No Blender run, nothing in the film changed. Feeds U2-DISSOLVE (build) and REV-U2-DISSOLVE.

## Verdict

- **Old mechanism (FIX1, `opening/dissolve.py`) = shortcut.** For every object with `dissolves`, it makes a
  `Clear plate | <name>` copy (297 copies of 297 faded objects = 594 objects in all; corrected by INV-U2-DRAFT-FIX from REV-INV-U2-DRAFT) in a second view layer ("Under the prints"), keys `hide_render` **and
  `hide_viewport`** on each copy, and mixes the two layers in the compositor with a smoothstep factor keyed every
  frame. View layers render on every frame, so the unit renders twice on all 2,748 frames to fade objects on about
  250 of them. Also: per-object alpha keys (`fade()` in `motifs.py` keys `ob.color[3]` on every mesh/curve/font
  child), duplicated data, keyed `hide_viewport` (against the kit visibility standard), and a per-frame-keyed
  compositor socket.
- **Right way = one view layer, shared material alpha driven by one control per fade group.**
  - Every fadeable material mixes its surface shader with a white Transparent BSDF (or uses Principled Alpha).
  - The factor comes from an **Attribute node, type Instancer, name `sz_fade`** (0 solid, 1 gone; material opacity = 1 − value). It looks up the
    property on the instancing empty first and falls back to the object itself.
  - **One control per fade group** carries `sz_fade` with sparse keys (2 per event, Bezier auto-clamped,
    smoothstep-equivalent), plus the existing keyed-Constant `hide_render` after the exit through
    `asset_place.add_presence`.
  - In Cycles, a partly transparent surface lets the same share of shadow rays through. So **the contact shadow
    fades with the object automatically.** That was the stated reason for the old two-layer "single exposure"
    design, and Cycles gives it for free.

## Sources

- Blender 4.3 manual, Attribute node: Object type reads a custom property per object. **Instancer** type looks the
  property up on the instancer first (particle settings, then Geometry Nodes instance attributes, then the
  instancer object) and falls back to Object if the object isn't instanced.
  https://docs.blender.org/manual/zh-hant/4.3/render/shader_nodes/input/attribute.html
  (English 4.2 LTS page, same text: https://docs.blender.org/manual/en/4.2/render/shader_nodes/input/attribute.html).
  The same page notes that the `color` attribute returns the object's Viewport Display colour, which is the channel
  FIX1 keyed.
- Blender manual, Cycles passes note: Transparent BSDFs get special treatment. A partly transparent surface "is
  treated as if only part of the light rays can pass through", and a fully transparent one as if no surface is
  there. https://docs.blender.org/manual/en/2.82/render/layers/passes.html
- Mix Shader with a white Transparent BSDF, or Principled Alpha, as the standard fade; in Cycles, test stacked
  layers against Light Paths > Max Bounces > Transparent. https://blenderpro.net/blender-transparent-material/ ;
  https://foro3d.com/en/2026/february/three-methods-to-make-an-object-fade-in-blender.html
- Kit precedent already reviewed right way on Unit 1:
  - `kit/asset_place.py`: animated material values read through an Attribute node (Blender Studio "Rigging
    Shaders"); presence only through `key_presence`/`add_presence`.
  - `rig_control.py`: the shot keys only controls.

## Reusing Unit 1 patterns

| Unit 1 pattern | Dissolve use |
|---|---|
| Attribute **View Layer** (CRT inputs, one value per scene) | Not suitable for per-group fades. Use Attribute **Instancer** (per object/instance, same node and same Math-ADD exposure idea). |
| Rigid movers = linked collection instanced by a local empty | The empty **is** the fade control: key `sz_fade` on it. The material inside the library reads it through Instancer. No override needed. |
| Rigged asset with control empty + one override hierarchy | Key `sz_fade` on the control. Leaf materials read Instancer → falls back to Object. Where needed, a driver copies control → leaf `sz_fade` 1:1, the same driven-object-property path as the dictionary's 11 curve channels. |
| Unit-local objects built by the builder | Group root empty carries `sz_fade`. Members get a 1:1 driver from the root (one keyed control, members driven), or the builder parents them under an instanced collection. |
| `add_presence` (Constant `hide_render`) | Shown through the fade; hidden from the frame after opacity reaches 0. Entrance is the mirror. |
| Library rest value | The material uses `opacity = 1 − ADD(attr, 0)` (property stores *fade amount*, default 0), so every object without the property renders fully opaque. This matters because the manual says a missing attribute outputs 0. Same trick as the CRT Math ADD exposure, so other units render unchanged. |

**Property name:** `sz_fade` (0 = solid, 1 = gone). A missing property then means solid, by construction.

## Spec layer (schema)

New file `unit2-build/spec/fades.json`, read by a new `kit/fades.py` (L-layer called from `build_unit.py`
after placement, before presence):

```json
{
  "schema": "sz-fades/1",
  "property": "sz_fade",
  "groups": [
    {
      "id": "F-0419-slip",
      "control": "02.01 / slip",              // instancer empty, override control, or local group root
      "members": "children_recursive",        // or explicit list; derived from the dump, never guessed
      "kind": "exit",                          // exit | enter
      "first": 419, "last": 455,               // FIX1 frames, from dump of `dissolves` triplets
      "curve": "smoothstep",                   // FIX1 compositor curve t*t*(3-2t); Bezier auto-clamped keys reproduce it within the check tolerance
      "hide_after": true,                      // add_presence: hidden from last+1 (exit) / shown from first (enter)
      "asset_type": "card layer",
      "reason": "whole card layer clears at once (revision.withdraw)"   // ExitPlan reason, required
    }
  ]
}
```

Rows come from the INV-U2-DUMP of FIX1 (`dissolves` triplets per object, grouped by `(first, last, enter)` and
common ancestor). Known call sites in `opening/`:
- **exits:** 419–455, 1037–1063, 1228–1260, 1434–1469 (×2), 1704–1721, 2269–2281, 2464–2481;
- **enters:** 1478–1493, 1752–1777, plus per-object enters in `revision.py` lines 58/70 and `spatial.py` 3–19 /
  back+14.

The `spatial.py` rows may belong to another unit. The dump decides.

**Kit code needed (`kit/fades.py`, about 120 lines):**
1. `ensure_fade_material(mat)`: idempotent. Inserts Attribute(Instancer, `sz_fade`) → Math ADD 0 → Mix Shader
   (Transparent white, surface) before Material Output. Library materials get this **in the library file** (asset
   update session, backup first, like the set-expose session), never per shot.
2. `key_fade(control, first, last, kind)`: 2 sparse keys plus `add_presence`.
3. `drive_members(control, members)`: 1:1 driver for unit-local members that aren't instanced.
4. `check_spec(fades, dump)`: plain Python (below).
5. Remove from the generated scene: the second view layer, compositor nodes, `Clear plate` copies, per-object
   `color[3]` keys, and `hide_viewport` keys.
6. `exits.exit_dissolve` changes to call `key_fade` on the control instead of keying `color[3]` per object. Its
   docstring currently describes the FIX1 mechanism.

## Plain-Python check design (passes reference, fails known-bad)

Inputs: FIX1 dump (per-object `dissolves`, compositor mix keys) and GEN evaluated dump (per-frame
`sz_fade`-effective value per object, `hide_render`, view-layer count).

- **C1 coverage:** every FIX1 object with `dissolves` maps to exactly one group whose control drives it; no group
  has a member that FIX1 never faded.
- **C2 curve:** for every frame in every span, GEN effective opacity = FIX1 compositor mix factor (smoothstep of
  `(f−a)/(b−a)`) within 0.01. Outside spans: exactly 1 (shown) or hidden.
- **C3 presence:** hidden exactly from `last+1` (exit) or until `first−1` (enter), keyed Constant `hide_render`,
  never `hide_viewport`, and never visible at fade 1.
- **C4 one layer:** exactly 1 view layer with `use=True`, no compositor mix, zero objects named `Clear plate |*`.
- **C5 sparse:** each control's `sz_fade` curve has ≤ 2 keys per event; members carry no `sz_fade` keys (driven
  or instanced only).
- **C6 rest:** every material reading `sz_fade` yields opacity 1 when the property is missing (Math ADD 0 path
  present).
- **C7 overlap flag (look):** for each group, list member pairs whose projected bounds overlap on a span frame and
  whose depth separation is < 0.01 (stacked prints/text on plates). Per-surface alpha shows the lower layer through
  the upper one during the fade, where the old plate mix did not. Reported, not failed. The U2-BENCH dissolve frame
  goes to a reviewer's contact sheet.

**Known-bad fixtures** (each must fail its check):
- one member left unmapped (C1);
- linear instead of smoothstep, and a span shifted by 1 frame (C2);
- `hide_render` keyed Bezier, and `hide_viewport` keyed (C3);
- a second view layer left enabled (C4);
- per-frame keys on a control (C5);
- a material without the ADD path (C6).

The reference pass is FIX1's own dump transformed to the new form, the same approach as the Unit 1 round trip.

## Cost impact

- **Render:** one layer on all frames. Against RENDER-ROUTE, this removes the doubling trap (8.2–13.1 h) entirely.
  - The extra cost of transparency is only on span frames: about 250 frames carry a fading group (fixed exits and
    enters sum to 224 frames, plus per-object enters).
  - Each frame there pays 1 extra transparent hit per pixel covered (preset `transparent_max_bounces=5`, enough
    for 4 stacked layers).
  - Expected cost: negligible, under ~5% on those frames (estimate). U2-BENCH's dissolve frame measures it.
- **Fallback, only if C7 plus the reviewer's look shows a bad see-through on a group:** render that group's span
  frames a second time without the group, and mix in assembly with the same smoothstep in linear light (a
  plate-dissolve limited to those frames). Cost about 30–60 frames per affected group, about 4–9 min at 8.6 s/frame,
  instead of +2,748 frames. Decide per group from the rendered frame, not in advance.
- **Build:** about 15 min for kit + spec rows (U2-DISSOLVE estimate stands). Library material edit needs one short
  admitted Blender asset session; it can share the U2-ASSETS session.

## Open items (for U2-DISSOLVE / reviewer)

- Exact group list and member counts come from INV-U2-DUMP. Corrected count (REV-INV-U2-DRAFT, Cut-13 dump): 297 faded objects
  + 297 Clear plate copies = 594 objects; 594 colour curves (297 real + 297 plates), 297 hide_viewport curves (all on plates).
  In v1/FINAL the 7 exit groups (230 objects) became 2-key shrinks and the 76 flight-entrance fades were neutralised to alpha 1.0,
  so only the walnut cover roll (29 objects, Cut-13 f1478–1493) still fades. U2-FADES-KIT / U2-DISSOLVE scope is about 1 group;
  the other plates and flat alpha curves are deletions, not fades. FIX1 dump confirms.
- Whether each Unit 2 prop becomes an instanced library asset or stays builder-built decides the Instancer vs
  driver path per group. Both are covered above.
- C7 look judgement on the dissolve frame. Visible intended difference vs shipped (see-through during fade) must
  be listed in U2-COMPARE's intended-diff map.
