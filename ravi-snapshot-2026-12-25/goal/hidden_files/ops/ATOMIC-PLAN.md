# ATOMIC PLAN — Units 3–6 grid grammar on the stable videos (J63, Dec 24, 2026 15:40 EST)

Hadi 15:24: every fix is atomic, one aspect, edit ≤5 min, render only what it changes and splice (the Unit 1 / fastedit way). A long job is allowed only with a measured reason it can't be split.

## Why the 7 PM plan was slow (measured)
| Old job | What it bundled | Waste |
|---|---|---|
| J05 U5 v7, 75 min | full re-bake of every grid event over 3,236 f + full render 1–3,236 | Re-bakes A1/A2 (unchanged since v6, world-fixed already). Re-renders f1–1456, which are byte-for-byte the v6 picture (the retime's first insert is at f1647, C1 now opens at 1458). |
| J40 U6, 17 min | #14 and #17 in one bake | Two objects, two frame ranges, one job: can't see which one fails. |
| J08 U6, 25 min | full render 1–2,346 | The middle f673–2219 has no grid and no world fix. |
| J62, 30 min | "fix every violation" | 24 object groups in one job. |

**The only measured long pole is the grid bake: 2.11 s per computed frame** (J42/J55, real Blender). Render is cheap: Unit 6 whole-unit export path 134 s for 2,340 f (0.06 s/f); Unit 5 with grids ≈ 0.6 s/f (J01b 286 f ≈ 3 min); Unit 3 heavy shots 1.3 s/f. So the jobs are split to ≤5 min **by frame window**: ≤140 computed bake frames, or a render window ≤5 min at the measured rate.

## Proof of the ≤5 min edit (timed)
`origin-grid/stability/atomic/a01_u5_hearth_world.py` (A01 below) was written and compile-checked in about **2.5 min wall clock** (script write + `py_compile` 0.11 s). It turns the Unit 5 "Distant | hearth" spheres into world objects: the anchor is the least-squares intersection of the camera→object rays over every keyed frame, which is exactly the world point the old `screen()` pin was projecting. Radius becomes a world constant. It asserts the world transform on every frame, and stops if the rays are parallel (static camera: that group needs its anchor from scene code instead). **Not run in Blender**: the slot is held by J21. Blender run time is rate-derived: open+save the 140–200 MB blend ≈ 0.5–1 min (from J42's 786 s total minus 664 s bake), edit loop <10 s. **The same ray-anchor pattern converts every screen-pinned dot, pin and anchor group in Units 5/6. One script per group, 2–3 min each.**

**Second measured proof (J64, 15:28):** two real edits in `g3_build_u5v7.py` took **1.0 and 1.1 min** each (B origin = O; C1 opens f1458; check_camera PASS). Measured atomic edit time: ~1 min per code edit.

## Method for every atomic job
1. Edit one aspect (one object group or one grid event) in a bpy script, with asserts. Code-only jobs run in parallel.
2. Apply it in Blender (slot, ≤1 min), and bake only that event's window if it is a grid.
3. Run the J60 motion audit on the saved .blend for that window (headless data, no render, ≤1 min).
4. Render only the frames that changed and splice with `tools/fastedit.py` (stream copy outside the window, framemd5 proves untouched frames are identical).

## Job rows (proposed; jobs.json not edited)
Slot = needs the one Blender slot (2 threads). Times = edit min | slot min (bake/render, rate-derived) .

### Unit 5 (base = v6 picture; v7 timemap 3,236 f)
| ID | One aspect | Frames | Edit | Slot | Deps | Type |
|---|---|---|---|---|---|---|
| A00 | Make v7 base: run `u5_timemap.py` on v6 with `u5-timemap-v7.json` | all (keys only) | 0 | 5 | J64 | ATOMIC |
| A01 | Hearth spheres → world (script ready) | ~f186–3236 visible span; render covered by R-windows | done | 1 | A00 | ATOMIC |
| A02 | Bend joint d(t) along FAR→O as a world parameter (direction.py `joint`) | 1250–2353 | 4 | 1 | A00 | ATOMIC |
| A03 | Joint `light()` spheres → world (ray anchor) | joint span | 3 | 1 | A02 | ATOMIC |
| A04 | 13 boat vector heads: direction = world tip−root | per-arrow; all | 4 | 1 | A00 | ATOMIC |
| A05 | Arrow pin/shaft/head sizes → world per arrow class | all | 4 | 1 | A04 + **Hadi's call (arrow standard)** | ATOMIC, held |
| A06 | Axis words + porcelain tags: world anchor (tip + world offset), face camera, rotation only | tag spans | 4 | 1 | A04 | ATOMIC |
| A07 | Leader/ink lines → world rods between tag anchor and tip | tag spans | 3 | 1 | A06 | ATOMIC |
| A08 | Fleet in passage (wires7) → world positions/paths | wires7 span | 5 | 1 | A00 | ATOMIC |
| A09 | Photo prints → world spot | photo spans | 3 | 1 | **Hadi's call** | held |
| A10 | Same B = O edit in `ab/ab_twoway.py` (after J21 releases the file) | B span | 1 | 0 | J21 | ATOMIC |
| A11 | Move B "local" pulse from f1769 to when the branch point actually reaches O (measure the arrival frame from `joint(t)`; about f1789 or later). The grid is at O, and the point arrives about 20 f later | 1744–2019 (pulse ring only) | 2 | 0 (code), bake in G3 | J64 | ATOMIC |
| A12 | Check A1/A2 local grids for edge-on slivers (8.0° at f423 and f694). Headless J60 read and one frame each; fix only if visible at 400 px | 303–537, 694–880 | 3 | 1 | J60 | ATOMIC (review) |
| A13 | Verify the C1 report's FAR depth 0.17 at f1869: real (camera near FAR) or a checker artefact. Do this before judging the C1 exit | 1840–1869 | 3 | 0 (reads `u5-camera-existing.json`) | — | ATOMIC (research) |
| G1 | Bake C1 (1458–1869) chunk a 1458–1660 | 203 f, ~120 computed | 0 | 4.5 | A00, J64, A13 | ATOMIC |
| G2 | Bake C1 chunk b 1661–1869 | 209 f | 0 | 4.5 | G1 | ATOMIC |
| G3 | Bake B (origin O, J64) 1744–2019 split a/b | 276 f | 0 | 2×4 | J64, A11 | ATOMIC |
| G4 | Bake C2 1989–2353 split a/b/c | 365 f | 0 | 3×4 | A00 | ATOMIC |
| G5 | Camera look-back keys (J57b `apply_to_camera`) | 2972–3236 | 1 | 1 | A00 | ATOMIC |
| G6 | Bake C3 2972–3123 | 152 f | 0 | 4.5 | G5 | ATOMIC |
| G7 | Bake landed 3075–3236 + dashed axes | 162 f | 0 | 4.5 | G5 | ATOMIC |
| R1–R5 | Render + splice windows: 1458–1700, 1701–1950, 1951–2200, 2201–2600, 2601–3236 (each ≤5 min at 0.6 s/f; the last is 636 f ≈ 6.4 min → split 2601–2971 / 2972–3236) | 1458–3236 | 0 | 6×~4 | the bakes/edits in that window + J60 PASS | ATOMIC |
| R0 | Reuse v6 frames 1–1457 by stream copy (no render) | 1–1457 | 0 | 0 | A00 | ATOMIC |

**Look-back proof (J58) = G5 + G6 + G7 + A01/A03/A04/A06/A07 rekeys + R6 (2972–3236 ≈ 2.7 min).** It is the first Unit 5 output.

### Unit 6 (base = v5-prep scene; picture = v4b video)
| ID | One aspect | Frames | Edit | Slot | Deps | Type |
|---|---|---|---|---|---|---|
| B1 | #14 bake chunk a (J40 split) | 1–336 | 0 | 4.5 | J57c | ATOMIC |
| B2 | #14 bake chunk b | 337–672 | 0 | 4.5 | B1 | ATOMIC |
| B3 | #17 bake | 2220–2346 | 0 | 4.5 | B5 | ATOMIC |
| B4 | Dashed axes → world rods through O along g.AX (J65 code) | 1–672 | J65 | 1 | J65 | ATOMIC |
| B5 | 12 homes + House mean → world layout (J65 code), then #17 refit | ~1900–2346 | J65 | 1 | J65 | ATOMIC |
| B6 | House + fleet arrowheads: world direction | arrow spans | 4 | 1 | — | ATOMIC |
| B7 | Points → world radius | point spans | 3 | 1 | — | ATOMIC |
| B8 | Fleet vessel models → world | models span | 5 | 1 | — | ATOMIC |
| B9 | Labels → world anchors, face camera | label spans | 4 | 1 | B6 | ATOMIC |
| B10 | Traces/leaders/pointer → world curves | spans | 4 | 1 | B9 | ATOMIC |
| B11 | Speed drum | — | — | — | **Hadi's call** | held |
| RU6 | Render + splice touched windows (1–672, ~1900–2346, plus measured spans of B6–B10); whole unit is only 134 s, so one render at the end is cheaper than windows | windows | 0 | ≤3 | B1–B10 + J60 | ATOMIC |

### Units 3 and 4 (videos v5 / v4c stay; only objective fixes)
| ID | One aspect | Frames | Edit | Slot | Deps | Type |
|---|---|---|---|---|---|---|
| C1 | U3 map: remove `radial()` compensation, true data XY | maproom span (measure from .blend, step 1) | 4 | render ≈ span×1.3 s; split ≤5 min windows | — | ATOMIC (render may be 2–3 windows) |
| C2 | U4 patrol cutter/purpose examples: true map XY, no `placed()` | purpose span | 4 | windows | — | ATOMIC |
| C3 | U4 speedboat word lanes: fixed world clearance path | lane span | 4 | window | — | ATOMIC |
| C4 | U3/U4 photo prints, arrow sizing | — | — | — | **Hadi's call** | held |

### Assembly and review (no Blender slot)
J03 mix after the A/B/C choice (10, ffmpeg), J60 runs per window (headless read, ≤1 min slot each, counted above), J06/J09 review per unit, J12 assemble (10), J13 review joined (15), J24 deliver.

## LONG jobs (with reason)
- **None in the edit layer.** Every slot job above is ≤5 min.
- **Grid bake rate itself (2.11 s/computed frame) is the one measured long pole:** it can't be split below one frame. J33 found it scans 11,267 scene objects twice per frame for label/head mask rectangles. **Proposed K1 (build, code-only, 15 min, parallel):** cache the per-frame rects once for all specs and skip zero-alpha objects. Prove it with J42's equivalence check on 64 frames (slot 3 min). If it halves the rate, every G/B bake drops to ~2 min.
- **J12/J13 joined-film assembly + review (10 + 15):** whole-film by definition (Hadi watches it joined); not a fix.

## Critical path (one slot, 2 threads, from 15:30)
| Slot block | Minutes | Ends ≈ |
|---|---|---|
| J21 A/B/C (running) | to ~15:45 | 15:45 |
| U5 look-back proof: A00 5, G5 1, G6 4.5, G7 4.5, rekeys A01/A03/A04/A06/A07 5, J60 1, R6 3 | 24 | **16:10 proof to Hadi** |
| U6: B1 4.5, B2 4.5, B4/B5 2, B3 4.5, B6–B10 5, J60 1, RU6 3 | 25 | 16:35 |
| U5 rest: A02 1, A08 1, G1–G4 ~29, J60 2, R1–R5 ~20 | 53 | 17:30 |
| U3/U4 objective fixes C1–C3: edits 3, render windows ~15 | 18 | 17:50 |
| J12 assemble + J13 review (no slot; reviews run per window in parallel all along) | 25 | **~18:15 joined film** |

**With K1 halving the bake: ≈ 17:50.** The A/B/C line (J03, 10 min, no slot) must land before J12; if Hadi picks by ~17:45, nothing waits. Held items (photos, arrow sizing, drum: Hadi's calls) are not in this time. Each adds ≤5 min edit + its render window once he decides.

## Proposed jobs.json rows (Ravi to add; one per row above)
```json
[
 {"id":"A00","type":"build","task":"U5 v7 base via u5_timemap on v6","est_min":5,"slot":true,"depends_on":["J64"]},
 {"id":"A01","type":"build","task":"U5 hearth spheres world (atomic/a01_u5_hearth_world.py)","est_min":3,"slot":true,"depends_on":["A00"]},
 {"id":"A03","type":"build","task":"U5 joint lights world","est_min":4,"depends_on":["A02"]},
 {"id":"A04","type":"build","task":"U5 vector heads world direction","est_min":5,"depends_on":["A00"]},
 {"id":"A06","type":"build","task":"U5 tags world anchors","est_min":5,"depends_on":["A04"]},
 {"id":"A07","type":"build","task":"U5 leaders world rods","est_min":4,"depends_on":["A06"]},
 {"id":"G5","type":"build","task":"U5 look-back camera keys","est_min":2,"depends_on":["A00"]},
 {"id":"G6","type":"build","task":"U5 bake C3 2972-3123","est_min":5,"depends_on":["G5"]},
 {"id":"G7","type":"build","task":"U5 bake landed 3075-3236","est_min":5,"depends_on":["G5"]},
 {"id":"R6","type":"build","task":"U5 render+splice 2972-3236 (= J58 proof)","est_min":4,"depends_on":["G6","G7","A01","A03","A04","A06","A07","J60"]},
 {"id":"B1","type":"build","task":"U6 #14 bake 1-336","est_min":5},{"id":"B2","type":"build","task":"U6 #14 bake 337-672","est_min":5,"depends_on":["B1"]},
 {"id":"B3","type":"build","task":"U6 #17 bake 2220-2346","est_min":5,"depends_on":["B5"]},
 {"id":"K1","type":"build","task":"Kit fast-bake rect cache; prove with J42 check","est_min":15,"slot_min":3}
]
```
(The A02, A05, A08, A09, G1–G4, R1–R5, B4–B11, RU6 and C1–C4 rows follow the same shape, from the tables.)

## Caveats
- Blender open/save time per atomic job is rate-derived (0.5–1 min), not timed this run: the slot was busy. The first A-job run measures it. If open is >1 min, chain 2–3 same-window edits in one Blender session, each still timed and asserted separately.
- The visible frame spans of the A/B screen-pinned groups are read from the .blend at the start of each job (step 1, <1 min). Those listed as "spans" are not measured yet.
- The ray-anchor method needs a moving camera over the object's span. Static-camera spans take the anchor from the scene code (the script stops with a message rather than guessing).
- J40 is held behind J65 and bundles B1–B3. When J65 lands, replace J40 with B1/B2 (start now, since they don't depend on J65 pins) and B3 (after B5). B1/B2 can take the slot right after J21 if the U5 proof chain isn't ready yet.

## Render rule (Hadi 15:31)
Render a window only after every edit/bake in it has landed AND J60 PASS on the saved .blend. One render per window covering all its edits; unchanged frames reused by stream copy. R1–R6/RU6 already depend on all edits in their window + J60. C1 exit change (A14) and B pulse (A11) land before G1/G3; no window renders twice.
