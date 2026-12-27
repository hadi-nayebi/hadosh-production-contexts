# Section Zero · Unit 1 · Build-method inventory (INV-U1)

Every item on screen and every animation in Unit 1, with **how it is built**. No verdicts here: an independent review worker judges each row against professional Blender practice next (Hadi, Dec 24, 2026 23:47).

- Current scene (being rendered): `unit1-final/Atelier-Ravi-FIX1.blend`
- Locked original: `unit1-final/Atelier-Ravi-FINAL.blend` (differences listed in section 6)
- Frames 1–1356 at 30 fps (0:45.17). Data: one read-only Blender dump of each file (`unit1-inventory/inv_method/dump_build.py`), no save, no render.

## 1. Totals

| What | Count |
|---|---|
| Items (top-level objects with their children) | 32 |
| Objects in the scene | 748 |
| Animation rows (one per animated datablock × property) | 80 |
| Animated objects | 185 |
| Materials | 97 |
| Images | 0 |
| Linked libraries | 0 |
| Audio / sequencer strips | 10 |

**Animation methods found** (a row can carry more than one):

| Method | Rows |
|---|---|
| sparse keys | 67 |
| per-frame baked keys | 13 |
| Rows with constraints | 0 |
| Rows with drivers | 0 |
| Rows with NLA | 0 |

## 2. Scene-wide build

| Part | How it is built |
|---|---|
| Render engine | CYCLES; samples 3, adaptive False, denoise False, max_bounces 0, transparent 5, device CPU, persistent True, filter 1.5, light_tree False |
| Output | 1280×720 @ 100%, 30 fps, view transform Standard, look None, exposure 0.0 |
| Render route | see note below the table |
| World / background | Atelier, nodes: , images: none, animated: no |
| Compositor | off |
| Motion blur / transparent film | False / False |
| Camera | Camera | Wide → Tray |
| Markers | B001@27, B002@216, B003@345, B004@514, B005@585, B006@699, B007@836, B008@1124, B009 s1@1287 |
| Frame handlers / embedded scripts | {'load_post': ['_on_blendfile_load_post']} / dm-mono-OFL.txt, fraunces-OFL.txt, lora-OFL.txt, oswald-OFL.txt, START HERE • Unit 1 |
| Linked libraries | none: everything is local to this file |
| Fonts | Bfont Regular (<builtin>); DM Mono Regular (DMMono_400Regular.ttf, packed); Fraunces Bold.001 (Fraunces_700Bold-merged.ttf, packed); Lora Bold (Lora_700Bold.ttf, packed); Oswald Bold (Oswald_700Bold.ttf, packed) |
| Images | none |
| Node groups | none |
| Audio | Music (one continuous score, volume only) ch1 f1–1291 score.wav packed; B001 ch2 f27–174 B001.wav packed; B002 ch2 f216–329 B002.wav packed; B003 ch2 f345–490 B003.wav packed; B004 ch2 f514–546 B004.wav packed; B005 ch2 f590–685 B005.wav packed; B006 ch2 f699–797 B006.wav packed; B007 ch2 f836–1087 B007.wav packed; B008 ch2 f1124–1258 B008.wav packed; B009 ch2 f1287–1340 B009.wav packed |

Render route note: Unit 1 is rendered with full Cycles from this scene (PIPE-UNIFY.md). The current Units 1–2 correction render (`render-s1-u1/run_u1.sh`, `crop2.py`) renders only the changed boxes of frames 81–1121 from FIX1 and from FINAL and composites them over the locked FINAL frames.

## 3. Items

One row per top-level object (with all its children). "Built" = data types; "Library" = linked or local to this file; "Source script" = build scripts whose text contains the item name (name match, not proof of authorship).

| ID | Item | Category | Objects | Built (data) | Materials / shader nodes | Images / fonts | Library | Constraints / modifiers | Animated objects | Source script |
|---|---|---|---|---|---|---|---|---|---|---|
| I01 | Dictionary \| lift or move this root | Book | 39 | mesh 33, empty 4, text 2 | 15: AddShader, BsdfDiffuse, Emission | Bfont Regular | local 39 | BEVEL, WEIGHTED_NORMAL | 9 | kit/labels.py, unit1-ravi-v4/scripts/inspect_book_crt.py, work/cut13/opening/workshop/book.py, work/cut13/opening/workshop/verify.py |
| I02 | Camera \| Wide → Tray | Camera | 1 | camera 1 | 0:  | — | local 1 | — | 1 | kit/arrows.py, kit/build_workshop_set.py, kit/check_set.py, kit/film_frame.py |
| I03 | B003 \| Curl | Card / pencil / arrow | 3 | empty 1, mesh 1, curve (bevel) 1 | 1: AddShader, BsdfDiffuse, Emission | — | local 3 | BEVEL, WEIGHTED_NORMAL | 2 | unit1-ravi-v4/scripts/apply_v4.py, unit1-ravi-v4/scripts/make_changes_log.py, unit1-ravi-v5/scripts/apply_v5.py, work/cut13/opening/workshop/book.py |
| I04 | B004 \| Prompt card | Card / pencil / arrow | 24 | curve (bevel) 14, empty 3, mesh 7 | 8: AddShader, BsdfDiffuse, Emission | — | local 24 | BEVEL, WEIGHTED_NORMAL | 16 | work/cut13/opening/workshop/choreography.py, work/cut13/opening/workshop/cues.py, work/cut13/opening/workshop/verify.py |
| I05 | B008 \| Tray • drop | Card / pencil / arrow | 2 | empty 1, mesh 1 | 4: AddShader, BsdfDiffuse, Emission | — | local 2 | — | 1 | work/cut13/opening/workshop/setpiece.py |
| I06 | B001 \| Numbers | Desk word / lettering | 5 | empty 2, text 3 | 3: AddShader, BsdfDiffuse, Emission | Oswald Bold | local 5 | — | 1 | fixes-u12/fix_u12.py, fixes-u12/probe.py, fixes-u12/visible.py, kit/arrows.py |
| I07 | B001 \| Words | Desk word / lettering | 4 | empty 2, text 2 | 2: AddShader, BsdfDiffuse, Emission | Fraunces Bold.001 | local 4 | — | 2 | fixes-u12/fix_u12.py, fixes-u12/probe.py, fixes-u12/visible.py, kit/test_unit1_regression.py |
| I08 | B002 \| English | Desk word / lettering | 5 | empty 2, text 3 | 3: AddShader, BsdfDiffuse, Emission | Lora Bold | local 5 | — | 1 | fixes-u12/fix_u12.py, fixes-u12/probe.py, fixes-u12/visible.py, kit/build_workshop_set.py |
| I09 | B003 \| First numbers | Desk word / lettering | 4 | empty 2, text 2 | 2: AddShader, BsdfDiffuse, Emission, MapRange, Math, SeparateXYZ, TexCoord | Fraunces Bold.001 | local 4 | — | 2 | fixes-u12/fix_u12.py, fixes-u12/probe.py, fixes-u12/visible.py, kit/test_unit1_regression.py |
| I10 | Workshop \| CRT terminal and keyboard | Light / lamp | 200 | text 38, mesh 144, empty 7, curve (bevel) 11 | 23: AddShader, BsdfDiffuse, BsdfTransparent, Emission, LayerWeight, MapRange, Math, MixShader, SeparateXYZ, TexCoord, ValToR | Bfont Regular, DM Mono Regular | local 200 | BEVEL, WEIGHTED_NORMAL | 60 | kit/build_workshop_set.py, kit/check_set.py, work/cut13/opening/workshop/choreography.py, work/cut13/opening/workshop/crt.py |
| I11 | Brush pot | Other | 42 | empty 10, mesh 32 | 7: AddShader, BsdfDiffuse, Emission | — | local 42 | BEVEL, WEIGHTED_NORMAL | 0 | work/cut13/opening/workshop/setpiece.py |
| I12 | Cherry \| apron | Other | 1 | mesh 1 | 1: AddShader, BsdfDiffuse, Emission | — | local 1 | BEVEL, WEIGHTED_NORMAL | 0 | kit/build_workshop_set.py, kit/check_set.py, work/cut13/opening/workshop/decor.py, work/cut13/opening/workshop/setpiece.py |
| I13 | Cherry \| brass inlay | Other | 1 | mesh 1 | 1: AddShader, BsdfDiffuse, Emission | — | local 1 | BEVEL, WEIGHTED_NORMAL | 0 | kit/build_workshop_set.py, kit/check_set.py, work/cut13/opening/workshop/setpiece.py |
| I14 | Fitted planks | Other | 1 | mesh 1 | 1: AddShader, BsdfDiffuse, Emission | — | local 1 | — | 0 | work/cut13/opening/workshop/setpiece.py |
| I15 | Fitted planks.001 | Other | 1 | mesh 1 | 1: AddShader, BsdfDiffuse, Emission | — | local 1 | — | 0 | — |
| I16 | Fitted planks.002 | Other | 1 | mesh 1 | 1: AddShader, BsdfDiffuse, Emission | — | local 1 | — | 0 | — |
| I17 | Fitted planks.003 | Other | 1 | mesh 1 | 1: AddShader, BsdfDiffuse, Emission | — | local 1 | — | 0 | — |
| I18 | Fitted planks.004 | Other | 1 | mesh 1 | 1: AddShader, BsdfDiffuse, Emission | — | local 1 | — | 0 | — |
| I19 | Ink dish | Other | 1 | mesh 1 | 1: AddShader, BsdfDiffuse, Emission | — | local 1 | BEVEL, WEIGHTED_NORMAL | 0 | work/cut13/opening/workshop/setpiece.py |
| I20 | Ink dish \| inside | Other | 1 | mesh 1 | 1: AddShader, BsdfDiffuse, Emission | — | local 1 | — | 0 | kit/arrows.py, kit/audio.py, kit/grid_asset.py, kit/light_to_cycles.py |
| I21 | Mortise \| endcap | Other | 1 | mesh 1 | 1: AddShader, BsdfDiffuse, Emission | — | local 1 | — | 0 | work/cut13/opening/workshop/decor.py, work/cut13/opening/workshop/setpiece.py |
| I22 | Mortise \| endcap.001 | Other | 1 | mesh 1 | 1: AddShader, BsdfDiffuse, Emission | — | local 1 | — | 0 | work/cut13/opening/workshop/decor.py, work/cut13/opening/workshop/setpiece.py |
| I23 | Mortise \| endcap.002 | Other | 1 | mesh 1 | 1: AddShader, BsdfDiffuse, Emission | — | local 1 | — | 0 | work/cut13/opening/workshop/decor.py, work/cut13/opening/workshop/setpiece.py |
| I24 | Mortise \| endcap.003 | Other | 1 | mesh 1 | 1: AddShader, BsdfDiffuse, Emission | — | local 1 | — | 0 | work/cut13/opening/workshop/decor.py, work/cut13/opening/workshop/setpiece.py |
| I25 | Mortise \| plug | Other | 1 | mesh 1 | 1: AddShader, BsdfDiffuse, Emission, TexCoord, TexNoise, ValToRGB, VectorMath | — | local 1 | — | 0 | work/cut13/opening/workshop/decor.py, work/cut13/opening/workshop/setpiece.py |
| I26 | Mortise \| plug.001 | Other | 1 | mesh 1 | 1: AddShader, BsdfDiffuse, Emission, TexCoord, TexNoise, ValToRGB, VectorMath | — | local 1 | — | 0 | work/cut13/opening/workshop/decor.py, work/cut13/opening/workshop/setpiece.py |
| I27 | Mortise \| plug.002 | Other | 1 | mesh 1 | 1: AddShader, BsdfDiffuse, Emission, TexCoord, TexNoise, ValToRGB, VectorMath | — | local 1 | — | 0 | work/cut13/opening/workshop/decor.py, work/cut13/opening/workshop/setpiece.py |
| I28 | Mortise \| plug.003 | Other | 1 | mesh 1 | 1: AddShader, BsdfDiffuse, Emission, TexCoord, TexNoise, ValToRGB, VectorMath | — | local 1 | — | 0 | work/cut13/opening/workshop/decor.py, work/cut13/opening/workshop/setpiece.py |
| I29 | Atelier • room | Workshop set | 390 | empty 1, mesh 386, curve (bevel) 3 | 24: AddShader, BsdfDiffuse, Emission, SeparateXYZ, TexCoord, ValToRGB | — | local 390 | BEVEL, WEIGHTED_NORMAL | 89 | work/cut13/opening/workshop/decor.py |
| I30 | B007 \| On the back bench | Workshop set | 10 | text 1, empty 2, mesh 7 | 4: AddShader, BsdfDiffuse, Emission | Oswald Bold | local 10 | BEVEL, WEIGHTED_NORMAL | 1 | kit/build_workshop_set.py, kit/check_set.py, unit1-ravi-v5/scripts/diagnose_paths.py, unit1-ravi-v5/scripts/qa_scene.py |
| I31 | Cherry \| hardwood bench surface | Workshop set | 1 | mesh 1 | 1: AddShader, BsdfDiffuse, Emission, TexCoord, TexNoise, ValToRGB, VectorMath | — | local 1 | BEVEL, WEIGHTED_NORMAL | 0 | kit/build_workshop_set.py, kit/check_set.py, work/cut13/opening/workshop/setpiece.py |
| I32 | Window wash | Workshop set | 1 | light 1 | 0:  | — | local 1 | — | 0 | kit/build_workshop_set.py, kit/check_set.py, kit/selftest_labels.py, work/cut13/opening/workshop/studio.py |

