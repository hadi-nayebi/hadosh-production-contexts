# SCENE LAYER: PROPOSAL (awaiting Hadi consent; not implemented)
Drafted 2026-12-14 19:05 EST by Ravi-main from Hadi 19:01: "background belongs to the scene… film → unit → scenes → beats… think about it, explore, research."

## What established practice says
- Film grammar: act → sequence → scene → shot. A **scene** = continuous place and time, so the setting (background) is a scene property by definition. A **shot** = one camera setup.
- Animation/VFX pipelines: sequence → shot, with **environments/sets** stored once as assets and reused by many shots.
- OpenTimelineIO (open editorial interchange standard, JSON): Timeline → Stack → Track → Clip. Nested compositions behave like a clip. A **Transition** sits *between two adjacent items*, and its in/out offsets may not extend beyond either neighbour, which is the same rule as our internal-consistency check. (opentimelineio.readthedocs.io, Timeline Structure)

## Where our system matches and where it should differ
1. **Scene = setting occurrence. Adopt it.** Hierarchy: video → unit (story chapter: purpose, grammar, theme) → scene (a stretch inside one place/look: background, camera rig, light/material) → beat (speech take + words + its events).
2. ~~Split setting from scene~~ SUPERSEDED by Hadi 19:08 (see CORRECTION below). Old text: A *setting* is defined once at video level: the workshop, the void, the computer interior, the boat table. Each has a kind (`none | image | video | 3d`), an asset reference and default parameters. A *scene* is one occurrence of a setting in time, inside a unit, and references the setting by id. The same setting reused across units (the void in U5, U6, U8…) is defined once, never copied. This is the film "set" and the VFX "environment asset".
3. **Background motion lives inside the scene, anchored to its beats.** The scene's background track holds the zoom, pan, infinite zoom, 3D camera path or visible/invisible state as events `{anchor: beat/word in this scene, off}`. Infinite zoom = one continuous track across the scene's beats, so it never restarts at a beat.
4. **Void = setting kind `none`** (or any setting with state invisible). A halo or 3D void look is a separate setting of kind `image` or `3d`. Choosing which void is a JSON decision.
5. **Shots are not a container for us.** Our beats are speech units, not camera cuts. The camera rig is a scene property, and camera moves are events anchored to beats. Making "shot" a fifth layer would duplicate beat boundaries.
6. **Scene transitions are elements between adjacent scenes** (OTIO-style): crossfade, dissolve to void, push-in, with offsets bounded by both neighbouring scenes. That makes them deterministically checkable.
7. **Unit/scene boundary conflict.** A setting often continues across a unit boundary (the void runs U5 → U6). The tree stays strict: scenes never straddle units. The scene is split at the boundary, both halves reference the same setting, and they carry the background track state across with unit `carry_out` → `carry_in`. The compiler sees the same setting and continuous state, so nothing visibly cuts. Rejected alternative: scenes as a separate track outside units. It breaks "one unit file is self-consistent".

## Checks this adds (generic, in core) — revision 2
- Every beat belongs to exactly one scene. Scenes tile their unit with no gap or overlap.
- Each scene holds its own background decision (asset pointer into assets/ or none, visible/invisible state, motion track, grammar bundle). There is no video-level "setting" object to reference; a background asset pointer must resolve in assets/, and background events anchor only to beats or words inside that scene.
- A transition's offsets fit inside both neighbouring scenes.
- A carry across a unit boundary matches on both sides (carry_out end state = carry_in start state); each side keeps its own scene decision, so either can later diverge.

## Migration (atomic, about 10 min per unit) — revision 2
- Core checker + planted tests first.
- C4-WRAP per unit: wrap all beats in one scene holding the unit's current background decision (asset pointer or none, state, motion). Zero visual change, identity-checked.
- C4-SPLIT per unit: split scenes where the background (and its grammar/asset bundle) actually changes, from the PDF visual narration.
- No settings library: assets are reused by pointer into assets/; each scene's decision is its own and may diverge (A/B). Row 58017 (U5 void) built its background as a self-contained object so it moves into a scene unchanged.

## Questions for Hadi — revision 2
- Yes/no to video → unit → scene → beat, where unit is the top-down story lens, beat the bottom-up audio lens, and scene the middle visual lens (background + grammar/asset bundle), with no "setting" object and assets reused by pointer.
- Which of the five overlay lenses (camera, music phrase, motif thread, continuity, variant fork) should land first, if any?

## CORRECTION (Hadi 2026-12-14 19:08): no shared video-level settings
Hadi: "different units that are in the void… don't necessarily share that background… the redundancy is actually necessary because that's where you can over time create variations… some level of redundancy at a small percentage is useful… for their stability and maturity over time."
- Each SCENE owns its full background definition (kind none|image|video|3d, asset, state, motion track). Nothing is defined once at video level and referenced.
- Two void scenes start as copies and are free to diverge; that divergence is where variations and A/B grow.
- Optional `derived_from: <scene id>` records lineage only (where the copy came from). It is never resolved at render time, so changing one scene never changes another.
- Checker: no cross-scene background references; derived_from may point anywhere but is informational.
- Migration: SETTINGS-LIB row dropped. C4-WRAP copies each unit's current background into its scene(s).

## REVISION 2 (Hadi 2026-12-14 19:13): three lenses, no "setting" layer
Supersedes the setting/scene split and the copy-everything reading of the 19:08 correction.
- **Unit = top-down, story architecture**: opening, build-up, characters, climax; the information stages of the argument.
- **Beat = bottom-up, transcript/audio delivery**: separate takes so pauses, placement, intonation and speed can be managed on their own.
- **Scene = the middle, visual lens**: a group of beats sharing one background AND the bundle of visual grammar and assets tied to it. When the background changes, many assets change together, so the scene is the funnel that lets them flip at once. A unit can hold several scenes. Scenes compose units; beats compose scenes.
- **Assets**: reuse by pointer into assets/ is right (that's why the directory exists). The scene holds the DECISION: which background asset (or none), its visible/invisible state, its motion track, and the grammar bundle. No video-level "setting" object; the asset directory already is the shared layer.
- Two void scenes can point to the same halo asset, yet each carries its own decision, so either can change independently.

## Five more lenses (proposed)
Rule: only one nested tree holds time (unit → scene → beat). Other lenses are OVERLAYS: named spans whose start/end are anchors into that tree, so every lens stays deterministically checkable and none creates a second clock.
1. **Camera lens (shot)**: continuous camera moves/setups. Nests inside a scene and may span several beats. It holds lens, rig and path.
2. **Music lens (phrase)**: musical sections and bars, top-down from the score. It cuts across beats and scenes, anchored to beat openings, and ducking derives from beats.
3. **Motif lens (thread)**: setup → payoff chains across units (13 arrows, boatness, "back to 13"). Cross-cutting pointers; the checker verifies every payoff has its setup earlier.
4. **Continuity lens (object lifetime)**: when each object enters, persists and leaves, including carry_out → carry_in across scenes and units. The checker refuses an object that appears with no entry or vanishes with no exit.
5. **Variant lens (fork)**: A/B/C spans at the level of the varying thing, with the same end_state so downstream never breaks.
(Also considered: attention/emphasis focus, pace/energy curve, locale/caption variants.)
