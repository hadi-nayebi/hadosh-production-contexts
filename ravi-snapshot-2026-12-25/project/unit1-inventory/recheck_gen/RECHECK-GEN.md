# Section Zero · Unit 1 · re-list against the generated file

INV-U1-RECHECK · GEN dump unit1-inventory/recheck_gen/dump-GEN.json · target `unit1-final/Atelier-Ravi-GEN.blend` · old list INV-METHOD-U1 (FIX1) + REV-INV-U1 verdicts · spec `unit1-build/spec`

**Rows:** 126 (item 32, animation 80, scene 14). **Status:** mapped 126. **GEN-checked rows failing:** 0.

## Sessions (evidence the builder inputs exist)

| Log | OK | Marks | First fail lines |
|---|---|---|---|
| assets-session.log | yes | DESK WORDS LINK PASS | SET CLEAN COMPARE FAIL<br>FAIL linked set renders like the Unit 3 workshop (look_match) mean 0.38 levels, p99 2, big 0.687% |
| llm-session.log | yes | U1 LLM SESSION DONE |  |
| set-expose-session.log | yes | SET EXPOSE COMPARE PASS, SET EXPOSE RENDER PASS, CHECK SET ALL OK, SETS.JSON PATCHED, DESK WORDS LINK PASS | Traceback (most recent call last): |
| dict-session.log | yes | DICT LIB OK, DICT LINK PASS, U1 DICT SESSION DONE |  |
| session1.log | yes | SESSION1 EXTRACT OK, SESSION1 SMOKE OK |  |
| gen-build.log | yes | BUILD OK, SAVED |  |

## Self-test of the GEN checks (synthetic good dump + known-bad mutations)

- PASS synthetic good dump: 0 row fails, 0 global fails
- PASS known-bad caught: Words arc baked per frame again (A009)
- PASS known-bad caught: CRT Putty look key missing (A006)
- PASS known-bad caught: workshop room built in-file again (I29)
- PASS known-bad caught: tray instancer yields no instances
- PASS known-bad caught: LANGUAGE MODELS sign shrinks away again
- PASS known-bad caught: camera keyed per frame again (A079)
- PASS known-bad caught: old dash object present again (A033)
- PASS known-bad caught: leaf shape-key driver missing (A013)
- PASS known-bad caught: stroke reveal driver removed, keys left on curve data (A031)
- PASS known-bad caught: Echo keys left on curve data under its driver (exposed channel)
- PASS known-bad caught: Ray.003 driver reads another object (exposed channel)
- PASS known-bad caught: From words to numbers start keys differ from spec (exposed channel)
- PASS known-bad caught: ENGLISH instancer lost its hide_render keys
- PASS known-bad caught: absence by 1e-4 scale again
- PASS legit card grow+shrink (1e-4 -> 1 -> 1e-4, parts render-hidden while tiny) PASSES G-SCALEHIDE
- PASS known-bad caught: card text visible while card still ~0 scale (f506-510) -> G-SCALEHIDE
- PASS known-bad caught: audio packed again (S10)
- PASS known-bad caught: flat keyed channel again (S11)
- PASS known-bad caught: Direction head scale channel missing from spec -> A023 NO COUNTERPART
- PASS known-bad caught: Ember look param missing from spec -> A062 NO COUNTERPART

## Global checks on GEN

- PASS G-BAKED no per-frame baked keys on editable objects or scene look props — none
- PASS G-SCALEHIDE every frame an object renders at <1e-3 world scale it is render-hidden (absence = hide_render; grow/shrink allowed); GEN scale keys = spec — {'objects_ever_tiny': 55, 'tiny_object_frames': 56572, 'visible_while_tiny': 'none', 'held_at_zero': 'none', 'gen_scale_curves_vs_spec': '39 near-zero curves equal spec'}
- PASS G-VIEWPORT hide_viewport never keyed — none
- PASS G-SIGN LANGUAGE MODELS sign present at the end (scale 1, not render-hidden) — {'scale_last': [1.0, 1.0, 1.0], 'hide_last': [0.0]}
- PASS G-HIDE every planned hide_render carrier is keyed (42) — all keyed
- PASS G-INSTANCE every instancer empty yields evaluated instances at the last frame — {'Instance | B007 | On the back bench': 11, 'Instance | B008 | Tray • drop': 2, 'DW | WORDS': 6, 'DW | NUMBERS': 8, 'DW | ENGLISH': 8, 'DW | 1, 2, 3': 6}
- PASS G-STAMP builder stamp present with verify result — ['spec', 'inputs', 'kit', 'verify', 'log']