## 4. Animations

One row per animated datablock and property. Frames are the frames where the value actually changes. "Per-frame baked keys" = 8 or more keys on consecutive frames; "sparse keys" = fewer keys with interpolation.

| ID | Item | Owner | Property | Frames | Time | Words spoken | Keys (channels) | Method | Interp. | Parent / constraints |
|---|---|---|---|---|---|---|---|---|---|---|
| A001 | I10 Workshop \| CRT terminal and keyboard | shader nodes CRT \| Bezel chamfer | Map Range input 3 | 57–439 (2 bursts) | 0:01.87–0:14.60 | a language model | 7 (1) | sparse keys; shared by 2 objects | BEZIER | — |
| A002 | I10 Workshop \| CRT terminal and keyboard | shader nodes CRT \| Case seams | Map Range input 3 | 57–439 (2 bursts) | 0:01.87–0:14.60 | a language model | 7 (1) | sparse keys; shared by 14 objects | BEZIER | — |
| A003 | I10 Workshop \| CRT terminal and keyboard | shader nodes CRT \| Deep teal | Map Range input 3 | 57–439 (2 bursts) | 0:01.87–0:14.60 | a language model | 7 (1) | sparse keys | BEZIER | — |
| A004 | I10 Workshop \| CRT terminal and keyboard | shader nodes CRT \| Ivory ABS | Map Range input 3 | 57–439 (2 bursts) | 0:01.87–0:14.60 | a language model | 7 (1) | sparse keys; shared by 4 objects | BEZIER | — |
| A005 | I10 Workshop \| CRT terminal and keyboard | shader nodes CRT \| Phosphor | Glow input 1 | 57–1136 (3 bursts) | 0:01.87–0:37.83 | a language model | 9 (1) | sparse keys | BEZIER | — |
| A006 | I10 Workshop \| CRT terminal and keyboard | shader nodes CRT \| Putty | Map Range input 3 | 57–439 (2 bursts) | 0:01.87–0:14.60 | a language model | 7 (1) | sparse keys; shared by 20 objects | BEZIER | — |
| A007 | I10 Workshop \| CRT terminal and keyboard | shader nodes B001 \| LLM \| phosphor | Math input 1 | 61–76 | 0:02.00–0:02.50 | a language model | 2 (1) | sparse keys | BEZIER | — |
| A008 | I07 B001 \| Words | object B001 \| Words | scale | 78–1125 (3 bursts) | 0:02.57–0:37.47 | turns | 48 (3) | per-frame baked keys (10 consecutive) | BEZIER,LINEAR | — |
| A009 | I07 B001 \| Words | object B001 \| Words | location | 79–114 | 0:02.60–0:03.77 | turns words into numbers | 108 (3) | per-frame baked keys (36 consecutive) | LINEAR | — |
| A010 | I06 B001 \| Numbers | object B001 \| Numbers | scale | 97–210 (2 bursts) | 0:03.20–0:06.97 | words into | 36 (3) | per-frame baked keys (9 consecutive) | BEZIER,LINEAR | — |
| A011 | I06 B001 \| Numbers | object B001 \| Numbers | location | 98–133 | 0:03.23–0:04.40 | words into numbers without | 108 (3) | per-frame baked keys (36 consecutive) | LINEAR | — |
| A012 | I01 Dictionary \| lift or move this root | object B002 \| turning leaf 1 | scale | 211–232 (2 bursts) | 0:07.00–0:07.70 | (between words) | 12 (3) | sparse keys | BEZIER | Dictionary \| lift or move this root |
| A013 | I01 Dictionary \| lift or move this root | shape keys B002 \| turning leaf 1 | shape key value | 212–231 | 0:07.03–0:07.67 | Suppose I | 26 (9) | sparse keys | LINEAR | Dictionary \| lift or move this root |
| A014 | I01 Dictionary \| lift or move this root | object B002 \| turning leaf 2 | scale | 219–241 (2 bursts) | 0:07.27–0:08.00 | Suppose | 12 (3) | sparse keys | BEZIER | Dictionary \| lift or move this root |
| A015 | I01 Dictionary \| lift or move this root | shape keys B002 \| turning leaf 2 | shape key value | 221–239 | 0:07.33–0:07.93 | I gave you | 26 (9) | sparse keys | LINEAR | Dictionary \| lift or move this root |
| A016 | I01 Dictionary \| lift or move this root | object B002 \| turning leaf 3 | scale | 228–249 (2 bursts) | 0:07.57–0:08.27 | I | 12 (3) | sparse keys | BEZIER | Dictionary \| lift or move this root |
| A017 | I01 Dictionary \| lift or move this root | shape keys B002 \| turning leaf 3 | shape key value | 229–248 | 0:07.60–0:08.23 | I gave you every | 26 (9) | sparse keys | LINEAR | Dictionary \| lift or move this root |
| A018 | I08 B002 \| English | object B002 \| English | scale | 247–358 (2 bursts) | 0:08.20–0:11.90 | word | 39 (3) | per-frame baked keys (10 consecutive) | BEZIER,LINEAR | — |
| A019 | I08 B002 \| English | object B002 \| English | location | 248–283 | 0:08.23–0:09.40 | word in English, and | 108 (3) | per-frame baked keys (36 consecutive) | LINEAR | — |
| A020 | I03 B003 \| Curl | curve data From words to numbers | bevel_factor_end | 355–375 | 0:11.80–0:12.47 | each word into numbers | 2 (1) | sparse keys | BEZIER | B003 \| Curl |
| A021 | I09 B003 \| First numbers | object B003 \| First numbers | scale | 358–1125 (2 bursts) | 0:11.90–0:37.47 | word | 36 (3) | per-frame baked keys (9 consecutive) | BEZIER,LINEAR | — |
| A022 | I09 B003 \| First numbers | object B003 \| First numbers | location | 359–394 | 0:11.93–0:13.10 | word into numbers in | 108 (3) | per-frame baked keys (36 consecutive) | LINEAR | — |
| A023 | I03 B003 \| Curl | object Direction \| head | scale | 371–451 (2 bursts) | 0:12.33–0:15.00 | into numbers | 12 (3) | sparse keys | BEZIER | B003 \| Curl |
| A024 | I03 B003 \| Curl | curve data From words to numbers | bevel_factor_start | 440–449 | 0:14.63–0:14.93 | could understand | 2 (1) | sparse keys | BEZIER | B003 \| Curl |
| A025 | I04 B004 \| Prompt card | object B004 \| Prompt card | location | 510–524 | 0:16.97–0:17.43 | Where would | 12 (3) | sparse keys | BEZIER | — |
| A026 | I04 B004 \| Prompt card | object B004 \| Prompt card | rotation_euler | 510–524 | 0:16.97–0:17.43 | Where would | 12 (3) | sparse keys | BEZIER | — |
| A027 | I04 B004 \| Prompt card | object B004 \| Prompt card | scale | 510–1113 (2 bursts) | 0:16.97–0:37.07 | Where | 12 (3) | sparse keys | BEZIER | — |
| A028 | I04 B004 \| Prompt card | object B004 \| Pencil • tip drives the stroke | scale | 521–526 | 0:17.33–0:17.50 | would | 6 (3) | sparse keys | BEZIER | B004 \| Prompt card |
| A029 | I04 B004 \| Prompt card | object B004 \| Pencil • tip drives the stroke | location | 523–646 | 0:17.40–0:21.50 | would you begin? At a few points, we will stop just where that | 255 (3) | sparse keys | BEZIER | B004 \| Prompt card |
| A030 | I04 B004 \| Prompt card | object B004 \| Pencil • tip drives the stroke | rotation_euler | 523–646 | 0:17.40–0:21.50 | would you begin? At a few points, we will stop just where that | 255 (3) | sparse keys | BEZIER | B004 \| Prompt card |
| A031 | I04 B004 \| Prompt card | curve data B004 \| A single idea | bevel_factor_end | 531–623 | 0:17.67–0:20.73 | you begin? At a few points, we will stop | 2 (1) | sparse keys | LINEAR | B004 \| Prompt card |
| A032 | I04 B004 \| Prompt card | object B005 \| Junction | scale | 637–682 (2 bursts) | 0:21.20–0:22.70 | where that | 15 (3) | sparse keys | BEZIER | B004 \| Prompt card |
| A033 | I04 B004 \| Prompt card | curve data B005 \| Alternative 1.1 | bevel_factor_end | 663–665 | 0:22.07–0:22.13 | (between words) | 2 (1) | sparse keys | BEZIER | B004 \| Prompt card |
| A034 | I04 B004 \| Prompt card | curve data B005 \| Alternative 1.2 | bevel_factor_end | 665–667 | 0:22.13–0:22.20 | into | 2 (1) | sparse keys | BEZIER | B004 \| Prompt card |
| A035 | I04 B004 \| Prompt card | curve data B005 \| Alternative 1.3 | bevel_factor_end | 667–669 | 0:22.20–0:22.27 | into | 2 (1) | sparse keys | BEZIER | B004 \| Prompt card |
| A036 | I04 B004 \| Prompt card | curve data B005 \| Alternative 2.1 | bevel_factor_end | 667–669 | 0:22.20–0:22.27 | into | 2 (1) | sparse keys | BEZIER | B004 \| Prompt card |
| A037 | I04 B004 \| Prompt card | curve data B005 \| Alternative 1.4 | bevel_factor_end | 669–671 | 0:22.27–0:22.33 | into | 2 (1) | sparse keys | BEZIER | B004 \| Prompt card |
| A038 | I04 B004 \| Prompt card | curve data B005 \| Alternative 2.2 | bevel_factor_end | 669–671 | 0:22.27–0:22.33 | into | 2 (1) | sparse keys | BEZIER | B004 \| Prompt card |
| A039 | I04 B004 \| Prompt card | curve data B005 \| Alternative 1.5 | bevel_factor_end | 671–673 | 0:22.33–0:22.40 | trouble. | 2 (1) | sparse keys | BEZIER | B004 \| Prompt card |
| A040 | I04 B004 \| Prompt card | curve data B005 \| Alternative 2.3 | bevel_factor_end | 671–673 | 0:22.33–0:22.40 | trouble. | 2 (1) | sparse keys | BEZIER | B004 \| Prompt card |
| A041 | I04 B004 \| Prompt card | curve data B005 \| Alternative 1.6 | bevel_factor_end | 673–674 | 0:22.40–0:22.43 | trouble. | 2 (1) | sparse keys | BEZIER | B004 \| Prompt card |
| A042 | I04 B004 \| Prompt card | curve data B005 \| Alternative 2.4 | bevel_factor_end | 673–674 | 0:22.40–0:22.43 | trouble. | 2 (1) | sparse keys | BEZIER | B004 \| Prompt card |
| A043 | I04 B004 \| Prompt card | curve data B005 \| Alternative 2.5 | bevel_factor_end | 674–676 | 0:22.43–0:22.50 | trouble. | 2 (1) | sparse keys | BEZIER | B004 \| Prompt card |
| A044 | I04 B004 \| Prompt card | curve data B005 \| Alternative 2.6 | bevel_factor_end | 676–678 | 0:22.50–0:22.57 | trouble. | 2 (1) | sparse keys | BEZIER | B004 \| Prompt card |
| A045 | I10 Workshop \| CRT terminal and keyboard | shader nodes B001 \| LLM \| phosphor | Math.001 input 1 | 736–745 | 0:24.50–0:24.80 | (between words) | 2 (1) | sparse keys | BEZIER | — |
| A046 | I10 Workshop \| CRT terminal and keyboard | object B006 \| Two possibilities | scale | 743–1051 (2 bursts) | 0:24.73–0:35.00 | (between words) | 12 (3) | sparse keys | BEZIER | CRT \| glass |
| A047 | I10 Workshop \| CRT terminal and keyboard | curve data Echo \| opening | bevel_factor_end | 744–756 | 0:24.77–0:25.17 | (between words) | 2 (1) | sparse keys | BEZIER | B006 \| Two possibilities |
| A048 | I10 Workshop \| CRT terminal and keyboard | object Echo \| junction | scale | 754–759 | 0:25.10–0:25.27 | (between words) | 6 (3) | sparse keys | BEZIER | B006 \| Two possibilities |
| A049 | I10 Workshop \| CRT terminal and keyboard | curve data Echo \| fork | bevel_factor_end | 756–768 | 0:25.17–0:25.57 | try to | 2 (1) | sparse keys | BEZIER | B006 \| Two possibilities |
| A050 | I10 Workshop \| CRT terminal and keyboard | curve data Echo \| fork.001 | bevel_factor_end | 756–768 | 0:25.17–0:25.57 | try to | 2 (1) | sparse keys | BEZIER | B006 \| Two possibilities |
| A051 | I10 Workshop \| CRT terminal and keyboard | object B006 \| next step | scale | 783–790 | 0:26.07–0:26.30 | next move. | 6 (3) | sparse keys | BEZIER | B006 \| Two possibilities |
| A052 | I09 B003 \| First numbers | shader nodes B007 \| Numeral glint | Math input 1 | 919–939 | 0:30.60–0:31.27 | and numbers, | 2 (1) | sparse keys | BEZIER | — |
| A053 | I10 Workshop \| CRT terminal and keyboard | object B007 \| Lamp | scale | 945–1104 (2 bursts) | 0:31.47–0:36.77 | you can discover | 12 (3) | sparse keys | BEZIER | Workshop \| CRT terminal and keyboard |
| A054 | I10 Workshop \| CRT terminal and keyboard | shader nodes Bulb \| opaline amber | Glow input 1 | 946–1052 (2 bursts) | 0:31.50–0:35.03 | can discover | 4 (1) | sparse keys; shared by 8 objects | BEZIER | — |
| A055 | I10 Workshop \| CRT terminal and keyboard | shader nodes CRT \| Bezel chamfer | Map Range.001 input 3 | 948–1051 (2 bursts) | 0:31.57–0:35.00 | can discover some | 4 (1) | sparse keys; shared by 2 objects | BEZIER | — |
| A056 | I10 Workshop \| CRT terminal and keyboard | shader nodes CRT \| Case seams | Map Range.001 input 3 | 948–1051 (2 bursts) | 0:31.57–0:35.00 | can discover some | 4 (1) | sparse keys; shared by 14 objects | BEZIER | — |
| A057 | I10 Workshop \| CRT terminal and keyboard | shader nodes CRT \| Deep teal | Map Range.001 input 3 | 948–1051 (2 bursts) | 0:31.57–0:35.00 | can discover some | 4 (1) | sparse keys | BEZIER | — |
| A058 | I10 Workshop \| CRT terminal and keyboard | shader nodes CRT \| Ivory ABS | Map Range.001 input 3 | 948–1051 (2 bursts) | 0:31.57–0:35.00 | can discover some | 4 (1) | sparse keys; shared by 4 objects | BEZIER | — |
| A059 | I10 Workshop \| CRT terminal and keyboard | shader nodes CRT \| Putty | Map Range.001 input 3 | 948–1051 (2 bursts) | 0:31.57–0:35.00 | can discover some | 4 (1) | sparse keys; shared by 20 objects | BEZIER | — |
| A060 | I30 B007 \| On the back bench | object B007 \| On the back bench | location | 985–1016 | 0:32.80–0:33.83 | behind the language | 96 (3) | per-frame baked keys (32 consecutive) | LINEAR | — |
| A061 | I30 B007 \| On the back bench | object B007 \| On the back bench | scale | 985–1136 (2 bursts) | 0:32.80–0:37.83 | behind | 15 (3) | sparse keys | BEZIER | — |
| A062 | I10 Workshop \| CRT terminal and keyboard | shader nodes Ember | Glow input 1 | 1038–1052 | 0:34.57–0:35.03 | researchers | 2 (1) | sparse keys | BEZIER | — |
| A063 | I10 Workshop \| CRT terminal and keyboard | curve data Ray | bevel_factor_start | 1039–1051 | 0:34.60–0:35.00 | researchers | 2 (1) | sparse keys | BEZIER | B007 \| Lamp |
| A064 | I10 Workshop \| CRT terminal and keyboard | curve data Ray.001 | bevel_factor_start | 1039–1051 | 0:34.60–0:35.00 | researchers | 2 (1) | sparse keys | BEZIER | B007 \| Lamp |
| A065 | I10 Workshop \| CRT terminal and keyboard | curve data Ray.002 | bevel_factor_start | 1039–1051 | 0:34.60–0:35.00 | researchers | 2 (1) | sparse keys | BEZIER | B007 \| Lamp |
| A066 | I10 Workshop \| CRT terminal and keyboard | curve data Ray.003 | bevel_factor_start | 1039–1051 | 0:34.60–0:35.00 | researchers | 2 (1) | sparse keys | BEZIER | B007 \| Lamp |
| A067 | I10 Workshop \| CRT terminal and keyboard | curve data Ray.004 | bevel_factor_start | 1039–1051 | 0:34.60–0:35.00 | researchers | 2 (1) | sparse keys | BEZIER | B007 \| Lamp |
| A068 | I10 Workshop \| CRT terminal and keyboard | curve data Ray.005 | bevel_factor_start | 1039–1051 | 0:34.60–0:35.00 | researchers | 2 (1) | sparse keys | BEZIER | B007 \| Lamp |
| A069 | I10 Workshop \| CRT terminal and keyboard | shader nodes B007 \| Google \| phosphor | Math input 1 | 1052–1065 | 0:35.03–0:35.47 | at Google | 2 (1) | sparse keys | BEZIER | — |
| A070 | I10 Workshop \| CRT terminal and keyboard | shader nodes B007 \| Google \| phosphor | Math.001 input 1 | 1123–1134 | 0:37.40–0:37.77 | And | 2 (1) | sparse keys | BEZIER | — |
| A071 | I01 Dictionary \| lift or move this root | object Binding \| spine | scale | 1136–1168 | 0:37.83–0:38.90 | the picture you develop here | 12 (3) | sparse keys | BEZIER | Dictionary \| lift or move this root |
| A072 | I01 Dictionary \| lift or move this root | object B008 \| closing hinge | rotation_euler | 1137–1168 | 0:37.87–0:38.90 | the picture you develop here | 15 (3) | sparse keys | BEZIER | Dictionary \| lift or move this root |
| A073 | I01 Dictionary \| lift or move this root | shape keys Dictionary \| Left signatures | shape key value | 1150–1168 | 0:38.30–0:38.90 | you develop here | 2 (1) | sparse keys | BEZIER | Dictionary \| lift or move this root |
| A074 | I01 Dictionary \| lift or move this root | shape keys Dictionary \| Left typeset leaf | shape key value | 1150–1168 | 0:38.30–0:38.90 | you develop here | 2 (1) | sparse keys | BEZIER | Dictionary \| lift or move this root |
| A075 | I01 Dictionary \| lift or move this root | shape keys Dictionary \| Right signatures | shape key value | 1150–1168 | 0:38.30–0:38.90 | you develop here | 2 (1) | sparse keys | BEZIER | Dictionary \| recto |
| A076 | I01 Dictionary \| lift or move this root | shape keys Dictionary \| Right typeset leaf | shape key value | 1150–1168 | 0:38.30–0:38.90 | you develop here | 2 (1) | sparse keys | BEZIER | Dictionary \| recto |
| A077 | I05 B008 \| Tray • drop | object B008 \| Tray • drop | location | 1186–1244 | 0:39.50–0:41.43 | be one of our tools throughout the rest of the series. | 177 (3) | per-frame baked keys (59 consecutive) | BEZIER | — |
| A078 | I05 B008 \| Tray • drop | object B008 \| Tray • drop | rotation_euler | 1186–1244 | 0:39.50–0:41.43 | be one of our tools throughout the rest of the series. | 177 (3) | per-frame baked keys (59 consecutive) | BEZIER | — |
| A079 | I02 Camera \| Wide → Tray | object Camera \| Wide → Tray | location | 1300–1356 | 0:43.30–0:45.17 | try the simplest thing. | 174 (3) | per-frame baked keys (58 consecutive) | LINEAR | — |
| A080 | I02 Camera \| Wide → Tray | object Camera \| Wide → Tray | rotation_euler | 1300–1356 | 0:43.30–0:45.17 | try the simplest thing. | 174 (3) | per-frame baked keys (58 consecutive) | LINEAR | — |

