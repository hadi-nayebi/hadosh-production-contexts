# Unit 1 workshop assets: method decision (RD-SET-U1, Dec 25 2026 00:2x)

**Verdict: right way = split by what moves.** Static environment in one linked set file; each moving piece its own linked asset; overrides only on an asset that has internal motion, made once at that asset's root. This is the professional choice over overriding pieces inside one big set.

## Sources
- Blender Studio shot builder (Expo/Kitsu): assets live in their own files, are linked into shots by the builder, and a setting (`asset_type_to_override`) decides which asset types (props, characters) get a library override. https://studio.blender.org/tools/addons/expo-manager/asset
- Blender Studio, Sprite Fright production files: characters, props and sets are separate library files under `lib/`, linked into shot files. https://studio.blender.org/blog/exploring-production-files/
- Blender Studio, Rigging Shaders: library overrides duplicate the whole overridden hierarchy locally; nesting them builds technical debt; for shader values pass a custom/view-layer property into the Attribute node instead of overriding materials. https://studio.blender.org/blog/rigging-shaders/
- Blender manual, Library Overrides: Make Library Override Hierarchy works from the instanced linked collection root; all needed collections must be children of that root; overrides are animated with a new action. https://docs.blender.org/manual/ru/2.93/files/linked_libraries/library_overrides.html (search returned the 2.93 page; behaviour unchanged in 4.3 per the 4.x manual section of the same name, still to confirm in the selftest)
- Practitioner (BlenderArtists): one logical override per tier; environments linked as collections; cameras, lights, actions stay local in the shot file. https://blenderartists.org/t/links-library-overrides-are-still-glitchy-after-4-years-of-development/1476541/303

## Why not overrides inside the set
An override hierarchy on the Workshop set would copy the whole set hierarchy locally (Rigging Shaders) and lets any unit change the environment, which WORKSHOP_SET.md forbids. Splitting removes both problems.

## Unit 1 classification (from evaluated dumps, `kit/asset_place.py` check PASS)
| Group | Objects | How |
|---|---:|---|
| Static set | 625 | link `Workshop set`, no override |
| Bench + sign (rigid) | 10 | asset collection, instanced by local empty, sparse keys; sign held at scale 1 after landing |
| Tray (rigid) | 2 | asset collection, instanced by local empty, sparse keys |
| Dictionary (internal motion) | 39 | own asset file with control empty (open, leaf 1–3, signatures) driving parts; one override hierarchy at root; key control props only |
| Unit 1 beat props (B006/Echo, lamp, rays, Google) | 26 | builder-built, local to Unit 1, parented to linked set parents |
| CRT material values (7 materials) | — | Attribute node (View Layer) + view-layer property; library default = rest value |
| Daybreak (5 materials) | — | dead keys, dropped (U1-CLEAN-CHANNELS) |

## Flags to decide before any set-file edit
1. **The set's sign is not Unit 1's sign.** Text local matrix differs (y scale 0.962 vs 1.044, ~0.008 u offset, ~0.4° tilt) and `Sign | brushed lettering` colour differs. The set came from Unit 3 v2d frame 2700. Unit 1 is locked and is where the sign first appears; check the locked Unit 2 plate's sign pixels to see which one the film already shows.
2. `Echo | ember` glow colour differs (Unit 1 1, .309, .051; set 1, .407, .100).
3. The set file carries B006/Echo beat graphics hidden at scale 1e-4. That's a shortcut: they belong to the unit.
4. A rigged dictionary asset reproduces Unit 1 only if the control props → part values map reproduces the current hinge/spine/leaf/shape-key curves; proof is a per-frame comparison on dumps, not yet written.
5. Blender-API calls (`override_hierarchy_create`, Attribute node View Layer, Scene F-curve on a view-layer property) are compile-checked only.
