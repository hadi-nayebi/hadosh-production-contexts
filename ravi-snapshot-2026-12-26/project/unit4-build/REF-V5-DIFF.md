# U4-REF-V5-DIFF — v3 (what GEN was built from) vs v5-C5 (what Hadi watched), every frame

Job U4-REF-V5-DIFF, Dec 26, 2026. Data: `ref-v5-diff.json` (groups + measured families), requirements for U4-SPEC-MERGE: `ref-v5-requirements.json`.

## What was compared
- **A (accepted):** `unit4-build/dump/` v3 — Picture-04-Ravi-v3.blend (sha e6ecc3aa…4901).
- **B (watched):** `unit4-build/dump-v5/` v5 — Picture-04-Ravi-v5-C5.blend (sha 2e3ab724…26f2, unchanged before/after), the scene `render-v5/ru4_render.sh` rendered into Unit-04-Ravi-v5.mp4. Same tool and options as v3: `unit1-build/gen_proof_dump.py -- unit4-build/dump-v5 v5 --look auto`, depsgraph-evaluated, 1962 frames, 1516 keys, 1016 channels, one Blender session under blender.lock, GRID_EDGE_FADE=1 set as in the render (917.7 s; log `work/u4-ref-v5-diff/dump-v5.log`). The first attempt died at about f769 when the VM restarted at 19:48 UTC; the blend was unchanged, and the full rerun passed.
- **Diff:** `work/u4-ref-v5-diff/diff_dumps.py`. It matches keys and channels by name and checks every frame for translation (>1e-3 u), basis (>1e-3), colour (>1e-3), presence and channels (>1e-4). Self-test v3 vs v3 = 0 differences. Hostile probes: a missing label and a frame-count mismatch both refuse (`hostile.log`).

## Result (diff.log)
1516 keys in common, 0 only in one file. 185 keys differ, 184 of them on drawn frames, in 48 families. 60 channels differ. Camera: identical (max 0). Every family is classified (0 unclassified).

| Group | What changed v3 → v5 | Class | By |
|---|---|---|---|
| G1 | 12 shared boats rotated to the Unit 3 story angles (radial() removed). Pins, drops, leaders, focus rings, coordinates readout and lifted models moved with them (up to 0.11855 u). Arrow world sizing is included here. | CARRIED | boats-u3-continuity, map-true-xy, arrow-world-size. Measured: v5 angle - spec = +0.0000 deg for all 12. Length +0.07200 u is constant on all 12, including the 7 boats v5 never moved, so it is a measurement convention. |
| G2 | Cutter arrow to true map XY: -62.5128 → -60.5202 deg | **MUST-CARRY REFV5-1** | spec cutter row is still the v3 radial() value |
| G3 | Cutter model and patrol rig moved onto the cutter pin (f985–1040; thread f1019–1281) | DROPPED | U4-G11-PATROL (clearance search) + RD-C2C3; Hadi screenshot #10 (taken on this v5) rejected it |
| G4 | Grid fades out f504–548, then no grid until f1801 (~42 s) | DROPPED | EX-2, OG-7; Hadi screenshots #8, #9 ("44 s with no grid"), #12 |
| G5 | Steady grid contrast (glow held at 0.6514; v3 drops to 0.1878 by f540) | CARRIED | OG-5 (kit glow constant), OG-4 |
| G6 | GRID_EDGE_FADE: a screen-space alpha ramp inside the tabletop C++ rasterizer (`opening/fast/raster.cpp` 204–208). Not scene data, so it cannot show in any dump. | CARRIED | OG-6 (world grid sized to dissolve inside the frame, kit shader fade, margin proved per chunk) + RS-0 (Cycles) |
| G7 | B040 print becomes a world object: was a camera child at 4.367 u; now fixed at (-4.477, 5.294, 3.043), scale 2.967, with the same on-screen box | CARRIED + **MUST-CARRY REFV5-3** | print-world, but PS-2/layout still camera-parent the print |
| G8 | B040 photo re-exposed at f697 (image, not in the dump) | CARRIED | IMG |
| G9 | Speedboat word snap at f14–17 (0.0609 u/frame for 4 frames) eased in v5 | **MUST-CARRY REFV5-2** | anim.json still carries the v3 keys (fix null) |
| G10 | Speedboat/houseboat word lanes on world paths (up to 0.0617 u) | CARRIED | CC-1, CC-2, TC-3, NE-2/RD-J28 |
| G11 | B048 \| Interior differs only on frames where it is not render-present | no visible difference | — |
| G12 | Camera | identical | — |

## MUST-CARRY requirements (for U4-SPEC-MERGE; full rows in ref-v5-requirements.json)
1. **REFV5-1 cutter true map XY.** spec/boats_map.json cutter row → angle_deg -60.5202, length 0.709 (on the same convention as the other 12 rows; equal to houseboat/speedboat). Derive it from dump-v5 with `boats_map_u4.measure` (`work/u4-ref-v5-diff/boats_v5.py`). Cutter-attached props follow by the same rotation about the hub. Known-bad: v3 -62.5128.
2. **REFV5-2 no speedboat word snap.** Replace the v3 Word | speedboat location keys f1–60 with the CC-1 kit route. Pass (rule from U4-REF-V5-DIFF-2; the earlier "2× both neighbours" rule passed v3 and is withdrawn): on the built GEN dump, Word | speedboat (+ Rim/Glaze) world translation over f13–60 has max per-frame second difference |p[f+1] − 2p[f] + p[f−1]| ≤ 0.02 u/frame² (this also bounds the step-size change |step[f] − step[f−1]|). Command, from PROJ: `python3 work/u4-ref-v5-diff-2/refv5_2_check.py --dump <GEN dump dir> --label <label> --json <out.json>` (exit 0 PASS, 1 FAIL, 2 input error). Known-bad v3 FAILS (0.0631 at f17; step change 0.0609 at f14, rest → 0.0609 u/frame). Watched v5 PASSES (0.0075 at f48; step change 0.0054 at f50). 0.02 allows the CC-1 sparse-eased launch from rest (Blender AUTO_CLAMPED bezier ≈ 6·D/N²; 1.1 u in one 20-frame segment = 0.0149, selftest). Logs: work/u4-ref-v5-diff-2/v3.log, v5.log, selftest.log.
3. **REFV5-3 print is world, not camera.** Take B040 | Photograph (and its 3 Photo children) out of the PS-2 camera_parent list and layout's camera parent. The print sits at a fixed world spot with the same on-screen box at the hold (camera holds f96–1843). Viewfinder corners, flash and shutter stay camera-relative.

## Limits
- Audio is not compared. v5 uses the v4c audio, and GEN audio comes from the AU decision.
- G6 and G8 are not visible in the dump. Their classes rest on the render script, raster.cpp and the expose log.
- Requirements are written here and in `ref-v5-requirements.json`. `gen-inputs-decisions.json` is not edited, because `apply_c1_decisions_u4.py` consumes it; the addendum at the end of GEN-INPUTS-DECISIONS.md points here.