## 5. Name-only cross-check (weak; the real cross-check is section 11)

- 8 of 73 old rows name a datablock that appears in this inventory.
- 48 old rows name a datablock not found here (renamed or removed since Cut 13): U1-04 WORDS grows and flies in from the dictionary; U1-05 WORDS bounce 1 (biggest); U1-06 NUMBERS grows and flies in from the screen; U1-07 WORDS bounce 2; U1-08 WORDS bounce 3 (smallest), lands; U1-09 NUMBERS bounce 1; U1-10 NUMBERS bounce 2; U1-11 NUMBERS bounce 3, lands; U1-14 NUMBERS shrinks away; U1-16 ENGLISH grows and flies off the dictionary; U1-17 ENGLISH bounce 1; U1-18 ENGLISH bounce 2; U1-19 ENGLISH bounce 3, lands; U1-20 ENGLISH shrinks away; U1-22 "1, 2, 3…" grows and flies in from the screen; U1-24 "1, 2, 3…" bounce 1; U1-25 "1, 2, 3…" bounce 2; U1-26 "1, 2, 3…" bounce 3, lands; U1-29 Screen glow pulses brighter, then settles; U1-31 Paper card grows and drops onto the desk; U1-32 Pencil appears above the card; U1-33 Pencil lowers onto the paper; U1-34 Pencil draws one wavy line; U1-35 Pencil lifts and moves aside; U1-36 Orange ring pops in at the end of the line; U1-37 Top dashed line draws (6 dashes); U1-38 Orange ring pulses (grows 9%, then back); U1-40 Bottom dashed line draws (6 dashes); U1-41 "LLM" fades off the screen; U1-44 Orange ring pops in where the line splits; U1-45 Two branches draw out from the split (up and down); U1-46 Yellow "next step" dot pops in at the end of the top branch; U1-48 WORDS pulses (grows 10%, then back); U1-49 A gold shine sweeps across "1, 2, 3…"; U1-50 Light bulb grows into view above the terminal; U1-54 LANGUAGE MODELS sign grows and drops onto the back bench; U1-60 Fork diagram shrinks away; U1-61 "Google" wipes onto the screen, top to bottom; U1-62 Bulb shrinks away; U1-63 Card (with line and pencil) shrinks away; U1-64 WORDS shrinks away; U1-65 "1, 2, 3…" shrinks away; U1-66 "Google" fades off the screen; U1-67 Screen dims back to standby; U1-68 Sign shrinks away; U1-70 Dictionary cover swings up and closes; U1-71 Pages press flat inside the closing book; U1-72 Empty tray drops in from above and lands (shadow first)
- 17 old rows cite no datablock name (e.g. bounces, camera) and were not matched automatically.

