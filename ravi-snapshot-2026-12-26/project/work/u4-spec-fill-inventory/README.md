# U4-SPEC-FILL-INVENTORY — evidence

Read-only. No spec edits, no Blender, no pins/manifests/delivery touched.
Reproduce (cwd PROJ `~/workspace/projects/section-zero-blender`):
`render-slot/cpulock --job U4-SPEC-FILL-INVENTORY -- nice -n 15 python3 work/u4-spec-fill-inventory/inventory.py`
→ `run.log`, writes `inventory.json` beside it. Hostile: same wrapper with
`python3 work/u4-spec-fill-inventory/probe.py` → `probe.log` (3/3 refuse by name).

## Reference (measured, not copied)
- `unit4-build/dump`: Picture-04-Ravi-v3.blend SHA-256 `e6ecc3aa…4901`
  (before == after), scene "04 • A third number", frames 1–1962 @30fps,
  acceptance PASS, evaluated keys 1516, channels 1016, not_evaluated 45.
- Counts: objects 1376, meshes 988, curves 140, materials 224 (all 224 used),
  actions 427, collections 18, cameras 1, lights 1, fonts 5, images 1 (packed
  photo), libraries 0. Animated objects 344, fcurves 1120
  (scale 486, location 201, rotation_euler 129, hide_render 107,
  visible_shadow 102, hide_viewport 62, delta_scale 27, delta_location 6).

## Primary layer per object (U3 INDEX pattern, exactly once, sums to 1376)
| layer | objects | spec must declare |
|---|---|---|
| sets | 450 | Atelier 390 + workbench 16 + brush jar 44: linked workshop set, LANGUAGE MODELS sign never leaves; static vs animated split per object |
| dictionary_rig | 39 | dictionary collection, shape keys (Pressed together), leaves/signatures |
| camera | 2 | Camera \| Wide → Tray + Window wash light; rig fit (dolly/aim), lens, focus pull at CRT dive |
| assets | 885 | props library: everything else, grouped below; census exact, parents/mpi from dump, faded groups overridable |

Collections (first-listed): 04.01 Size/history/speed 334, Terminal & keyboard 181,
03.04 Direction/comparison 133, 03.02 Size/history 62, Dissolve 45, Printed
surfaces 45, 06 B007 idea 29, 08 B004–06 24, 07 B001–03 21, Scene 6,
B048 inside-computer 3, B008 tray 2 (+ sets/dictionary/camera above).

## Cross-cutting layers (declarations over objects)
- **render**: Cycles, 1280×720@100%, 30fps, Standard (dump scene); kit preset.
- **layout/anim**: 344 animated objects / 1120 fcurves above; delta transforms
  on 33 fcurves (delta_scale 27 + delta_location 6) — spec_eval delta rules apply.
- **look**: 224 materials, object colour channels in dump `col.f32`;
  label style B, axis colour reserved (standards).
- **hide-render/fades**: hide_render keyed on 107 fcurves; tray names fade
  (only fades, Cut 16 inventory) — declare per object, kit 14f exits are
  intended differences, not dump values.
- **arrows**: extras 19 = 16 Arrowhead + Size/History/Speed Arrow.
  13 boat heads (galleon…speedboat, drawn 1–1962; cutter head 566–1962),
  Z head `Arrowhead` 58–514, register heads 1347–1387 / 1453–1520,
  Size 1327–1816, History 1393–1816, Speed 1443–1816. Plus 13 Shaft + 13 Vector.
  Spec: boats_map story XYZ (speed = third number), seat/world sizing, overlap shrink.
- **leaders/tethers**: extras 5 (B035 Copper line 1–46, Leader carrack 1–16,
  Leader houseboat 1–46 + 2 threads same spans); `Tether.A/B` missing — v3 lines
  are keyed, parent/local offset recorded, no Tether rig. Story rule: leaders
  only where many labels need them; these exit early (f16/f46).
