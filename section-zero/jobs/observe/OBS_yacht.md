# OBS_yacht — yacht type and material across the video (P008, job J0020)

Instruction: `plans/jobs/pending/P008.md` (created 22:54 from MATERIAL_PROGRESSION.md). Agent 071b591c. Read-only on the video; nothing rendered, nothing in any scene or stretch branch edited.
Drive: doc https://drive.google.com/file/d/1Nem3rFklTPXQDWTg4pMx4rsKqkXd9tYo/view · sheet https://drive.google.com/file/d/1A6Wb_2QqKN44vrak7WYz-7qBPeBrrlkB/view (Drive doc uploaded before this line was added; body identical).
Evidence sheet (looked at): [yacht/OBS_yacht_sheet.jpg](yacht/OBS_yacht_sheet.jpg) · sources: [yacht/sources_sheet.jpg](yacht/sources_sheet.jpg) · cut procession strip: [yacht/cut_fleet_strip.jpg](yacht/cut_fleet_strip.jpg).
Clocks: scene time unless marked "local" (node keys = scene − 2.133) or "cut" (B051–055: scene = cut + 2.145).

## 0. Correction to the instruction's premise
P008 says "from Beat 21 the scene shows a sailing yacht". **It does not.** In live v19 (and in ChatGPT's cut) every yacht in B009–B035 is the **motor yacht**:
- B009–B020: thick die-cut sticker `sticker/yacht.webp` (motor), plaques are text only.
- B021–B030: `motor-yacht` image (`muse-derived/b021-025/motor-yacht.webp`, 738×292, motor) in `two-numbers/vessels/motor-yacht-set` (root, owned by b021-025). Checked on the B021 crops 128.0/128.2/128.4/130.0 s and the B026–030 1 fps sheet 160–195 s.
- B031–B035: text chip `chip-yacht` + ray only, no object.
- B036–B052 (cut; not yet built here): yacht is only a word label.
The sailing yacht exists only as **unused ChatGPT files** (turntable `twod/assets/two-numbers/yacht/` 82 frames, `yacht-ceramic.png`, atlas `camera-yacht-14…81`, atlas `models/yacht.blend/.png`) and in **one place on screen in the cut: the B053–B056 wire procession** (`computer/fleet/yacht.png`, 210×105).
MATERIAL_PROGRESSION.md row B021 said this correctly ("the scene uses a static Muse-derived motor-yacht.webp"); the P008 summary line compressed it wrongly.

## 1. Findings
| # | Range | Finding | Measure now | Class |
|---|---|---|---|---|
| Y1 | 128.03–129.73 (B021 tilt, tilt-pose 0.4→68) | Motor yacht is one **flat still through the camera tilt** while canoe and galleon switch through 69 tilt-registered views on the shared `tilt-pose`. The yacht does not change perspective with the camera → breaks "one shared camera". | **52 frames** @30 fps static-perspective yacht | objective (shared camera) |
| Y2 | 128.03–196.8 (B021–B031 lead-in) | Its ground shadow `cer-atlas-yacht-shadow` (144×34) was rendered for the **sailing** atlas yacht, not this hull. Shape is a soft ellipse so it reads acceptably, but it is not the object's own shadow. | 1 borrowed shadow asset | standard choice (material rule: matching shadow) |
| Y3 | 128.03–196.8 | Still is a 738×292 crop derived from `spatial/yacht.png` (840×440); fine at its ~150 px screen width, but no turntable exists. Superseded by Y1 fix. | — | — |
| Y4 | 147.1–153.0 (B024) | `motor-yacht` x keys are per-frame "linear" keys measured from the cut (baked motion), two slides with a 1.0 s hold; already P001 #8. | — | objective, already planned |
| Y5 | cut 352.1–359.1 = scene ≈354.2–361.2 (B054–B055) | **The only wrong-type yacht on screen**: the wire procession's yacht is a **sailing** yacht (triangle sail), conflicting with the motor yacht of B009–B035. Our B053+ is not built yet, so this is a build input, not a live defect. | ≈ **7.0 s ≈ 210 frames** in the cut (±0.6 s, from 0.6 s sampling of 5 fps frames) | objective (one evolving asset set) |
| Y6 | — | Atlas `src/ceramic-direction/assets/atlas/models/yacht.blend` is the **sailing** model; `assets-intake/spatial/yacht.blend` is the **motor** model. Same file name, different boats — a trap for any job. | — | process risk |

Frames showing the wrong yacht **type** in live v19 B001–B035: **0**. Frames where the yacht breaks the shared camera: **52**.

## 2. Sources per material stage (all motor)
| Stage (Hadi's material rule) | Beats | Source | Status |
|---|---|---|---|
| 1D thick sticker | B009–B020 | `muse/final/sticker/yacht.webp` + shadow, rank variants | done (v16), motor ✓ |
| 2D = 3D object, turning with the tilt | B021–B035 | `assets-intake/spatial/yacht.blend` (motor; opens with `-Y`, scripts off) | **being rendered now by P001 J0014** (agent 1d172343, `pipeline/jobs/exe-c-1d172343/yacht_ceramic.py`: own script, ceramic atlas rig read as data, `-Y`; `apply_yacht_views.py` registers the views on `tilt-pose` keeping every later move) |
| 3D refined/glass | B036–B047 | yacht is a label only in this stretch (B036-040 plan: "not needed"); if a refined object is ever wanted, the same `spatial/yacht.blend` | n/a |
| Wireframe (inside computer) | B053–B056 | wire export of `spatial/yacht.blend` with `--disable-autoexec` | **already in B051-055 plan v2 row #4** (verification #9: "yacht is the motor yacht") |
Blender check: I did not open or render the .blend myself — J0014 is doing exactly that in the render slot right now with scripts off, and a second Blender run would only queue behind it (render cap 1). Its views sheet (`exe-c-1d172343/views_sheet.jpg`) shows the registration targets; its yacht output was not yet written at 23:22.

## 3. Where each fix lives (owner)
- **Y1 + Y3 → inside P001 (B021–025 run), already planned:** rows #3 (BL-SEQ motor-yacht views from `spatial/yacht.blend`) and #4 (JSON-M: `motor-yacht` → `views` node on `tilt-pose`, root node owned by b021-025). Nothing new to plan. B026–B035 reuse the same node (B026-030 plan line 83), no new asset.
- **Y2 → add to P001 row #3 (same render):** render the motor yacht's own contact shadow in the same pass (same light as the canoe/galleon atlas shadows) and swap `motor-yacht-shadow.asset` from `cer-atlas-yacht-shadow` to it in the b021-025 fragment's `assets{}`. If J0014 has already finished, a one-row follow-up FIX in b021-025 (BL-S shadow + JSON-1).
- **Y4 → P001 #8**, already planned.
- **Y5 → B051-055 plan v2, rows #4/#9**, already planned; keep the check "yacht wire = motor hull" in its VERIFY.
- **Y6 → STANDARDS/COMMON note:** name the motor model by full path `assets-intake/spatial/yacht.blend`; never `atlas/models/yacht.blend`.

## 4. Before/after measures (for VERIFY)
| Measure | Command | Before | Target |
|---|---|---|---|
| Wrong-type yacht frames, B001–B035 live | 30 fps contact sheet 125–197 s, eye + silhouette | 0 | 0 |
| Yacht frames not on the shared camera (B021 tilt) | per-frame hull aspect vs `tilt-pose` (yacht hull height/length must change with pose like the galleon's) 128.0–129.8 | 52 | 0 |
| Yacht shadow is the yacht's own render | asset id under `motor-yacht-set` | atlas sailing shadow | own render |
| Wrong-type yacht frames, B053–B056 build | sheet of built procession | ≈210 in the cut | 0 |

## 5. Recommended plans
1. **No separate yacht PLAN job is needed.** Y1/Y3/Y4 are P001 rows #3/#4/#8; Y5 is B051-055 #4/#9. P008 closes as "premise corrected, fixes already owned".
2. **One small addition to P001 #3 (or a follow-up FIX in b021-025):** the yacht's own contact shadow (Y2). Sent to the orchestrator for the P001 coordinator; I did not edit P001's branch.
3. **One line in STANDARDS.md / COMMON.md** (Y6) by the next PLAN/pipeline job that owns those files.

## 6. Blind-spot check
- Not rendered: no new frames or proxies; evidence is existing v19 frames (B021 crops, B026–030 1 fps sheet), ChatGPT cut contact sheets B036–065 (3 frames/beat) and the B051–055 5 fps frames. B031–B035 checked from the JSON (chip only), not from frames.
- Y5 duration is from 0.6 s sampling; exact frame count belongs to the B051–055 build's VERIFY.
- Did not open either .blend (J0014 holds that work and the render slot). Motor/sailing identity of each .blend is from their own preview PNGs (`spatial/yacht.png`, `atlas/models/yacht.png`) and J0014's script header.
- Audio not relevant; phone-size not checked (no new visuals).
