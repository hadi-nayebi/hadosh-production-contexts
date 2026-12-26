# Unit 3 chunk C1 (frames 1–842, B021–B024): what it needs, what it truly waits on
KIT-CHUNK-SCOPED-BUILD, Dec 25 2026 ~21:15 EST. Source: evaluated v6 dump presence×scale (work/chunk-build/drawn-spans-v6.json),
`dryrun_build.py work/chunk-build/spec-probe --range 1-842` (probe = live spec + reviewed camera fill + label_rescale `{}` + schema trims).

## Drawn in C1 (must be complete)
- Grid: `Grid • size and history` 1+, `Grid • divisions`, Size/History divisions 98+, Size axis/Major axis 99+, History axis/Major axis.001 108+, Origin + Porcelain pin.032/.033 131+
- History rods: Earlier (Wash, Read history, Arrowhead, History cue) 450–572; Recent (.001s) 572–658
- Labels: Tag SIZE 114+, EARLIER 452+, RECENT 566+, GALLEON 203+, yacht 668+
- Leader: **`Leader | galleon` 203–2469** (only leader in C1)
- Props: B022 Pin galleon 126–194, Pin galleon.002 196+, Pin yacht.002 662+; fade group f126–146 (B021 paper / Canoe Cut board)
- Camera moves 84–169
## Never drawn in C1 (skipped + declared by --range 1-842)
12 map arrows (first f1376), boats_map.boats, overlap_episodes (Q4), camera reframe_for_map_true_xy, leaders Copper line / houseboat / carrack threads (2541+), map pins 2478+, B033 photo 2949+.

## C1 waits on (in-range gaps the dry run shows today)
| # | Gap (in range) | Owner today |
|---|---|---|
| 1 | camera.rig.* 13 TODO rows → merge reviewed spec-camera-fill.json | U3-SPEC-MERGE |
| 2 | **camera fill fails sparse_keys: "key x gap <= 0.01 … scale the domain" (key 1, 0.0 vs 0.00052)** | NONE — new job (U3-CAM-RIG fix) |
| 3 | assets.label_rescale TODO (labels drawn from f114) | U3-SPEC-MERGE (census in U3-ASSETS) |
| 4 | **render.markers are 3-tuples [name,frame,None]; builder takes [name,frame]** | NONE — spec fill or kit |
| 5 | **sets.groups.rigid_movers is [] ; builder wants {}** | NONE — spec fill |
| 6 | **anim channels on 42 objects not in any library (incl. C1: Read history, Read history.001, Grid • divisions) → "no single editable object"** | NONE — these are arrow-layer-built objects; anim/hide must not target them, or arrow layer must run before L4 |
| 7 | **104 hide rows on non-library objects (C1: Arrowheads, history cues/divisions, Size divisions, Major axes, Porcelain pin.032/.033, Leader galleon…)** | same as 6 |
| 8 | look owners on excluded arrow materials (28 rows; cascade-likely) | U3-SPEC-MERGE (drop) |
| 9 | **fades f126–146: `Canoe | Cut board` not editable (u3_props:B021 paper group plain-linked, not animated)** | NONE — U3-SPEC-FILL-2 or U3-ASSETS follow-up |
| 10 | galleon leader anchors (dead-era pins, scale 1e-5) + fade handles | U3-SPEC-FILL-2 |
| 11 | arrow layer: grid, history rods, galleon leader built by kit | REV-KIT-BUILD-ARROWS-GRID-2, KIT-WIRE-ARROW-LAYER, KIT-DRYRUN-SCANNER-ARROWS |
| 12 | film CI fresh (kit changed by this job too) | CI run after edits settle |
| 13 | Unit 3 audio for 1–842 | audio job |

**C1 does NOT wait on:** U3-BOATS-MAP / REV-U3-BOATS-MAP, overlap Q4 (Hadi), photo B033 re-expose, map-arrow materials, map labels.
Rule suggested: every merge/fill is code-done only when `dryrun_build.py <spec> --range 1-842` passes.