## Every old row → new construction

| ID | Kind | Thing | Old verdict (fix) | New construction | Status | GEN |
|---|---|---|---|---|---|---|
| I01 | item | Dictionary / lift or move this root | shortcut (RD-SET-U1) | linked rigged asset, one override hierarchy; motion = drivers from the control ×39 | mapped | PASS |
| I02 | item | Camera / Wide → Tray | right | local camera built by kit/rigs.camera_dolly_rig (one eased dolly value, rails, Track To) ×1 | mapped | PASS |
| I03 | item | B003 / Curl | right | props-library group, override hierarchy (local actions) ×3 | mapped | PASS |
| I04 | item | B004 / Prompt card | right | props-library group, override hierarchy (local actions) ×12; replaced by a procedural ink-dash stroke (kit/ink_dash GN, 2 Reveal keys) ×12 | mapped | PASS |
| I05 | item | B008 / Tray • drop | shortcut (RD-SET-U1) | linked collection instanced by a local keyed empty ×2 | mapped | PASS |
| I06 | item | B001 / Numbers | shortcut (LIB-DESKWORDS) | linked collection instanced by a local keyed empty ×5 | mapped | PASS |
| I07 | item | B001 / Words | shortcut (LIB-DESKWORDS) | linked collection instanced by a local keyed empty ×4 | mapped | PASS |
| I08 | item | B002 / English | shortcut (LIB-DESKWORDS) | linked collection instanced by a local keyed empty ×5 | mapped | PASS |
| I09 | item | B003 / First numbers | shortcut (LIB-DESKWORDS) | linked collection instanced by a local keyed empty ×4 | mapped | PASS |
| I10 | item | Workshop / CRT terminal and keyboard | shortcut (RD-SET-U1) | props-library group, linked (no override) ×1; props-library group, override hierarchy (local actions) ×26; linked set (static, no override) ×173 | mapped | PASS |
| I11 | item | Brush pot | shortcut (RD-SET-U1) | linked set (static, no override) ×42 | mapped | PASS |
| I12 | item | Cherry / apron | shortcut (RD-SET-U1) | linked set (static, no override) ×1 | mapped | PASS |
| I13 | item | Cherry / brass inlay | shortcut (RD-SET-U1) | linked set (static, no override) ×1 | mapped | PASS |
| I14 | item | Fitted planks | shortcut (RD-SET-U1) | linked set (static, no override) ×1 | mapped | PASS |
| I15 | item | Fitted planks.001 | shortcut (RD-SET-U1) | linked set (static, no override) ×1 | mapped | PASS |
| I16 | item | Fitted planks.002 | shortcut (RD-SET-U1) | linked set (static, no override) ×1 | mapped | PASS |
| I17 | item | Fitted planks.003 | shortcut (RD-SET-U1) | linked set (static, no override) ×1 | mapped | PASS |
| I18 | item | Fitted planks.004 | shortcut (RD-SET-U1) | linked set (static, no override) ×1 | mapped | PASS |
| I19 | item | Ink dish | shortcut (RD-SET-U1) | linked set (static, no override) ×1 | mapped | PASS |
| I20 | item | Ink dish / inside | shortcut (RD-SET-U1) | linked set (static, no override) ×1 | mapped | PASS |
| I21 | item | Mortise / endcap | shortcut (RD-SET-U1) | linked set (static, no override) ×1 | mapped | PASS |
| I22 | item | Mortise / endcap.001 | shortcut (RD-SET-U1) | linked set (static, no override) ×1 | mapped | PASS |
| I23 | item | Mortise / endcap.002 | shortcut (RD-SET-U1) | linked set (static, no override) ×1 | mapped | PASS |
| I24 | item | Mortise / endcap.003 | shortcut (RD-SET-U1) | linked set (static, no override) ×1 | mapped | PASS |
| I25 | item | Mortise / plug | shortcut (RD-SET-U1) | linked set (static, no override) ×1 | mapped | PASS |
| I26 | item | Mortise / plug.001 | shortcut (RD-SET-U1) | linked set (static, no override) ×1 | mapped | PASS |
| I27 | item | Mortise / plug.002 | shortcut (RD-SET-U1) | linked set (static, no override) ×1 | mapped | PASS |
| I28 | item | Mortise / plug.003 | shortcut (RD-SET-U1) | linked set (static, no override) ×1 | mapped | PASS |
| I29 | item | Atelier • room | shortcut (RD-SET-U1) | linked set (static, no override) ×390 | mapped | PASS |
| I30 | item | B007 / On the back bench | shortcut (U1-SIGN-KEEP, RD-SET-U1) | linked collection instanced by a local keyed empty ×10 | mapped | PASS |
| I31 | item | Cherry / hardwood bench surface | shortcut (RD-SET-U1) | linked set (static, no override) ×1 | mapped | PASS |
| I32 | item | Window wash | shortcut (RD-SET-U1) | linked set (static, no override) ×1 | mapped | PASS |
| A001 | animation | CRT / Bezel chamfer · Map Range input 3 | right | view-layer property "look/CRT / Bezel chamfer/Map Range/3/0" keyed on the scene (7 keys), read by an Attribute(View Layer) node in the library material | mapped | PASS |
| A002 | animation | CRT / Case seams · Map Range input 3 | right | view-layer property "look/CRT / Case seams/Map Range/3/0" keyed on the scene (7 keys), read by an Attribute(View Layer) node in the library material | mapped | PASS |
| A003 | animation | CRT / Deep teal · Map Range input 3 | right | view-layer property "look/CRT / Deep teal/Map Range/3/0" keyed on the scene (7 keys), read by an Attribute(View Layer) node in the library material | mapped | PASS |
| A004 | animation | CRT / Ivory ABS · Map Range input 3 | right | view-layer property "look/CRT / Ivory ABS/Map Range/3/0" keyed on the scene (7 keys), read by an Attribute(View Layer) node in the library material | mapped | PASS |
| A005 | animation | CRT / Phosphor · Glow input 1 | right | view-layer property "look/CRT / Phosphor/Glow/1/0" keyed on the scene (9 keys), read by an Attribute(View Layer) node in the library material | mapped | PASS |
| A006 | animation | CRT / Putty · Map Range input 3 | right | view-layer property "look/CRT / Putty/Map Range/3/0" keyed on the scene (7 keys), read by an Attribute(View Layer) node in the library material | mapped | PASS |
| A007 | animation | B001 / LLM / phosphor · Math input 1 | right | view-layer property "look/B001 / LLM / phosphor/Math/1/0" keyed on the scene (2 keys), read by an Attribute(View Layer) node in the library material | mapped | PASS |
| A008 | animation | B001 / Words · scale | shortcut (U1-ARC-WORDS) | sparse keys on instancer empty DW / WORDS (3 keyed / 0 static channels; U1-ARC-WORDS) | mapped | PASS |
| A009 | animation | B001 / Words · location | shortcut (U1-ARC-WORDS) | sparse keys on instancer empty DW / WORDS (3 keyed / 0 static channels; U1-ARC-WORDS) | mapped | PASS |
| A010 | animation | B001 / Numbers · scale | shortcut (U1-ARC-NUMBERS) | sparse keys on instancer empty DW / NUMBERS (3 keyed / 0 static channels; U1-ARC-NUMBERS) | mapped | PASS |
| A011 | animation | B001 / Numbers · location | shortcut (U1-ARC-NUMBERS) | sparse keys on instancer empty DW / NUMBERS (3 keyed / 0 static channels; U1-ARC-NUMBERS) | mapped | PASS |
| A012 | animation | B002 / turning leaf 1 · scale | right | driver inside kit/assets/dictionary.blend from DICT / controls (leaf_1, leaf_2, leaf_3, close); shot keys only the control; presence = Constant hide_render keys on the leaf override (U1-HIDE-RENDER) | mapped | PASS |
| A013 | animation | B002 / turning leaf 1 · shape key value | right | driver inside kit/assets/dictionary.blend from DICT / controls (leaf_1, leaf_2, leaf_3, close); shot keys only the control | mapped | PASS |
| A014 | animation | B002 / turning leaf 2 · scale | right | driver inside kit/assets/dictionary.blend from DICT / controls (leaf_1, leaf_2, leaf_3, close); shot keys only the control; presence = Constant hide_render keys on the leaf override (U1-HIDE-RENDER) | mapped | PASS |
| A015 | animation | B002 / turning leaf 2 · shape key value | right | driver inside kit/assets/dictionary.blend from DICT / controls (leaf_1, leaf_2, leaf_3, close); shot keys only the control | mapped | PASS |
| A016 | animation | B002 / turning leaf 3 · scale | right | driver inside kit/assets/dictionary.blend from DICT / controls (leaf_1, leaf_2, leaf_3, close); shot keys only the control; presence = Constant hide_render keys on the leaf override (U1-HIDE-RENDER) | mapped | PASS |
| A017 | animation | B002 / turning leaf 3 · shape key value | right | driver inside kit/assets/dictionary.blend from DICT / controls (leaf_1, leaf_2, leaf_3, close); shot keys only the control | mapped | PASS |
| A018 | animation | B002 / English · scale | shortcut (U1-ARC-ENGLISH) | sparse keys on instancer empty DW / ENGLISH (3 keyed / 0 static channels; U1-ARC-ENGLISH) | mapped | PASS |
| A019 | animation | B002 / English · location | shortcut (U1-ARC-ENGLISH) | sparse keys on instancer empty DW / ENGLISH (3 keyed / 0 static channels; U1-ARC-ENGLISH) | mapped | PASS |
| A020 | animation | From words to numbers · bevel_factor_end | right | object property data/bevel_factor_end/0 keyed on the override, driving the curve data one-to-one (kit/rigs.expose_data_channel, U1-SMOKE-CURVE) | mapped | PASS |
| A021 | animation | B003 / First numbers · scale | shortcut (U1-ARC-123) | sparse keys on instancer empty DW / 1, 2, 3 (3 keyed / 0 static channels; U1-ARC-123) | mapped | PASS |
| A022 | animation | B003 / First numbers · location | shortcut (U1-ARC-123) | sparse keys on instancer empty DW / 1, 2, 3 (3 keyed / 0 static channels; U1-ARC-123) | mapped | PASS |
| A023 | animation | Direction / head · scale | right | sparse keys, local action on the override (3 keyed / 0 static channels; FIX1) | mapped | PASS |
| A024 | animation | From words to numbers · bevel_factor_start | right | object property data/bevel_factor_start/0 keyed on the override, driving the curve data one-to-one (kit/rigs.expose_data_channel, U1-SMOKE-CURVE) | mapped | PASS |
| A025 | animation | B004 / Prompt card · location | right (U1-CLEAN-CHANNELS) | sparse keys, local action on the override (1 keyed / 2 static channels; FIX1, U1-CLEAN-CHANNELS) | mapped | PASS |
| A026 | animation | B004 / Prompt card · rotation_euler | right (U1-CLEAN-CHANNELS) | sparse keys, local action on the override (2 keyed / 1 static channels; FIX1, U1-CLEAN-CHANNELS) | mapped | PASS |
| A027 | animation | B004 / Prompt card · scale | right | sparse keys, local action on the override (3 keyed / 0 static channels; FIX1) | mapped | PASS |
| A028 | animation | B004 / Pencil • tip drives the stroke · scale | right | stroke-follower rig in the props library (U1-PENCIL-PATH / U1-SMOKE-CURVE): pencil Follow Path on the stroke, ["draw"] on the stroke drives bevel + offset; shot keys ["draw"] | mapped | PASS |
| A029 | animation | B004 / Pencil • tip drives the stroke · location | shortcut (U1-PENCIL-PATH) | stroke-follower rig in the props library (U1-PENCIL-PATH / U1-SMOKE-CURVE): pencil Follow Path on the stroke, ["draw"] on the stroke drives bevel + offset; shot keys ["draw"] | mapped | PASS |
| A030 | animation | B004 / Pencil • tip drives the stroke · rotation_euler | shortcut (U1-PENCIL-PATH) | stroke-follower rig in the props library (U1-PENCIL-PATH / U1-SMOKE-CURVE): pencil Follow Path on the stroke, ["draw"] on the stroke drives bevel + offset; shot keys ["draw"] | mapped | PASS |
| A031 | animation | B004 / A single idea · bevel_factor_end | right | stroke-follower rig in the props library (U1-PENCIL-PATH / U1-SMOKE-CURVE): pencil Follow Path on the stroke, ["draw"] on the stroke drives bevel + offset; shot keys ["draw"] | mapped | PASS |
| A032 | animation | B005 / Junction · scale | right | sparse keys, local action on the override (3 keyed / 0 static channels; FIX1) | mapped | PASS |
| A033 | animation | B005 / Alternative 1.1 · bevel_factor_end | shortcut (U1-DASH-METHOD (spec/u1-dash-strokes.json)) | replaced: one procedural ink-dash stroke per path (kit/ink_dash, U1-DASH-METHOD); reveal = 2 linear keys on the modifier | mapped | PASS |
| A034 | animation | B005 / Alternative 1.2 · bevel_factor_end | shortcut (U1-DASH-METHOD (spec/u1-dash-strokes.json)) | replaced: one procedural ink-dash stroke per path (kit/ink_dash, U1-DASH-METHOD); reveal = 2 linear keys on the modifier | mapped | PASS |
| A035 | animation | B005 / Alternative 1.3 · bevel_factor_end | shortcut (U1-DASH-METHOD (spec/u1-dash-strokes.json)) | replaced: one procedural ink-dash stroke per path (kit/ink_dash, U1-DASH-METHOD); reveal = 2 linear keys on the modifier | mapped | PASS |
| A036 | animation | B005 / Alternative 2.1 · bevel_factor_end | shortcut (U1-DASH-METHOD (spec/u1-dash-strokes.json)) | replaced: one procedural ink-dash stroke per path (kit/ink_dash, U1-DASH-METHOD); reveal = 2 linear keys on the modifier | mapped | PASS |
| A037 | animation | B005 / Alternative 1.4 · bevel_factor_end | shortcut (U1-DASH-METHOD (spec/u1-dash-strokes.json)) | replaced: one procedural ink-dash stroke per path (kit/ink_dash, U1-DASH-METHOD); reveal = 2 linear keys on the modifier | mapped | PASS |
| A038 | animation | B005 / Alternative 2.2 · bevel_factor_end | shortcut (U1-DASH-METHOD (spec/u1-dash-strokes.json)) | replaced: one procedural ink-dash stroke per path (kit/ink_dash, U1-DASH-METHOD); reveal = 2 linear keys on the modifier | mapped | PASS |
| A039 | animation | B005 / Alternative 1.5 · bevel_factor_end | shortcut (U1-DASH-METHOD (spec/u1-dash-strokes.json)) | replaced: one procedural ink-dash stroke per path (kit/ink_dash, U1-DASH-METHOD); reveal = 2 linear keys on the modifier | mapped | PASS |
| A040 | animation | B005 / Alternative 2.3 · bevel_factor_end | shortcut (U1-DASH-METHOD (spec/u1-dash-strokes.json)) | replaced: one procedural ink-dash stroke per path (kit/ink_dash, U1-DASH-METHOD); reveal = 2 linear keys on the modifier | mapped | PASS |
| A041 | animation | B005 / Alternative 1.6 · bevel_factor_end | shortcut (U1-DASH-METHOD (spec/u1-dash-strokes.json)) | replaced: one procedural ink-dash stroke per path (kit/ink_dash, U1-DASH-METHOD); reveal = 2 linear keys on the modifier | mapped | PASS |
| A042 | animation | B005 / Alternative 2.4 · bevel_factor_end | shortcut (U1-DASH-METHOD (spec/u1-dash-strokes.json)) | replaced: one procedural ink-dash stroke per path (kit/ink_dash, U1-DASH-METHOD); reveal = 2 linear keys on the modifier | mapped | PASS |
| A043 | animation | B005 / Alternative 2.5 · bevel_factor_end | shortcut (U1-DASH-METHOD (spec/u1-dash-strokes.json)) | replaced: one procedural ink-dash stroke per path (kit/ink_dash, U1-DASH-METHOD); reveal = 2 linear keys on the modifier | mapped | PASS |
| A044 | animation | B005 / Alternative 2.6 · bevel_factor_end | shortcut (U1-DASH-METHOD (spec/u1-dash-strokes.json)) | replaced: one procedural ink-dash stroke per path (kit/ink_dash, U1-DASH-METHOD); reveal = 2 linear keys on the modifier | mapped | PASS |
| A045 | animation | B001 / LLM / phosphor · Math.001 input 1 | right | view-layer property "look/B001 / LLM / phosphor/Math.001/1/0" keyed on the scene (2 keys), read by an Attribute(View Layer) node in the library material | mapped | PASS |
| A046 | animation | B006 / Two possibilities · scale | right | sparse keys, local action on the override (3 keyed / 0 static channels; FIX1) | mapped | PASS |
| A047 | animation | Echo / opening · bevel_factor_end | right | object property data/bevel_factor_end/0 keyed on the override, driving the curve data one-to-one (kit/rigs.expose_data_channel, U1-SMOKE-CURVE) | mapped | PASS |
| A048 | animation | Echo / junction · scale | right | sparse keys, local action on the override (3 keyed / 0 static channels; FIX1) | mapped | PASS |
| A049 | animation | Echo / fork · bevel_factor_end | right | object property data/bevel_factor_end/0 keyed on the override, driving the curve data one-to-one (kit/rigs.expose_data_channel, U1-SMOKE-CURVE) | mapped | PASS |
| A050 | animation | Echo / fork.001 · bevel_factor_end | right | object property data/bevel_factor_end/0 keyed on the override, driving the curve data one-to-one (kit/rigs.expose_data_channel, U1-SMOKE-CURVE) | mapped | PASS |
| A051 | animation | B006 / next step · scale | right | sparse keys, local action on the override (3 keyed / 0 static channels; FIX1) | mapped | PASS |
| A052 | animation | B007 / Numeral glint · Math input 1 | right | instancer attribute "glint" on DW / 1, 2, 3, read by Attribute(Instancer) in the desk-words library (LIB-DESKWORDS) | mapped | PASS |
| A053 | animation | B007 / Lamp · scale | right | sparse keys, local action on the override (3 keyed / 0 static channels; FIX1) | mapped | PASS |
| A054 | animation | Bulb / opaline amber · Glow input 1 | right | view-layer property "look/Bulb / opaline amber/Glow/1/0" keyed on the scene (4 keys), read by an Attribute(View Layer) node in the library material | mapped | PASS |
| A055 | animation | CRT / Bezel chamfer · Map Range.001 input 3 | right | view-layer property "look/CRT / Bezel chamfer/Map Range.001/3/0" keyed on the scene (4 keys), read by an Attribute(View Layer) node in the library material | mapped | PASS |
| A056 | animation | CRT / Case seams · Map Range.001 input 3 | right | view-layer property "look/CRT / Case seams/Map Range.001/3/0" keyed on the scene (4 keys), read by an Attribute(View Layer) node in the library material | mapped | PASS |
| A057 | animation | CRT / Deep teal · Map Range.001 input 3 | right | view-layer property "look/CRT / Deep teal/Map Range.001/3/0" keyed on the scene (4 keys), read by an Attribute(View Layer) node in the library material | mapped | PASS |
| A058 | animation | CRT / Ivory ABS · Map Range.001 input 3 | right | view-layer property "look/CRT / Ivory ABS/Map Range.001/3/0" keyed on the scene (4 keys), read by an Attribute(View Layer) node in the library material | mapped | PASS |
| A059 | animation | CRT / Putty · Map Range.001 input 3 | right | view-layer property "look/CRT / Putty/Map Range.001/3/0" keyed on the scene (4 keys), read by an Attribute(View Layer) node in the library material | mapped | PASS |
| A060 | animation | B007 / On the back bench · location | shortcut (U1-ARC-SIGN) | sparse keys on instancer empty Instance / B007 / On the back bench (1 keyed / 2 static channels; U1-ARC-SIGN, U1-CLEAN-CHANNELS) | mapped | PASS |
| A061 | animation | B007 / On the back bench · scale | shortcut (U1-SIGN-KEEP) | sparse keys on instancer empty Instance / B007 / On the back bench (3 keyed / 0 static channels; U1-ARC-SIGN) | mapped | PASS |
| A062 | animation | Ember · Glow input 1 | right | view-layer property "look/Ember/Glow/1/0" keyed on the scene (2 keys), read by an Attribute(View Layer) node in the library material | mapped | PASS |
| A063 | animation | Ray · bevel_factor_start | right | object property data/bevel_factor_start/0 keyed on the override, driving the curve data one-to-one (kit/rigs.expose_data_channel, U1-SMOKE-CURVE) | mapped | PASS |
| A064 | animation | Ray.001 · bevel_factor_start | right | object property data/bevel_factor_start/0 keyed on the override, driving the curve data one-to-one (kit/rigs.expose_data_channel, U1-SMOKE-CURVE) | mapped | PASS |
| A065 | animation | Ray.002 · bevel_factor_start | right | object property data/bevel_factor_start/0 keyed on the override, driving the curve data one-to-one (kit/rigs.expose_data_channel, U1-SMOKE-CURVE) | mapped | PASS |
| A066 | animation | Ray.003 · bevel_factor_start | right | object property data/bevel_factor_start/0 keyed on the override, driving the curve data one-to-one (kit/rigs.expose_data_channel, U1-SMOKE-CURVE) | mapped | PASS |
| A067 | animation | Ray.004 · bevel_factor_start | right | object property data/bevel_factor_start/0 keyed on the override, driving the curve data one-to-one (kit/rigs.expose_data_channel, U1-SMOKE-CURVE) | mapped | PASS |
| A068 | animation | Ray.005 · bevel_factor_start | right | object property data/bevel_factor_start/0 keyed on the override, driving the curve data one-to-one (kit/rigs.expose_data_channel, U1-SMOKE-CURVE) | mapped | PASS |
| A069 | animation | B007 / Google / phosphor · Math input 1 | right | view-layer property "look/B007 / Google / phosphor/Math/1/0" keyed on the scene (2 keys), read by an Attribute(View Layer) node in the library material | mapped | PASS |
| A070 | animation | B007 / Google / phosphor · Math.001 input 1 | right | view-layer property "look/B007 / Google / phosphor/Math.001/1/0" keyed on the scene (2 keys), read by an Attribute(View Layer) node in the library material | mapped | PASS |
| A071 | animation | Binding / spine · scale | right (U1-CLEAN-CHANNELS) | driver inside kit/assets/dictionary.blend from DICT / controls (leaf_1, leaf_2, leaf_3, close); shot keys only the control | mapped | PASS |
| A072 | animation | B008 / closing hinge · rotation_euler | right (U1-CLEAN-CHANNELS) | driver inside kit/assets/dictionary.blend from DICT / controls (leaf_1, leaf_2, leaf_3, close); shot keys only the control | mapped | PASS |
| A073 | animation | Dictionary / Left signatures · shape key value | right | driver inside kit/assets/dictionary.blend from DICT / controls (leaf_1, leaf_2, leaf_3, close); shot keys only the control | mapped | PASS |
| A074 | animation | Dictionary / Left typeset leaf · shape key value | right | driver inside kit/assets/dictionary.blend from DICT / controls (leaf_1, leaf_2, leaf_3, close); shot keys only the control | mapped | PASS |
| A075 | animation | Dictionary / Right signatures · shape key value | right | driver inside kit/assets/dictionary.blend from DICT / controls (leaf_1, leaf_2, leaf_3, close); shot keys only the control | mapped | PASS |
| A076 | animation | Dictionary / Right typeset leaf · shape key value | right | driver inside kit/assets/dictionary.blend from DICT / controls (leaf_1, leaf_2, leaf_3, close); shot keys only the control | mapped | PASS |
| A077 | animation | B008 / Tray • drop · location | shortcut (U1-TRAY-SPARSE) | sparse keys on instancer empty Instance / B008 / Tray • drop (1 keyed / 2 static channels; U1-CLEAN-CHANNELS, U1-TRAY-SPARSE) | mapped | PASS |
| A078 | animation | B008 / Tray • drop · rotation_euler | shortcut (U1-TRAY-SPARSE) | sparse keys on instancer empty Instance / B008 / Tray • drop (1 keyed / 2 static channels; U1-CLEAN-CHANNELS, U1-TRAY-SPARSE) | mapped | PASS |
| A079 | animation | Camera / Wide → Tray · location | shortcut (U1-CAM-RIG) | camera rig (U1-CAM-RIG): one eased "dolly" value on Camera rig / controller, rails + Track To; no camera keys | mapped | PASS |
| A080 | animation | Camera / Wide → Tray · rotation_euler | shortcut (U1-CAM-RIG) | camera rig (U1-CAM-RIG): one eased "dolly" value on Camera rig / controller, rails + Track To; no camera keys | mapped | PASS |
| S01 | scene | Render engine Cycles CPU, 3 samples, 0 bounces, 5 transparent, persistent data | right | render.json L0 + kit/render_preset (Cycles CPU, 3 samples, 0 bounces, 5 transparent, persistent) | mapped | PASS |
| S02 | scene | Pixel filter: Cycles filter_width 1.5 (default Blackman-Harris) | right (KIT-FILTER) | kit/render_preset: cycles.filter_width 1.5 Blackman-Harris (KIT-FILTER) | mapped | PASS |
| S03 | scene | Output 1280x720 30 fps, Standard view transform | right | render.json L0: 1280x720, 30 fps, Standard | mapped | PASS |
| S04 | scene | World plain black, background is lit room geometry | right | render.json world "Atelier" plain black (L0) | mapped | PASS |
| S05 | scene | load_post handler _on_blendfile_load_post | right | factory startup build; only Blender-bundled handlers expected | mapped | PASS |
| S06 | scene | Embedded texts: 4 font licences + START HERE readme | right | not in GEN: font licences ship as OFL files in kit/fonts; no embedded texts expected | mapped | PASS |
| S07 | scene | Fonts packed in file (merged Fraunces) | right | fonts live in kit/fonts, referenced relatively by kit/assets/desk_words.blend (fonts repath 00:47) | mapped | PASS |
| S08 | scene | Set materials (Body diffuse + Bounce emission) local in this file | shortcut (RD-SET-U1) | set materials come from linked kit/workshop_set.blend; CRT values via Attribute(View Layer) | mapped | PASS |
| S09 | scene | Beat-prop materials local (card, ink, stroke, junction) | right | beat-prop materials come from linked unit1-build/assets/u1_props.blend | mapped | PASS |
| S10 | scene | Audio: 10 packed VSE strips (music + 9 takes) | right (RD-AUDIO) | sound.json L7 via kit/audio: 1 score + 9 takes from source WAVs (sample-identical, U1-AUDIO-KIT) | mapped | PASS |
| S11 | scene | 30 keyed channels that never change value | shortcut (U1-CLEAN-CHANNELS) | flat channels removed; static values in spec anim.static (U1-CLEAN-CHANNELS) | mapped | PASS |
| S12 | scene | Current render route: changed boxes of f81-1121 from FIX1 composited over locked frames (crop2.py) | right (U1-CROP2-RSE) | render route: changed-stretch render with kit/eval_state frame signatures (U1-CROP2-RSE, EVAL-STATE-ATTRS, RSE-SCENE-PROPS); not a scene property | mapped |  |
| F23 | scene | Desk-letter holes (#1, #3): FA-J23 merged Fraunces | right (U1-LETTER-PROOF) | desk words from kit/assets/desk_words.blend (merged Fraunces); letter proof frame still owed (U1-LETTER-PROOF) | mapped | PASS |
| F27 | scene | ENGLISH wedge (#2) + NUMBERS: FA-J27 offset -> bevel_depth | right (U1-LETTER-PROOF) | desk words from kit/assets/desk_words.blend (ENGLISH/NUMBERS bevel_depth); proof owed (U1-LETTER-PROOF) | mapped | PASS |

## NEW rows in GEN (not in the old list) — need the method review

| Object | Type | Lib | Role | Constraints | Modifiers | F-curves | Drivers |
|---|---|---|---|---|---|---|---|
| B005 / Alternative 1 • dashed stroke | CURVE | local | control/rig | [] | ['NODES'] | 2 | 0 |
| B005 / Alternative 2 • dashed stroke | CURVE | local | control/rig | [] | ['NODES'] | 2 | 0 |
| Camera rig / aim | EMPTY | local | control/rig | ['FOLLOW_PATH'] | [] | 0 | 1 |
| Camera rig / aim rail | CURVE | local | control/rig | [] | [] | 0 | 0 |
| Camera rig / camera rail | CURVE | local | control/rig | [] | [] | 0 | 0 |
| Camera rig / controller | EMPTY | local | control/rig | [] | [] | 1 | 0 |
| DICT / controls | EMPTY | override | control/rig | [] | [] | 4 | 0 |
| DW / 1, 2, 3 | EMPTY | local | instancer | [] | [] | 8 | 0 |
| DW / ENGLISH | EMPTY | local | instancer | [] | [] | 7 | 0 |
| DW / NUMBERS | EMPTY | local | instancer | [] | [] | 7 | 0 |
| DW / WORDS | EMPTY | local | instancer | [] | [] | 7 | 0 |
| Instance / B007 / On the back bench | EMPTY | local | instancer | [] | [] | 5 | 0 |
| Instance / B008 / Tray • drop | EMPTY | local | instancer | [] | [] | 2 | 0 |
