# U1-SCENE-FROM-CODE: design note (H124, Dec 25 2026)

Goal: Unit 1's .blend is **generated**, not patched. `kit/build_unit.py <spec>` starts from an empty
factory file in one headless Blender run and writes `unit1-final/Atelier-Ravi-GEN.blend`.
A fix is an edit to the spec (or to a kit function), then a rebuild and a full re-verify.
FINAL and FIX1 are never written; they are only references for the proof.

## Professional basis (researched, cited)

1. **Blender Studio pipeline, Shot Builder / File Builder** (studio.blender.org/tools/addons/expo-manager/file_builder;
   studio.blender.org/tools/pipeline-overview/shot-production/shot-assembly; blender-studio-tools shot_builder README).
   Blender's own studio builds every shot file automatically from production data: assets live in library
   .blend files, are *linked* into the shot ("casting"), get library overrides only by asset type, the camera rig
   is linked from one rig file, editorial/audio is loaded into the VSE, and project-specific steps are
   Python *hooks* run in a fixed order (production → asset type → asset → sequence → shot). Configuration lives in
   the production repo as Python/JSON files. This is the model we copy.
2. **OpenUSD composition** (openusd.org SIGGRAPH 2019 "USD Composition"; layer stacks shot.usd = layout + sets).
   A shot is a stack of layers each holding only its own *opinions* (sets, layout, animation), composed in a fixed
   order; non-destructive, removing a layer restores what is under it. We do not adopt USD files (Blender's
   linking + overrides is the native equivalent); we adopt the **layer discipline**: the spec is split into
   ordered layers, each owning one kind of decision.
3. **Blender 4.3 manual**: Link & Append, Library Overrides (override hierarchy; local actions on overrides),
   Attribute node (Object / View Layer types to expose animated material values instead of overriding node trees,
   per the 2022 Overrides Workshop advice already cited in RD-SET-U1), Graph Editor Bezier keys (kit/sparse_keys.py).
4. **Deterministic rebuild** (standard build-system practice): same spec + same kit + same libraries → same file.
   The builder records input hashes in the output (`scene['build']`) and the proof re-runs from scratch every time.

Geometry is authored data, not code, in every one of these pipelines: models are asset files; what is
generated is the *assembly* (what is in the shot, where, how it moves, how it renders). So we do the same.

## Layers of the Unit 1 spec (`unit1-build/spec/`, JSON, applied in this order)

| # | Layer | Owns | Source |
|---|---|---|---|
| 0 | `render.json` | Cycles preset (kit/render_preset, filter width 1.5 = locked look via pixel_filter_width after KIT-FILTER), resolution, fps, colour management, frame range | dump-FIX1 scene |
| 1 | `sets.json` | Link `kit/workshop_set.blend` collection *Workshop set*; override hierarchy only for listed animated pieces (dictionary, CRT, tray roots, leaves, sign bench) | set-map.json (629 LINK, 17 OVERRIDE) |
| 2 | `assets.json` | Link Unit 1 prop library `unit1-build/assets/u1_props.blend` (lamp+rays, amber spill, Google, Echo, prompt card, desk words → LIB-DESKWORDS, the 36 MISMATCH set pieces that differ in Unit 1 pose/material) | set-map LOCAL 20 + MISMATCH 36 |
| 3 | `layout.json` | Per object: parent, world placement at rest, collection, visibility, Cycles visibility, holdout | dump-FIX1 objects (748) |
| 4 | `anim.json` | Every animation row (80): sparse Bezier keys (kit/sparse_keys) or rig (constraints/drivers), each tied to a narration beat by name (`beat: B004, offset_f`) so retimes move with the voice | keys-FIX1.json + REV-INV fixes |
| 5 | `look.json` | Animated material values exposed as Attribute-node inputs (Object or View Layer props), keyed sparse; 24 shader rows | dump-FIX1 materials + actions |
| 6 | `camera.json` | Camera rig from U1-CAM-RIG (Track To aim, rails, one eased value) | unit1-fix2/u1_cam_rig.py data |
| 7 | `sound.json` | Sequencer strips built by kit/audio (1 continuous score + 9 whole takes, same frames) | dump-FIX1 sequencer, U1-AUDIO-KIT |
| 8 | `fixes.json` | Nothing: fixes are not a layer. Each Unit 1 fix job edits the layer it belongs to (sign → anim, arcs → anim, tray → anim, camera → camera, dead channels → removed from anim). | — |

