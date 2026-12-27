# U5-ARROW-3D-2: Unit 5 tip-arrow tails follow the v7 slide (redo of U5-ARROW-3D)

Status: code-done 2026-12-26 ~17:17 EST, worker c5e7a60b. Review: REV-U5-ARROW-3D-2 (scheduled).
Fixes REV-U5-ARROW-3D (work/rev-u5-arrow-3d/README.md) MUST-FIX 1 and MUST-FIX 2. Nothing else changed.

## What changed
1. `unit5-build/extract_spec_u5.py`
   - Tail spans no longer come from the grid windows (`F4_WIN`, old line ~426). MF2 cause removed.
   - New `tail_track(b)`: reads the measured v7 tail (`Shaft | <boat>` origin, F1 rotation) on the GEN timeline.
     The slide is the one continuous run that carries the tail off O: it starts the frame after the tail was last
     on its start rest (≤0.1 mm) before it first goes 1 cm off. Measured on all 13 boats: **slide GEN 896–1041,
     tail at its end rest from 1042** (v7 pause at 992 kept).
   - F3 moved FAR (equal-angle d4) so v7's slide ends 0.853 u away from F3 FAR. GEN keeps **v7's timing exactly**
     (fraction of path travelled on every frame) along the straight O → F3 FAR line. v7's path is near straight
     (chord/path 0.966). Sparse refit (`refit`, location tol 2e-5); end keys pinned to the 9-dp hubs.
   - arrows.json per boat: `hub_spans [[1,895,local],[1042,3380,distant]]` + `tail_slides [{first 896, last 1041, keys x/y/z}]`.
     Tails stay distant to the end (no return to local at 1815 or 3116).
   - New `--only-arrows` mode: rewrites spec/arrows.json only and refuses if the recomputed tip tracks, runs,
     shaft_d or material differ from the live file. camera.json, anim.json and every other spec file are untouched.
2. `kit/arrow_layer.py`
   - New item key `tail_slides` (`first`, `last`, `keys`). Spans and slides must tile the life contiguously.
     No back-to-back slides. No slide at life start or end. Slide end keys sit exactly on the neighbouring span hubs
     at first-1 / last+1. Keys stay inside the window. Unknown keys and NaN are refused.
   - **Refusal by name:** a hub change between two drawn frames with no slide →
     `tail hub changes … between drawn frames 929 and 930 with no declared tail_slides entry (the tail would jump 1.023 u in one frame …)`.
     A hub change across hidden frames is still allowed (CONSTANT location key there, LINEAR elsewhere).
   - `tail_at`/`hub_at` follow the slide. Anim keys subdivide until tail and tip are within TIP_TOL.

## Evidence (all logs in this folder)
| Check | Result |
|---|---|
| `extract.log` (cpulock) | rc 0; per boat v7 max step 0.010776, built max step 0.01041 |
| camera.json | byte-equal to `before/camera.json` (sha 84896640…) after the extractor run |
| `probe.log` (`probe_slide.py`) | **91/91 PASS**: 13 tails on O before, FAR after, plan step ≤0.01188 on every drawn frame, anim keys reproduce tail + tip ≤TIP_TOL, 12 known-bads refused by name |
| `blender_continuity_NEW.log` + `blender_continuity_judged.log` | canoe, cutter, houseboat, longship, **every frame 1–3380** in Blender: tail err ≤4.8e-5, tip err ≤5.0e-5, 0 hide faults, max tail step 0.01044 (bound 0.01188), max length ratio 0.084 (bound 0.127) → **PASS** |
| `blender_continuity_OLD.log` (known-bad, U5-ARROW-3D kit + arrows.json on temp copies) | tail jumps **1.0230 u at f930** on all 4 boats; length ×23–37 at f930/f2296 → **FAIL** as required |
| `dryrun.log` | `kit/dryrun_build.py unit5-build/spec` rc 0, all layers ok |
| `test_arrow_layer.log` | 178/178 PASS |
| `probe_multi.log` | 69/69 PASS |
| `compare.log` | frozen Units 1–4 (u1-full, u2-full, u3-full, u3-c1, u4-full): **IDENTICAL** |

Frozen comparison method: two temp kit copies (`/tmp/u5a3d2-kA`, `-kB`) built back to back. kB is the live kit;
kA is the live kit with my arrow_layer hunks reverted and the sibling hunk (grid-only `verify_looks`) kept
(`before/arrow_layer.sibling-merged.py`), so the only difference is this change. `equiv_kit.py` is
`work/kit-multi-hub/equiv.py` with an `EQUIV_KIT` path switch.

## Bound note (the honest part)
- My first Blender run used a made-up 5% length-ratio bound. NEW "failed" it at 6–8%. I measured v7 itself
  (`v7_length_ratio.py/.log`): v7 changes length up to 11.6% in one frame here (canoe GEN 915), because the tail
  moves toward a short arrow's tip. The bound is now v7's own max +10% (0.127), the same rule as the step bound.
  The NEW numbers come from the same Blender run, re-judged in `blender_continuity_judged.log` (not re-run, to
  keep the Blender slot free for the as-is loop). Per boat, cutter is 0.084 vs its own v7 0.074. That is still far
  below the bound and far from a jump (OLD: ×37).

## Limits
- v7's ~5 mm tail bob during the arrows' fade-up (GEN ~302–895, 12 boats, returns to O) is not reproduced; the tail
  sits on Hub | local. Named in `TAIL_NOISE` in the extractor.
- Slide path is the straight O → F3 FAR line with v7's timing, not v7's slightly curved path (v7 ended on its own
  FAR, which F3 moved).
- Arcs/dashes untouched (owner U5-ARCS-DASHES). `work/u5-arrow-3d/probe_tip.py` (old 4-tuple anim keys) is
  superseded by `probe_slide.py`.

## Commands
```
render-slot/cpulock --job U5-ARROW-3D-2 -- nice -n 15 python3 unit5-build/extract_spec_u5.py --only-arrows
render-slot/cpulock --job U5-ARROW-3D-2 -- nice -n 15 python3 work/u5-arrow-3d-2/probe_slide.py
flock render-slot/blender.lock blender -b --factory-startup -t 2 --python work/u5-arrow-3d-2/blender_continuity.py -- NEW|OLD
python3 work/u5-arrow-3d-2/v7_length_ratio.py
render-slot/cpulock ... python3 kit/dryrun_build.py unit5-build/spec ; kit/test_arrow_layer.py ; work/kit-multi-hub/probe_multi.py
EQUIV_KIT=/tmp/u5a3d2-kA|kB python3 work/u5-arrow-3d-2/equiv_kit.py OUT ; python3 work/kit-multi-hub/compare.py A B
```
Backups: `before/` (arrow_layer.py, extract_spec_u5.py, arrows.json, camera.json).