## 6. FIX1 vs locked FINAL

| Where | Difference |
|---|---|
| B001 \| Numbers \| brass lip | offset: 0.024000048637390137 → 0.0 |
| B001 \| Numbers \| brass lip | bevel_depth: 0.0020000000949949026 → 0.026000000536441803 |
| B001 \| Numbers \| brass lip | extrude: 0.00800000037997961 → 0.0 |
| B001 \| Numbers \| sides | offset: 0.026000022888183594 → 0.0 |
| B001 \| Numbers \| sides | bevel_depth: 0.004999999888241291 → 0.03099999949336052 |
| B001 \| Numbers \| sides | extrude: 0.06499999761581421 → 0.039000000804662704 |
| B001 \| Words \| enamel | font: 'Fraunces Bold' → 'Fraunces Bold.001' |
| B001 \| Words \| sides | font: 'Fraunces Bold' → 'Fraunces Bold.001' |
| B002 \| English \| brass lip | offset: 0.018000006675720215 → 0.0 |
| B002 \| English \| brass lip | bevel_depth: 0.0020000000949949026 → 0.019999999552965164 |
| B002 \| English \| brass lip | extrude: 0.00800000037997961 → 0.0 |
| B002 \| English \| sides | offset: 0.019500017166137695 → 0.0 |
| B002 \| English \| sides | bevel_depth: 0.004999999888241291 → 0.02449999935925007 |
| B002 \| English \| sides | extrude: 0.06499999761581421 → 0.045499999076128006 |
| B003 \| First numbers \| enamel | font: 'Fraunces Bold' → 'Fraunces Bold.001' |
| B003 \| First numbers \| sides | font: 'Fraunces Bold' → 'Fraunces Bold.001' |
| scene | fonts list changed |
| scene | scene settings differ: custom_props |

## 7. Orphan data

0 actions with no users.

## 8. Sub-items inside the large groups

Items I10 (CRT terminal group, 200 objects) and I29 (room, 390 objects) hold many separate on-screen things. Each direct child is listed here with its whole subtree.