- **boats_map**: 13 Word labels, Model houseboat/speedboat, Fleet cutter/
  houseboat×2/speedboat; story XY from U3 + Z speed per boat.
- **photo**: B040 682–701, Photograph/paper/rim/full-frame 708–791; packed
  image `B040 | Full exposure v2`; post-build re-exposure spec like U3 photo.
- **sound**: takes B036–B048 (u4-v2.json, 1962f, pauses listed); music one
  continuous run; shutter separate SFX, never in music.
- **intended-differences**: owned by U4-GEN-INPUTS (14 superseded fix intents)
  at Unit 4's turn; nothing declared here.

## Tray surface + Z axis (story firsts)
- Tray: geom surfaces = 1, `B008 | Tray • fluted stoneware` (drawn 1–1962);
  hub height from this surface's own geometry, never from a resting object.
- Z/speed axis first introduced here: `B036 | Speed axis` + Spindle inlay drawn
  58–1325, heading 84–514, head 58–514. Grid instance must declare
  `z_axis: true` with reason (narration introduces it); U3 declared false.
- Speed-reference grid: 36 Parallel lines + fulcrum/stud drawn 77–1801
  (staggered build), per-grid duration/pulses declared, not film-wide.

## Story-order introduction moments (drawn = present + world basis >1e-3)
Words from Cut 16 inventory (unit4-inventory.md); frames re-derived from v3 dump.
| element | first drawn | beat | words |
|---|---|---|---|
| inherited tray/arrows/labels/sign/CRT | 1 | B036 (f1) | continuity from Unit 3 |
| readout third slot `,0` | 20 | B036 | "We need a third number…" |
| Z axis + spindle + head | 58 | B036 | "…pointing straight up from the tray." |
| speed grid lines | 77 | B036→B037 (f143) | grid builds in pause |
| digit 3 / digit 4 | 234 / 371 | B037/B038 | "above" / rise |
| leaders/tethers exit | last 16/46 | B036 | shrink away early |
| photo viewfinder / print | 682 / 708 | B039 (f535) | "Let's keep a picture of this pattern, too." |
| cutter head joins arrows | 566 | B039 | 13 arrows gain speed |
| register + jaws | 1305 | B044 (f1173) | "Move it this way…" |
| Size/History/Speed arrows | 1327/1393/1443 | B045 (f1324) | highlights on words |
| fourth slot underline / value | 1531 / 1594 | B046 (f1521) | "need a fourth number" |
| trial direction | 1643 | B047 (f1639) | "Where could its arrow go?" |
| grid/axis exit | last 1801/1325 | B047/B048 | perpendicular to all three |
| inside-computer B048 | 1 (parked, CRT dive ~1847) | B048 (f1847) | "Let's step inside the computer…" |

Named limit: FONT/curve objects (sign, Echo) have near-zero basis norm —
judged by presence span (sign 1–1962, Echo 1–1864), not drawn span.

## Never-read channels (10, f1865–1962)
`B001 | LLM#2|body_hash`, `B007 | Google#2|body_hash`,
`Echo | opening#2|bevel_start/end`, `Echo | fork#2|bevel_start/end`,
`Echo | fork.001#2|bevel_start/end`, `Echo | junction#2|bevel_start/end`
(KeyError@f1865 in v3.json). Spec fill must not read these from f1865 on;
values before f1865 only, or declare the gap. Also 45 Clear plate objects
not_evaluated (Dissolve collection, compositor Mix Fac constant 0 — never
reach picture; acceptance boundary).

## Gaps / owners
- Spec fill itself, camera rig fit, hub height, boats_map XYZ, props census:
  Unit 4 turn after LOCK-U3 (U4-GEN-INPUTS scheduled, depends LOCK-U3).
- Intended differences from 14 superseded U4 jobs: U4-GEN-INPUTS.
- This inventory changes nothing on screen; it is the spec-fill map.