Builder (`kit/build_unit.py`): factory empty → apply layers 0–7 through kit functions (one function per layer,
the "hooks") → assert each layer's postconditions → write `scene['build']` (spec + kit + library hashes) →
save. It knows nothing about Unit 1; Unit 2 onward get their own spec folder.

## The one non-code input, made once

`u1_props.blend` (Unit-1-only geometry and materials) has to be extracted once from FIX1 in Blender
(geometry cannot come from dumps: they hold transforms, not vertices). That extraction is the same as
`kit/build_workshop_set.py` did for the set: copy listed objects, strip all animation and scene placement,
save as a library, then the props are an asset like any other. Later edits to a prop's geometry go into that
library (or into a kit builder for procedural props: labels, arrows, text).

## Proof (no picture needed except where data differs)

1. Pure Python, before Blender: spec round-trip — rebuilding FIX1's evaluated values from the spec layers
   (eval_fcurve on sparse keys, rig math) matches the FIX1 dumps on every frame 1–1356 within float32 floor,
   except rows listed as intended fixes (sign f1123–1356, removed dead channels, camera ≤0.05 px).
2. Blender, after build: `kit/eval_state` dump of GEN every frame vs FIX1 dump every frame
   (world matrix, visibility, colour/alpha, material exposed values, camera, curve bevel factors, shape keys,
   text body). Report lists every object × frame that differs; each difference must map to an intended fix.
3. Pixels only for differing boxes (expected: the sign box f1123–1356) plus 3 identity frames.
4. Gate (motion_audit, evaluated mode) on GEN, then INV-U1-RECHECK re-lists GEN.

## How the other Unit 1 workers plug in

Arcs (KIT-ARC-KEYS/U1-ARC-*), tray, pencil, camera rig, sign, clean channels: their verified sparse keys/rig data
become entries in `anim.json` / `camera.json` (the scripts' `apply(scene)` logic moves into kit functions the
builder calls). Set/desk words (RD-SET-U1, LIB-DESKWORDS): become `sets.json` / `assets.json`. Filter/enc/audio:
kit functions already; the builder calls them. `APPLY-ORDER.md` is retired once GEN passes; until then it stays
the fallback.

## Blender sessions needed (Ravi admits; I never queue on the lock)

1. **Extract + smoke** (~3–5 min, 1 thread): write `u1_props.blend`; test the three riskiest mechanisms on
   3 rows: animating curve `bevel_factor_end` on an overridden curve, Attribute-node material value on an
   overridden object, local action on an override. If any fails, the fallback for that row is decided from the
   result (e.g. driver from an object property) — no "unsure".
2. **Build + dump** (~5 min): build GEN, dump evaluated data every frame.
3. Rebuilds after any fix: same as 2.

## Risks (to be settled in session 1, not deferred)

- Overridable animation of curve/text data on linked props (14 curve rows).
- 36 MISMATCH set pieces: some may be Unit 3 poses baked into the set (tray matrix ×20) — the set's rest pose
  must be Unit 1's start pose or the override carries it; decided with RD-SET-U1's compare.
- Packed audio in FIX1: builder loads from source wavs and proves sample identity (U1-AUDIO-KIT).

## Object data animated by the shot (U1-SMOKE-CURVE, Dec 25 2026)
Override hierarchies use only Collections/Objects as boundary IDs; obdata is overridden only when it sits between two
overridden IDs (Blender lib_override.cc intermediary tagging). So every animated object-data property of a prop
(curve bevel factors, the stroke reveal) is exposed IN THE LIBRARY as a custom property on its object driving the data
1:1 (kit/rigs.expose_data_channel, session1_extract step 4b); the pencil stroke-follower rig is built in the library
too (rigs.stroke_follower_rig). The shot keys only object properties (build_unit L4_anim / L6b via
rigs.stroke_follower_keys) and asserts each such curve is an override whose driver reads the override object.
Static values on data the shot cannot edit (linked set/mover members, linked materials, rig-owned camera rotation)
are asserted equal to the library value instead of written.