| Group | Sub-item | Objects | Data | Animated objects (own keys) |
|---|---|---|---|---|
| I10 | B007 \| Amber spill | 1 | empty 1 | 0 |
| I10 | B007 \| Lamp | 18 | empty 1, mesh 11, curve 6 | 1 |
| I10 | CRT \| glass | 9 | mesh 2, font 2, empty 1, curve 4 | 3 |
| I10 | CRT \| non-slip foot | 1 | mesh 1 | 0 |
| I10 | CRT \| non-slip foot.001 | 1 | mesh 1 | 0 |
| I10 | CRT \| non-slip foot.002 | 1 | mesh 1 | 0 |
| I10 | CRT \| non-slip foot.003 | 1 | mesh 1 | 0 |
| I10 | CRT \| pitched enclosure | 39 | empty 1, mesh 38 | 0 |
| I10 | CRT \| plinth | 1 | mesh 1 | 0 |
| I10 | CRT \| plinth trim | 1 | mesh 1 | 0 |
| I10 | CRT \| swivel mount | 1 | mesh 1 | 0 |
| I10 | CRT \| turntable | 1 | mesh 1 | 0 |
| I10 | Keyboard \| assembly | 122 | empty 1, mesh 85, font 36 | 0 |
| I10 | Keyboard \| cord | 1 | curve 1 | 0 |
| I10 | Language \| glow on bezel | 1 | empty 1 | 0 |
| I29 | Back bench \| edge | 1 | mesh 1 | 0 |
| I29 | Back bench \| maple | 1 | mesh 1 | 0 |
| I29 | Back bench \| shadow | 1 | mesh 1 | 0 |
| I29 | Bench drawer | 1 | mesh 1 | 0 |
| I29 | Bench drawer.001 | 1 | mesh 1 | 0 |
| I29 | Bench drawer.002 | 1 | mesh 1 | 0 |
| I29 | Bench leg | 1 | mesh 1 | 0 |
| I29 | Bench leg.001 | 1 | mesh 1 | 0 |
| I29 | Bench leg.002 | 1 | mesh 1 | 0 |
| I29 | Bench leg.003 | 1 | mesh 1 | 0 |
| I29 | Bench stretcher | 1 | mesh 1 | 0 |
| I29 | Bookcase nosing | 1 | mesh 1 | 0 |
| I29 | Bookcase nosing.001 | 1 | mesh 1 | 0 |
| I29 | Bookcase nosing.002 | 1 | mesh 1 | 0 |
| I29 | Bookcase side | 1 | mesh 1 | 0 |
| I29 | Bookcase side.001 | 1 | mesh 1 | 0 |
| I29 | Bookcase side.002 | 1 | mesh 1 | 0 |
| I29 | Brush • bristles | 1 | mesh 1 | 0 |
| I29 | Brush • bristles.001 | 1 | mesh 1 | 0 |
| I29 | Brush • bristles.002 | 1 | mesh 1 | 0 |
| I29 | Brush • bristles.003 | 1 | mesh 1 | 0 |
| I29 | Brush • bristles.004 | 1 | mesh 1 | 0 |
| I29 | Brush • bristles.005 | 1 | mesh 1 | 0 |
| I29 | Brush • bristles.006 | 1 | mesh 1 | 0 |
| I29 | Brush • bristles.007 | 1 | mesh 1 | 0 |
| I29 | Brush • bristles.008 | 1 | mesh 1 | 0 |
| I29 | Brush • ferrule | 1 | mesh 1 | 0 |
| I29 | Brush • ferrule.001 | 1 | mesh 1 | 0 |
| I29 | Brush • ferrule.002 | 1 | mesh 1 | 0 |
| I29 | Brush • ferrule.003 | 1 | mesh 1 | 0 |
| I29 | Brush • ferrule.004 | 1 | mesh 1 | 0 |
| I29 | Brush • ferrule.005 | 1 | mesh 1 | 0 |
| I29 | Brush • ferrule.006 | 1 | mesh 1 | 0 |
| I29 | Brush • ferrule.007 | 1 | mesh 1 | 0 |
| I29 | Brush • ferrule.008 | 1 | mesh 1 | 0 |
| I29 | Brush • handle | 1 | mesh 1 | 0 |
| I29 | Brush • handle.001 | 1 | mesh 1 | 0 |
| I29 | Brush • handle.002 | 1 | mesh 1 | 0 |
| I29 | Brush • handle.003 | 1 | mesh 1 | 0 |
| I29 | Brush • handle.004 | 1 | mesh 1 | 0 |
| I29 | Brush • handle.005 | 1 | mesh 1 | 0 |
| I29 | Brush • handle.006 | 1 | mesh 1 | 0 |
| I29 | Brush • handle.007 | 1 | mesh 1 | 0 |
| I29 | Brush • handle.008 | 1 | mesh 1 | 0 |
| I29 | Cupboard interior | 1 | mesh 1 | 0 |
| I29 | Drawer face | 1 | mesh 1 | 0 |
| I29 | Drawer face.001 | 1 | mesh 1 | 0 |
| I29 | Drawer face.002 | 1 | mesh 1 | 0 |
| I29 | Drawer knob | 1 | mesh 1 | 0 |
| I29 | Drawer knob.001 | 1 | mesh 1 | 0 |
| I29 | Drawer knob.002 | 1 | mesh 1 | 0 |
| I29 | Drawer knob.003 | 1 | mesh 1 | 0 |
| I29 | Drawer knob.004 | 1 | mesh 1 | 0 |
| I29 | Drawer knob.005 | 1 | mesh 1 | 0 |
| I29 | Drawer knob.006 | 1 | mesh 1 | 0 |
| I29 | Drawer knob.007 | 1 | mesh 1 | 0 |
| I29 | Drawer knob.008 | 1 | mesh 1 | 0 |
| I29 | Drawer knob.009 | 1 | mesh 1 | 0 |
| I29 | Drawer knob.010 | 1 | mesh 1 | 0 |
| I29 | Drawer knob.011 | 1 | mesh 1 | 0 |
| I29 | Drawer knob.012 | 1 | mesh 1 | 0 |
| I29 | Drawer knob.013 | 1 | mesh 1 | 0 |
| I29 | Drawer knob.014 | 1 | mesh 1 | 0 |
| I29 | Field guide | 1 | mesh 1 | 0 |
| I29 | Field guide.001 | 1 | mesh 1 | 0 |
| I29 | Field guide.002 | 1 | mesh 1 | 0 |
| I29 | Field guide.003 | 1 | mesh 1 | 0 |
| I29 | Field guide.004 | 1 | mesh 1 | 0 |
| I29 | Foot ring | 1 | mesh 1 | 0 |
| I29 | Foot ring.001 | 1 | mesh 1 | 0 |
| I29 | Foot ring.002 | 1 | mesh 1 | 0 |
| I29 | Garden light | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.001 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.002 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.003 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.004 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.005 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.006 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.007 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.008 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.009 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.010 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.011 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.012 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.013 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.014 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.015 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.016 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.017 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.018 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.019 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.020 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.021 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.022 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.023 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.024 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.025 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.026 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.027 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.028 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.029 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.030 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.031 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.032 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.033 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.034 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.035 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.036 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.037 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.038 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.039 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.040 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.041 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.042 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.043 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.044 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.045 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.046 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.047 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.048 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.049 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.050 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.051 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.052 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.053 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.054 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.055 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.056 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.057 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.058 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.059 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.060 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.061 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.062 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.063 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.064 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.065 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.066 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.067 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.068 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.069 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.070 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.071 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.072 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.073 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.074 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.075 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.076 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.077 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.078 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.079 | 1 | mesh 1 | 0 |
| I29 | Garden · sunlit canopy.080 | 1 | mesh 1 | 0 |
| I29 | Glazed lip | 1 | mesh 1 | 0 |
| I29 | Glazed lip.001 | 1 | mesh 1 | 0 |
| I29 | Glazed lip.002 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.001 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.002 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.003 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.004 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.005 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.006 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.007 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.008 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.009 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.010 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.011 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.012 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.013 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.014 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.015 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.016 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.017 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.018 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.019 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.020 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.021 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.022 | 1 | mesh 1 | 0 |
| I29 | Hanging ivy.023 | 1 | mesh 1 | 0 |
| I29 | Ivy runners | 1 | curve 1 | 0 |
| I29 | Ivy runners.001 | 1 | curve 1 | 0 |
| I29 | Ivy runners.002 | 1 | curve 1 | 0 |
| I29 | Leaf | 1 | mesh 1 | 0 |
| I29 | Leaf.001 | 1 | mesh 1 | 0 |
| I29 | Leaf.002 | 1 | mesh 1 | 0 |
| I29 | Leaf.003 | 1 | mesh 1 | 0 |
| I29 | Leaf.004 | 1 | mesh 1 | 0 |
| I29 | Leaf.005 | 1 | mesh 1 | 0 |
| I29 | Leaf.006 | 1 | mesh 1 | 0 |
| I29 | Leaf.007 | 1 | mesh 1 | 0 |
| I29 | Leaf.008 | 1 | mesh 1 | 0 |
| I29 | Leaf.009 | 1 | mesh 1 | 0 |
| I29 | Leaf.010 | 1 | mesh 1 | 0 |
| I29 | Leaf.011 | 1 | mesh 1 | 0 |
| I29 | Leaf.012 | 1 | mesh 1 | 0 |
| I29 | Leaf.013 | 1 | mesh 1 | 0 |
| I29 | Leaf.014 | 1 | mesh 1 | 0 |
| I29 | Leaf.015 | 1 | mesh 1 | 0 |
| I29 | Leaf.016 | 1 | mesh 1 | 0 |
| I29 | Leaf.017 | 1 | mesh 1 | 0 |
| I29 | Leaf.018 | 1 | mesh 1 | 0 |
| I29 | Leaf.019 | 1 | mesh 1 | 0 |
| I29 | Leaf.020 | 1 | mesh 1 | 0 |
| I29 | Leaf.021 | 1 | mesh 1 | 0 |
| I29 | Leaf.022 | 1 | mesh 1 | 0 |
| I29 | Leaf.023 | 1 | mesh 1 | 0 |
| I29 | Leaf.024 | 1 | mesh 1 | 0 |
| I29 | Leaf.025 | 1 | mesh 1 | 0 |
| I29 | Leaf.026 | 1 | mesh 1 | 0 |
| I29 | Leaf.027 | 1 | mesh 1 | 0 |
| I29 | Leaf.028 | 1 | mesh 1 | 0 |
| I29 | Leaf.029 | 1 | mesh 1 | 0 |
| I29 | Leaf.030 | 1 | mesh 1 | 0 |
| I29 | Leaf.031 | 1 | mesh 1 | 0 |
| I29 | Leaf.032 | 1 | mesh 1 | 0 |
| I29 | Leaf.033 | 1 | mesh 1 | 0 |
| I29 | Leaf.034 | 1 | mesh 1 | 0 |
| I29 | Leaf.035 | 1 | mesh 1 | 0 |
| I29 | Leaf.036 | 1 | mesh 1 | 0 |
| I29 | Leaf.037 | 1 | mesh 1 | 0 |
| I29 | Materials cabinet | 1 | mesh 1 | 0 |
| I29 | Oiled floorboard | 1 | mesh 1 | 0 |
| I29 | Oiled floorboard.001 | 1 | mesh 1 | 0 |
| I29 | Oiled floorboard.002 | 1 | mesh 1 | 0 |
| I29 | Oiled floorboard.003 | 1 | mesh 1 | 0 |
| I29 | Oiled floorboard.004 | 1 | mesh 1 | 0 |
| I29 | Oiled floorboard.005 | 1 | mesh 1 | 0 |
| I29 | Oiled floorboard.006 | 1 | mesh 1 | 0 |
| I29 | Oiled floorboard.007 | 1 | mesh 1 | 0 |
| I29 | Oiled floorboard.008 | 1 | mesh 1 | 0 |
| I29 | Oiled floorboard.009 | 1 | mesh 1 | 0 |
| I29 | Oiled floorboard.010 | 1 | mesh 1 | 0 |
| I29 | Oiled floorboard.011 | 1 | mesh 1 | 0 |
| I29 | Oiled floorboard.012 | 1 | mesh 1 | 0 |
| I29 | Oiled floorboard.013 | 1 | mesh 1 | 0 |
| I29 | Oiled floorboard.014 | 1 | mesh 1 | 0 |
| I29 | Oiled floorboard.015 | 1 | mesh 1 | 0 |
| I29 | Oiled floorboard.016 | 1 | mesh 1 | 0 |
| I29 | Oiled floorboard.017 | 1 | mesh 1 | 0 |
| I29 | Oiled floorboard.018 | 1 | mesh 1 | 0 |
| I29 | Oiled floorboard.019 | 1 | mesh 1 | 0 |
| I29 | Painted wall | 1 | mesh 1 | 0 |
| I29 | Panel bead | 1 | mesh 1 | 0 |
| I29 | Panel bead.001 | 1 | mesh 1 | 0 |
| I29 | Panel rail | 1 | mesh 1 | 0 |
| I29 | Panel rail.001 | 1 | mesh 1 | 0 |
| I29 | Porcelain lid | 1 | mesh 1 | 0 |
| I29 | Porcelain lid.001 | 1 | mesh 1 | 0 |
| I29 | Porcelain lid.002 | 1 | mesh 1 | 0 |
| I29 | Porcelain lid.003 | 1 | mesh 1 | 0 |
| I29 | Porcelain lid.004 | 1 | mesh 1 | 0 |
| I29 | Porcelain lid.005 | 1 | mesh 1 | 0 |
| I29 | Porcelain lid.006 | 1 | mesh 1 | 0 |
| I29 | Porcelain lid.007 | 1 | mesh 1 | 0 |
| I29 | Porcelain lid.008 | 1 | mesh 1 | 0 |
| I29 | Porcelain lid.009 | 1 | mesh 1 | 0 |
| I29 | Raised band | 1 | mesh 1 | 0 |
| I29 | Raised band.001 | 1 | mesh 1 | 0 |
| I29 | Raised band.002 | 1 | mesh 1 | 0 |
| I29 | Raised band.003 | 1 | mesh 1 | 0 |
| I29 | Raised band.004 | 1 | mesh 1 | 0 |
| I29 | Raised band.005 | 1 | mesh 1 | 0 |
| I29 | Raised band.006 | 1 | mesh 1 | 0 |
| I29 | Raised band.007 | 1 | mesh 1 | 0 |
| I29 | Raised band.008 | 1 | mesh 1 | 0 |
| I29 | Raised band.009 | 1 | mesh 1 | 0 |
| I29 | Raised band.010 | 1 | mesh 1 | 0 |
| I29 | Raised band.011 | 1 | mesh 1 | 0 |
| I29 | Raised band.012 | 1 | mesh 1 | 0 |
| I29 | Raised band.013 | 1 | mesh 1 | 0 |
| I29 | Raised band.014 | 1 | mesh 1 | 0 |
| I29 | Recess | 1 | mesh 1 | 0 |
| I29 | Recessed grip | 1 | mesh 1 | 0 |
| I29 | Recessed grip.001 | 1 | mesh 1 | 0 |
| I29 | Recessed grip.002 | 1 | mesh 1 | 0 |
| I29 | Sash | 1 | mesh 1 | 0 |
| I29 | Sash glint | 1 | mesh 1 | 0 |
| I29 | Sash glint.001 | 1 | mesh 1 | 0 |
| I29 | Sash glint.002 | 1 | mesh 1 | 0 |
| I29 | Sash glint.003 | 1 | mesh 1 | 0 |
| I29 | Sash glint.004 | 1 | mesh 1 | 0 |
| I29 | Sash glint.005 | 1 | mesh 1 | 0 |
| I29 | Sash glint.006 | 1 | mesh 1 | 0 |
| I29 | Sash.001 | 1 | mesh 1 | 0 |
| I29 | Sash.002 | 1 | mesh 1 | 0 |
| I29 | Sash.003 | 1 | mesh 1 | 0 |
| I29 | Sash.004 | 1 | mesh 1 | 0 |
| I29 | Sash.005 | 1 | mesh 1 | 0 |
| I29 | Sash.006 | 1 | mesh 1 | 0 |
| I29 | Seat detail | 1 | mesh 1 | 0 |
| I29 | Seat detail.001 | 1 | mesh 1 | 0 |
| I29 | Seat insert | 1 | mesh 1 | 0 |
| I29 | Seat insert.001 | 1 | mesh 1 | 0 |
| I29 | Shelf lip | 1 | mesh 1 | 0 |
| I29 | Shelf lip.001 | 1 | mesh 1 | 0 |
| I29 | Shelf lip.002 | 1 | mesh 1 | 0 |
| I29 | Shelf lip.003 | 1 | mesh 1 | 0 |
| I29 | Side wall | 1 | mesh 1 | 0 |
| I29 | Side wall.001 | 1 | mesh 1 | 0 |
| I29 | Sill bead | 1 | mesh 1 | 0 |
| I29 | Sketchbook | 1 | mesh 1 | 0 |
| I29 | Sketchbook.001 | 1 | mesh 1 | 0 |
| I29 | Sketchbook.002 | 1 | mesh 1 | 0 |
| I29 | Sketchbook.003 | 1 | mesh 1 | 0 |
| I29 | Skirting | 1 | mesh 1 | 0 |
| I29 | Slipware band | 1 | mesh 1 | 0 |
| I29 | Slipware band.001 | 1 | mesh 1 | 0 |
| I29 | Slipware band.002 | 1 | mesh 1 | 0 |
| I29 | Slipware band.003 | 1 | mesh 1 | 0 |
| I29 | Slipware band.004 | 1 | mesh 1 | 0 |
| I29 | Slipware band.005 | 1 | mesh 1 | 0 |
| I29 | Stool rim | 1 | mesh 1 | 0 |
| I29 | Stool rim.001 | 1 | mesh 1 | 0 |
| I29 | Stool rim.002 | 1 | mesh 1 | 0 |
| I29 | Stool seat | 1 | mesh 1 | 0 |
| I29 | Stool seat.001 | 1 | mesh 1 | 0 |
| I29 | Stool seat.002 | 1 | mesh 1 | 0 |
| I29 | Storage drawer | 1 | mesh 1 | 0 |
| I29 | Storage drawer.001 | 1 | mesh 1 | 0 |
| I29 | Storage drawer.002 | 1 | mesh 1 | 0 |
| I29 | Storage drawer.003 | 1 | mesh 1 | 0 |
| I29 | Storage drawer.004 | 1 | mesh 1 | 0 |
| I29 | Storage drawer.005 | 1 | mesh 1 | 0 |
| I29 | Storage drawer.006 | 1 | mesh 1 | 0 |
| I29 | Storage drawer.007 | 1 | mesh 1 | 0 |
| I29 | Storage drawer.008 | 1 | mesh 1 | 0 |
| I29 | Storage drawer.009 | 1 | mesh 1 | 0 |
| I29 | Storage drawer.010 | 1 | mesh 1 | 0 |
| I29 | Storage drawer.011 | 1 | mesh 1 | 0 |
| I29 | Storage drawer.012 | 1 | mesh 1 | 0 |
| I29 | Storage drawer.013 | 1 | mesh 1 | 0 |
| I29 | Storage drawer.014 | 1 | mesh 1 | 0 |
| I29 | Turned legs | 1 | mesh 1 | 0 |
| I29 | Turned legs.001 | 1 | mesh 1 | 0 |
| I29 | Turned legs.002 | 1 | mesh 1 | 0 |
| I29 | Turned legs.003 | 1 | mesh 1 | 0 |
| I29 | Turned legs.004 | 1 | mesh 1 | 0 |
| I29 | Turned legs.005 | 1 | mesh 1 | 0 |
| I29 | Turned legs.006 | 1 | mesh 1 | 0 |
| I29 | Turned legs.007 | 1 | mesh 1 | 0 |
| I29 | Turned legs.008 | 1 | mesh 1 | 0 |
| I29 | Turned legs.009 | 1 | mesh 1 | 0 |
| I29 | Turned legs.010 | 1 | mesh 1 | 0 |
| I29 | Turned legs.011 | 1 | mesh 1 | 0 |
| I29 | Vertical stile | 1 | mesh 1 | 0 |
| I29 | Vertical stile.001 | 1 | mesh 1 | 0 |
| I29 | Vertical stile.002 | 1 | mesh 1 | 0 |
| I29 | Vertical stile.003 | 1 | mesh 1 | 0 |
| I29 | Wall batten | 1 | mesh 1 | 0 |
| I29 | Wall batten.001 | 1 | mesh 1 | 0 |
| I29 | Wall batten.002 | 1 | mesh 1 | 0 |
| I29 | Wall batten.003 | 1 | mesh 1 | 0 |
| I29 | Wall trim | 1 | mesh 1 | 0 |
| I29 | Wall trim.001 | 1 | mesh 1 | 0 |
| I29 | Wall trim.002 | 1 | mesh 1 | 0 |
| I29 | Wall trim.003 | 1 | mesh 1 | 0 |
| I29 | Walnut shelf | 1 | mesh 1 | 0 |
| I29 | Walnut shelf.001 | 1 | mesh 1 | 0 |
| I29 | Walnut shelf.002 | 1 | mesh 1 | 0 |
| I29 | Walnut shelf.003 | 1 | mesh 1 | 0 |
| I29 | Wheel-thrown pottery | 1 | mesh 1 | 0 |
| I29 | Wheel-thrown pottery.001 | 1 | mesh 1 | 0 |
| I29 | Wheel-thrown pottery.002 | 1 | mesh 1 | 0 |
| I29 | Wheel-thrown pottery.003 | 1 | mesh 1 | 0 |
| I29 | Wheel-thrown pottery.004 | 1 | mesh 1 | 0 |
| I29 | Wheel-thrown pottery.005 | 1 | mesh 1 | 0 |
| I29 | Wheel-thrown pottery.006 | 1 | mesh 1 | 0 |
| I29 | Wheel-thrown pottery.007 | 1 | mesh 1 | 0 |
| I29 | Wheel-thrown pottery.008 | 1 | mesh 1 | 0 |
| I29 | Wheel-thrown pottery.009 | 1 | mesh 1 | 0 |
| I29 | Wheel-thrown pottery.010 | 1 | mesh 1 | 0 |
| I29 | Wheel-thrown pottery.011 | 1 | mesh 1 | 0 |
| I29 | Wheel-thrown pottery.012 | 1 | mesh 1 | 0 |
| I29 | Wheel-thrown pottery.013 | 1 | mesh 1 | 0 |
| I29 | Wheel-thrown pottery.014 | 1 | mesh 1 | 0 |
| I29 | Wheel-thrown pottery.015 | 1 | mesh 1 | 0 |
| I29 | Wheel-thrown pottery.016 | 1 | mesh 1 | 0 |
| I29 | Wheel-thrown pottery.017 | 1 | mesh 1 | 0 |
| I29 | Wheel-thrown pottery.018 | 1 | mesh 1 | 0 |
| I29 | Wheel-thrown pottery.019 | 1 | mesh 1 | 0 |
| I29 | Wheel-thrown pottery.020 | 1 | mesh 1 | 0 |
| I29 | Wheel-thrown pottery.021 | 1 | mesh 1 | 0 |
| I29 | Window apron | 1 | mesh 1 | 0 |
| I29 | Window bevel | 1 | mesh 1 | 0 |
| I29 | Window bevel.001 | 1 | mesh 1 | 0 |
| I29 | Window casing | 1 | mesh 1 | 0 |
| I29 | Window casing.001 | 1 | mesh 1 | 0 |
| I29 | Window stool | 1 | mesh 1 | 0 |

## 9. Keyed channels that never change value (residue keys)

These channels carry keyframes but the value is the same at every frame, so nothing moves on screen. Most are leftovers of retimes or neutralised moves (e.g. the Cut 13 WORDS dim/brighten on `Glaze | seafoam`, frames 736–899, was flattened but its 32 keys remain).

| Owner | Channel | Keys | Key span |
|---|---|---|---|
| object B004 \| Pencil • tip drives the stroke | rotation_euler[0] | 85 | 523–646 |
| object B004 \| Prompt card | location[0] | 4 | 510–524 |
| object B004 \| Prompt card | location[1] | 4 | 510–524 |
| object B004 \| Prompt card | rotation_euler[0] | 4 | 510–524 |
| object B007 \| On the back bench | location[0] | 32 | 985–1016 |
| object B007 \| On the back bench | location[1] | 32 | 985–1016 |
| object B008 \| closing hinge | rotation_euler[0] | 5 | 1137–1168 |
| object B008 \| closing hinge | rotation_euler[2] | 5 | 1137–1168 |
| object B008 \| Tray • drop | location[0] | 59 | 1186–1244 |
| object B008 \| Tray • drop | location[1] | 59 | 1186–1244 |
| object B008 \| Tray • drop | rotation_euler[0] | 59 | 1186–1244 |
| object B008 \| Tray • drop | rotation_euler[2] | 59 | 1186–1244 |
| object Binding \| spine | scale[0] | 4 | 1136–1168 |
| object Binding \| spine | scale[1] | 4 | 1136–1168 |
| object Camera \| Wide → Tray | rotation_euler[1] | 58 | 1300–1357 |
| object Camera \| Wide → Tray | rotation_euler[2] | 58 | 1300–1357 |
| material Daybreak · edge | nodes["Emission"].inputs[1].default_value[0] | 3 | 976–1015 |
| material Daybreak · foliage | nodes["Emission"].inputs[1].default_value[0] | 3 | 976–1015 |
| material Daybreak · haze | nodes["Emission"].inputs[1].default_value[0] | 3 | 976–1015 |
| material Daybreak · leaves | nodes["Emission"].inputs[1].default_value[0] | 3 | 976–1015 |
| material Daybreak · sky | nodes["Emission"].inputs[1].default_value[0] | 3 | 976–1015 |
| material Glaze \| seafoam | nodes["Body"].inputs[0].default_value[0] | 4 | 736–899 |
| material Glaze \| seafoam | nodes["Body"].inputs[0].default_value[1] | 4 | 736–899 |
| material Glaze \| seafoam | nodes["Body"].inputs[0].default_value[2] | 4 | 736–899 |
| material Glaze \| seafoam | nodes["Body"].inputs[0].default_value[3] | 4 | 736–899 |
| material Glaze \| seafoam | nodes["Bounce"].inputs[0].default_value[0] | 4 | 736–899 |
| material Glaze \| seafoam | nodes["Bounce"].inputs[0].default_value[1] | 4 | 736–899 |
| material Glaze \| seafoam | nodes["Bounce"].inputs[0].default_value[2] | 4 | 736–899 |
| material Glaze \| seafoam | nodes["Bounce"].inputs[0].default_value[3] | 4 | 736–899 |
| material Junction \| amber | nodes["Bounce"].inputs[1].default_value[0] | 4 | 663–742 |

## 10. Every film-frame change checked

Delivered `Unit-01-Ravi-FINAL.mp4` (1356 frames, the locked picture; FIX1 differs only in desk-letter geometry) was compared frame by frame (320×180 grey, a frame counts as changed when >20 pixels differ by >6 levels). 612 frames change, in 24 runs. **0 runs have no animation row** behind them.

| Run (frames) | Animation rows |
|---|---|
| 59–63 | A001, A002, A003, A004, A005, A006, A007 |
| 68–68 | A001, A002, A003, A004, A005, A006, A007 |
| 71–76 | A001, A002, A003, A004, A005, A006, A007 |
| 80–133 | A008, A009, A010, A011 |
| 196–207 | A010 |
| 213–283 | A012, A013, A014, A015, A016, A017, A018, A019 |
| 346–394 | A018, A020, A021, A022, A023 |
| 424–424 | A001, A002, A003, A004, A005, A006 |
| 435–439 | A001, A002, A003, A004, A005, A006, A024 |
| 442–449 | A023, A024 |
| 512–646 | A025, A026, A027, A028, A029, A030, A031, A032 |
| 668–668 | A032, A034, A035, A036, A037, A038 |
| 674–674 | A032, A039, A040, A041, A042, A043 |
| 740–745 | A045, A046, A047 |
| 899–911 | A008 |
| 923–934 | A052 |
| 949–958 | A053, A054, A055, A056, A057, A058, A059 |
| 988–1016 | A060, A061 |
| 1041–1051 | A046, A054, A055, A056, A057, A058, A059, A062, A063, A064, A065, A066, A067, A068, A069 |
| 1057–1061 | A069 |
| 1089–1134 | A005, A008, A021, A027, A053, A061, A070 |
| 1138–1168 | A071, A072, A073, A074, A075, A076 |
| 1195–1244 | A077, A078 |
| 1301–1356 | A079, A080 |

11 animation rows change values in frames where the film shows no measurable change (too small at 320×180, or hidden/occluded): A033 (663–665), A034 (665–667), A037 (669–671), A038 (669–671), A039 (671–673), A040 (671–673), A044 (676–678), A048 (754–759), A049 (756–768), A050 (756–768), A051 (783–790).


## 11. Cross-check against the Dec 22 visual inventory (73 changes)

The Dec 22 list was made on the Cut 13 timeline; Unit 1 was retimed afterwards (pauses moved), so frames drift. 62 rows overlap an animation row in frames (a loose match: it shows something animates then, not that it is the same item); 11 were matched by hand by item name; 0 unmatched. Two Cut 13 changes (WORDS dims / brightens back) no longer happen.

| Dec 22 row | What happened | Animation row(s) now | How matched |
|---|---|---|---|
| U1-01 | Screen powers up: green glow brightens, then settles a little | A001, A002, A003, A004 | frame overlap |
| U1-02 | Green light spills onto the terminal case (power-up) | A001, A002, A003, A004 | frame overlap |
| U1-03 | "LLM" types onto the screen, left to right | A001, A002, A003, A004 | frame overlap |
| U1-04 | WORDS grows and flies in from the dictionary | A001, A002, A003, A004 | frame overlap |
| U1-05 | WORDS bounce 1 (biggest) | A009, A010, A011 | frame overlap |
| U1-06 | NUMBERS grows and flies in from the screen | A009, A010, A011 | frame overlap |
| U1-07 | WORDS bounce 2 | A009, A010, A011 | frame overlap |
| U1-08 | WORDS bounce 3 (smallest), lands | A009, A011 | frame overlap |
| U1-09 | NUMBERS bounce 1 | A009, A011 | frame overlap |
| U1-10 | NUMBERS bounce 2 | A011 | frame overlap |
| U1-11 | NUMBERS bounce 3, lands | A011 | frame overlap |
| U1-12 | Dictionary page 1 turns | A010, A012, A013, A014 | frame overlap |
| U1-13 | Dictionary page 2 turns | A012, A013, A014, A015 | frame overlap |
| U1-14 | NUMBERS shrinks away | A012, A013, A014, A015 | frame overlap |
| U1-15 | Dictionary page 3 turns | A012, A013, A014, A015 | frame overlap |
| U1-16 | ENGLISH grows and flies off the dictionary | A014, A016, A017, A018 | frame overlap |
| U1-17 | ENGLISH bounce 1 | A019 | frame overlap |
| U1-18 | ENGLISH bounce 2 | A019 | frame overlap |
| U1-19 | ENGLISH bounce 3, lands | A019 | frame overlap |
| U1-20 | ENGLISH shrinks away | A018, A020, A021, A022 | frame overlap |
| U1-21 | Green curly arrow draws from WORDS | A018, A020, A021, A022 | frame overlap |
| U1-22 | "1, 2, 3…" grows and flies in from the screen | A018, A020, A021, A022 | frame overlap |
| U1-23 | Arrowhead pops on | A020, A022, A023 | frame overlap |
| U1-24 | "1, 2, 3…" bounce 1 | A020, A022, A023 | frame overlap |
| U1-25 | "1, 2, 3…" bounce 2 | A022 | frame overlap |
| U1-26 | "1, 2, 3…" bounce 3, lands | A022 | frame overlap |
| U1-27 | Arrow erases from its tail | A022 | frame overlap |
| U1-28 | Arrowhead shrinks away | A023 (second burst) | manual (frames moved by the Dec 22 retime) |
| U1-29 | Screen glow pulses brighter, then settles | A001, A002, A003, A004 | frame overlap |
| U1-30 | Green spill on the case pulses with the screen | A001, A002, A003, A004 | frame overlap |
| U1-31 | Paper card grows and drops onto the desk | A025, A026, A027 | frame overlap |
| U1-32 | Pencil appears above the card | A025, A026, A027 | frame overlap |
| U1-33 | Pencil lowers onto the paper | A025, A026, A027 | frame overlap |
| U1-34 | Pencil draws one wavy line | A025, A026, A027, A028 | frame overlap |
| U1-35 | Pencil lifts and moves aside | A029, A030, A031 | frame overlap |
| U1-36 | Orange ring pops in at the end of the line | A029, A030, A031 | frame overlap |
| U1-37 | Top dashed line draws (6 dashes) | A029, A030, A032 | frame overlap |
| U1-38 | Orange ring pulses (grows 9%, then back) | A029, A030, A032 | frame overlap |
| U1-39 | Orange ring glows brighter, then fades back | A029, A030, A032, A033 | frame overlap |
| U1-40 | Bottom dashed line draws (6 dashes) | A029, A030, A032 | frame overlap |
| U1-41 | "LLM" fades off the screen | A045 | manual (frames moved by the Dec 22 retime) |
| U1-42 | WORDS dims to a darker green | no longer happens: keys flattened (section 9) | manual (frames moved by the Dec 22 retime) |
| U1-43 | Screen copies the pencil line: a curve draws across | A046, A047 | manual (frames moved by the Dec 22 retime) |
| U1-44 | Orange ring pops in where the line splits | A048 | manual (frames moved by the Dec 22 retime) |
| U1-45 | Two branches draw out from the split (up and down) | A045, A046 | frame overlap |
| U1-46 | Yellow "next step" dot pops in at the end of the top branch | A045, A046, A047 | frame overlap |
| U1-47 | WORDS brightens back to seafoam | no longer happens: keys flattened (section 9) | manual (frames moved by the Dec 22 retime) |
| U1-48 | WORDS pulses (grows 10%, then back) | A008 (third burst) | manual (frames moved by the Dec 22 retime) |
| U1-49 | A gold shine sweeps across "1, 2, 3…" | A052 | manual (frames moved by the Dec 22 retime) |
| U1-50 | Light bulb grows into view above the terminal | A008 | frame overlap |
| U1-51 | Bulb warms up and glows brighter | A008 | frame overlap |
| U1-52 | Warm amber light spills onto the terminal case | A008 | frame overlap |
| U1-53 | Window daylight brightens, then settles back | A052, A053, A054, A055 | frame overlap |
| U1-54 | LANGUAGE MODELS sign grows and drops onto the back bench | A052, A053, A054, A055 | frame overlap |
| U1-55 | Sign bounce 1 | A053, A054, A055, A056 | frame overlap |
| U1-56 | Sign bounce 2, lands | A053, A054, A055, A056 | frame overlap |
| U1-57 | Amber spill on the case fades out | A060, A061 | frame overlap |
| U1-58 | Bulb cools; its hot glint dims | A060, A061 | frame overlap |
| U1-59 | Six light rays retract into the bulb | A060, A061 | frame overlap |
| U1-60 | Fork diagram shrinks away | A060, A061 | frame overlap |
| U1-61 | "Google" wipes onto the screen, top to bottom | A060, A061 | frame overlap |
| U1-62 | Bulb shrinks away | A046, A054, A055, A056 | frame overlap |
| U1-63 | Card (with line and pencil) shrinks away | A046, A054, A055, A056 | frame overlap |
| U1-64 | WORDS shrinks away | A069 | frame overlap |
| U1-65 | "1, 2, 3…" shrinks away | A069 | frame overlap |
| U1-66 | "Google" fades off the screen | A070 | manual (frames moved by the Dec 22 retime) |
| U1-67 | Screen dims back to standby | A005 (third burst) | manual (frames moved by the Dec 22 retime) |
| U1-68 | Sign shrinks away | A061 (second burst) | manual (frames moved by the Dec 22 retime) |
| U1-69 | Spine unfolds to full height as it closes | A008, A021, A027, A053 | frame overlap |
| U1-70 | Dictionary cover swings up and closes | A008, A021, A027, A053 | frame overlap |
| U1-71 | Pages press flat inside the closing book | A008, A021, A027, A053 | frame overlap |
| U1-72 | Empty tray drops in from above and lands (shadow first) | A005, A061, A070, A071 | frame overlap |
| U1-73 | Camera pushes in and tilts down toward the tray (continues into Unit 2) | A077, A078 | frame overlap |

## 12. Facts the reviewer should see (no verdicts)

- LANGUAGE MODELS sign: object `B007 | LANGUAGE MODELS` (text) under empty `B007 | On the back bench`. It drops in at f985–1016 (location, 32 keys per channel on consecutive frames) and scales to zero at f1123–1136; frames 1140 and 1290 of the delivered film show the back bench empty. Standing rule (Dec 22): the sign appears in Unit 1 and never disappears.
- Grouping: one empty `Workshop | CRT terminal and keyboard` parents 200 objects including the screen words (LLM, Google), the Echo fork lines, the lamp, rays and the "Two possibilities" card; the room empty parents 390 objects. The set is built inside this file, not linked from the shared kit workshop set (PIPE-UNIFY RD-SET-U1).
- Library use: 0 linked libraries, 0 node groups, 0 images. All 97 materials are local; several animated materials are shared by 2–20 objects (CRT casing fade A001–A006, A055–A059).
- Per-frame baked keys (8+ consecutive frame keys) on 13 rows: desk-word location/scale arcs A008–A011, A018/A019, A021/A022, sign drop A060, tray drop A077/A078, camera move A079/A080 (58 keys per channel).
- Pencil A029/A030: 255 keys over f523–646 (marked sparse only because no 8 consecutive integer-frame keys; keys sit on sub-frames).
- No constraints, drivers or NLA anywhere; one load_post handler `_on_blendfile_load_post` registered from an embedded text; 5 embedded texts (4 font licences + START HERE).
- World: plain black colour, nodes off; background is room geometry lit by emission/diffuse materials, one light object, one camera.
- Render: Cycles CPU, 3 samples, no denoise, 0 bounces, 5 transparent, persistent data on, filter 1.5 (kit preset says 1.15: compare).
- Audio: 10 packed sound strips in the file (1 music, 9 voice).
- 30 keyed-but-constant channels remain (section 9).

## 13. Totals by type and completeness

| Items by category | Count |
|---|---|
| Other | 18 |
| Desk word / lettering | 4 |
| Workshop set | 4 |
| Card / pencil / arrow | 3 |
| Book | 1 |
| Camera | 1 |
| Light / lamp | 1 |
| Sub-items listed in section 8 | 404 |

| Animation rows by owner | Count |
|---|---|
| object | 31 |
| curve data | 24 |
| shader nodes | 18 |
| shape keys | 7 |
| Residue (keyed, constant) channels | 30 |

**Completeness score: 92 / 100.**

Why not 100:
- Every animated F-curve in FIX1 is a row or a residue entry, and every film-frame change run maps to a row (0 unexplained) — this part is complete.
- Items are grouped by top-level parent; the 590 objects under the CRT and room groups appear as sub-items (section 8), not one row each. Static set dressing (brushes, plants, jars, planks) is listed by group, not per object.
- Categories come from name matching; a few are wrong (e.g. the CRT group is tagged "Light / lamp", 17 small set pieces are "Other"). The reviewer should read the item name, not the category.
- Source scripts are name matches, not proof of which script built an item.
- Key values were not dumped (only counts, spans, change frames); motion shape (ease, arc, bounce) is not described per row.
- The film check is at 320×180; 11 rows change values below that threshold (listed in section 10).
