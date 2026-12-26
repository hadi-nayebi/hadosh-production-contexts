# Section Zero production kit

This is one set of code that every unit uses, so no unit invents its own way of doing the same thing. It covers Hadi's rules as of Dec 23, 2026. Video-agnostic choices are the same across the whole film. Environment choices are the same within one environment. Exits are chosen per asset and checked against what's nearby (see `~/workspace/custom-skills/section_zero_standards/SKILL.md`).

These are plain Python modules for Blender 4.3.2. To use them from a unit's apply script:

```python
import sys, os
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
import motion, exits, origins, timing, render_preset, style, qa, labels
```

Nothing in a locked unit has been refactored. The kit applies to new work and to any unit being upgraded.

## Modules

| File | What it does, in plain language |
|---|---|
| `motion.py` | Hadi's motion rules, all in one place. **Flight:** a true thrown arc (steady sideways speed, real gravity, lands on the word frame, 16 frames). **One rise rule:** the apex sits at least 80 px above the launch point on screen, whatever the camera angle. The "up" direction is passed in, so Unit 1's side camera and Unit 2's overhead camera use the same rule. **Grow from a dot:** starts at 3% and reaches full size exactly at the apex, never above 100%. **Landing:** Unit 1's three shrinking bounces, measured from Unit 1 FINAL. Unit 2 v1 already imports this file. It's owned by the Unit 2 coordinator, so the kit leaves it unchanged. `test_unit1_regression.py` proves it reproduces Unit 1 FINAL exactly. |
| `origins.py` | **Sensible physical origins.** Every flight must name the thing it comes out of (book, CRT, printed number). It records Unit 1 and Unit 2's measured launch points as precedent. `require_origin()` refuses an origin that is "from nowhere". |
| `exits.py` | **Exits are chosen per asset; there is no default.** `ExitPlan.add()` takes the asset, its type, the unit, the film frame, the exit kind (shrink, dissolve or return to origin) and a written reason, and refuses an exit with no reason. `neighbourhood_check()` flags the same type of asset leaving in different ways within a few seconds. Because it uses film frames, the check also works across a unit join. There are Blender helpers for each kind: shrink is Unit 1's 14-frame slow-fast-slow, dissolve is Unit 2's alpha fade, and return flies back on the shared arc. |
| `timing.py` | **The researched pause table:** clause 0.25–0.40 s, sentence 0.70–0.95 s, idea or section 1.1–1.5 s, rhetorical question about 1.6 s. Sources are in `unit1-ravi-v4/pause-research.md`. It has one remap function, and the same pause list moves the picture keyframes and the voice takes, so they always stay together. |
| `audio.py` | **Unit sound.** The music is one untouched run of the score, and only the volume ever changes. If a unit ends partway through the score, there's a 10 ms fade at that point, and the log records where the next unit should continue. Voice takes are placed whole. Optional `gain_env` (volume-only envelope, linear points, sample or frame units) and `effects` (whole wavs at sample offsets, mix only, never in the bed); `verify_music_run(..., gain_env=)` proves bed = score × gain × envelope to 1 LSB. For Units 7–14 (no Cut 16 curve to inherit) `author_envelope(voice, pauses=, orig_frames=, prev_env=/start_db=, fade_s=)` authors the ducking curve from voice activity at Units 3–6 levels (−24.84 dB under voice, −18.84 dB in gaps ≥1 s) with the ramp profile measured from the shipped Units 3–5 envelopes (+10 dB/s rise, ~150 dB/s fall pre-rolled to the voice return), pause-map remap, 0.00 dB seamless-join carry-over, and an authored raised-cosine fade to exact silence on the last sample (Unit 14). Proof vs shipped Unit 5: `clean-music/author_envelope_proof.py` → `clean-music/logs/author_envelope_u5.json`. Audio self-test: `audioenv/bin/python3 kit/audio.py`. It also includes a sample-exact music continuity proof, loudness (target −14.5 LUFS, true peak ≤ −1 dBTP) and click detection. |
| `render_preset.py` | **One render look:** Cycles CPU, 3 samples, Standard view, filter 1.15, 1280×720 at 30 fps, no motion blur, no depth of field, at most 2 threads. `check()` reports any scene that drifts from this. It also sets the **fast tray path rule**: the fast method is allowed only when the camera holds still, only tray objects move, and `look_match()` passes. `look_match()` compares one frame rendered both ways by pixel difference. |
| `style.py` | **Shared style values:** the palette (taken from the project's `motifs.py`), one font per kind of label as actually used (axis titles and boat tags: Oswald capitals; word labels: Lora Bold lowercase; readouts: DM Mono; Unit 1 titles: Fraunces/Oswald — corrected Dec 23, 2026, DM Mono is the readout font, not the tag font), phone legibility minimums (24 px text, 3:1 contrast for large text), and the safe areas. |
| `labels.py` | **Label builders** (Dec 23, 2026, pre-Unit-7): boat tag in both open styles (Unit 3 Oswald capital tablet, Unit 2 Lora lowercase plaque), axis title, direction word (smaller/larger), DM Mono readout, word card — exact geometry/colours/fonts measured from Units 1–5, sized by `cap_px` (measured glyph cap height; 16 today, 24 in Hadi's test) with `px_per_unit` for the shot. Leader lines fade in over the tag's 8 grow frames (Unit 5) or grow (Unit 3), never pop on. `fly_in()` is Hadi's entrance from a named origin via `motion` (arc, 3% dot, land on the word, three bounces). Proof: `selftest_labels.py` renders every kind at 16 and 24 px and measures cap height in the render (16/17/16 px and 24/25/24 px). |
| `workshop_set.blend` | **The workshop as one linked set** (Dec 23, 2026, pre-Unit-7): room, bench, dictionary, CRT, tray, shared sun, and the LANGUAGE MODELS sign as real geometry at rest scale. Unit scenes **link** the `Workshop set` collection and add their own camera; sun/sign/materials are never overridden. See `WORKSHOP_SET.md`; rebuild with `build_workshop_set.py`, prove with `check_set.py` (linked render matches the Unit 3 source workshop exactly). |
| `origin_grid.py` | **The local-origin grid** (Hadi Dec 23; grammar Dec 24). A grid belongs to an origin and shows only in that origin's space. Shared look is fixed in the kit (fading XY grid + Z axis, line style, pulse look, dissolve inside frame, constant contrast via `cap='event'`); everything else is a per-grid `Spec` input (origin role, appear/leave, pulses list, open/exit lengths, size, axes) with defaults only — no forced hold or length. Two adapters: `bake_objects` (keyed objects in a .blend) and `stage_draw` (per-frame authoring). Usage: `ORIGIN_GRID.md`; self-test `selftest_origin_grid.py`. |
| `qa.py` | **One QA checklist for every unit:** spelling, sync within ±1 frame, contrast, text size, safe areas, black, frozen and flicker frames, loudness, clicks, music continuity, handoff to the next unit, exit neighbourhood, and environment look match. Each check returns pass, fail or flag with evidence, and `report()` writes it as a Markdown table. |
| `encode.py` | **One delivery encode:** libx264 CRF 15, yuv420p, AAC 256 kb/s at 48 kHz, `+faststart`, at most 2 threads. |
| `selftest.py` | Tests on an empty scene, with no rendering. Run `blender -b --factory-startup -t 1 --python-exit-code 1 -P kit/selftest.py`. |

## Where it came from (reused, not rewritten)
- The arc, grow and bounce code comes from `motion.py`, which was built from Unit 1 `apply_v5.py` `ballistic()`/`grow_along_arc()` and is used by Unit 2 `apply_u2v1.py`.
- The shrink exit is Unit 1's own (14 frames, auto-clamped Bézier). The dissolve uses Unit 2's `dissolves` and alpha mechanism (`opening/dissolve.py`).
- The pause remap generalises Unit 1's `pauses()` and Unit 2's `remap()`. The audio builder generalises `build_audio_final.py` and `build_audio_u2v1.py`.
- The render preset is `workshop/studio.py`. The encode settings are from Unit 1 `assemble_v5.py`.

## Still to do (future pass)
- Nothing blocking Unit 7: label builders (`labels.py`) and the linked workshop set
  (`workshop_set.blend` + `check_set.py`) landed Dec 23, 2026. Open Hadi calls that
  touch them: boat-name style (Oswald vs Lora) and label size (16 vs 24 px) — both
  builders support either, so his pick is a parameter, not a rebuild.

## arrows.py: film-wide arrow standard (Hadi, Dec 23, 2026 14:26)
- New arrows: `arrow_2d` builds a flat shaft and head. `arrow_3d` builds a round tube with a cone; it is built as Vector/Length/Head like Units 3/4, so `draw_on()` grows it from a dot. `arrow_3d_curve` builds a curved tube with a tangent cone.
- Upgrade in place, keeping keys, parents and materials:
  - `upgrade_rodcone_head`: K1, the plane.cone heads of Units 3/4.
  - `upgrade_flat_head`: 2D flat heads.
  - `head_to_cone`: flat heads in 3D scenes (Unit 4 B045/B047).
  - `upgrade_curve_arrow`: the Unit 1 curl.
  - `upgrade_baked_arrow` + `group_ref_depth` + `CameraTrack`: Units 5/6 per-frame baked rays and bend arcs.
- Driver for whole units: `arrows-and-gaps/tools/apply_arrows.py -- tray|baked <out.blend>`. Self-test: `selftest_arrows.py`. Principle and reasons: section_zero_standards skill, Arrows.

## arrow_pair.py: the only arrow gate/builder entry point (KIT-MERGE-STAGING, Dec 25, 2026)
Merged from `unit3-build/kit-staging/` after review right way through U3-KIT-STAGING-9: `arrow_seat.py` (head built once from the standard, seated by geometry, declared overlap), `world_sizing.py` (fixed world size, readability measured never forced), `leader_rig.py`, and `arrow_pair.py` (one source per arrow: the spec entry binds shaft_d/length/overlap + surface_z/clearance, measured heads tied to the spec's expected head).
- **Gate and builder call `arrow_pair.check_unit_arrows(specs, seat_recs, world_recs)` only.** `arrow_seat.check_arrow`/`check_arrows` and `world_sizing.check_world_sizing` are never called directly outside the kit tests; `kit/test_staging_imports.py` (CI check `staging-imports`, report tier) AST-scans every project .py and reports any direct reference in any plain alias shape. The arrow logic itself is tested by `kit/test_arrow_logic.py` (CI check `arrow-logic`, film tier: blocks Blender admission).

## eval_state.py (RENDER-STATE-EVAL, Dec 24, 2026)
One shared reader of the EVALUATED scene for the gate and for every render route's frame reuse.
`frame_signature(scene, f)` = hash after `Scene.frame_set(f)` of evaluated matrix_world / hide_render / colour of
every object, camera lens/shift/clip/DOF, light energy, geometry of Geometry-Nodes or object-reading modifiers,
depsgraph instance matrices (linked collection instances), and the FINAL value of every animated or driven property
(path_resolve on the evaluated ID: materials, node trees, world, custom props like grid_alpha). Unresolvable = unique
frame, never a false reuse. Method: Blender 4.3 API, bpy.types.Depsgraph ("Evaluated ID example"), Scene.frame_set,
Depsgraph.object_instances. Test: `blender -b --factory-startup --python kit/selftest_eval_state.py`.
Routes patched (originals kept as *.pre-rse): unit2-ravi-v1, unit3-ravi-v3, unit4-ravi-v2 work/project
{opening/film.py, opening/workshop/render.py, unit-01/render.py}, render-s1-u2/film_png.py.

- `sparse_keys.py`: **Sparse exact keys (KIT-ARC-KEYS, Dec 25 2026).** Turns any per-frame bake of the motion grammar (arc, rebounds, grow) into the minimal Bezier keys that reproduce it: one key per polynomial piece (launch, contacts, grow apex), Free handles at 1/3 of the segment with the exact slope (a parabola is exactly one cubic Bezier segment). `decimate_baked()` (Graph Editor Decimate done exactly, verified every frame), `drop_redundant_holds()`, analytic `arc_keys_1d()` / `grow_keys()` for new builds, a pure-Python emulation of Blender's F-curve evaluation (`eval_fcurve`, float32, `recalc_handles` for auto handles: matches 2148 of FIX1's 2268 used auto handles exactly, and every handle of the Unit 1 labels), and Blender-side `write_fcurve()` / `apply_spec_channels()`. Self-test: `python3 kit/selftest_sparse_keys.py`.

## Retired staging copies (KIT-RETIRE-NONIMPORTABLE, Dec 25, 2026)
Every `.py` under `unit3-build/kit-staging/` (the six `retired/` copies and the `probe_rev*` probes) is renamed `*.py.retired`, with original path, new path and sha256 in `unit3-build/kit-staging/RETIRED-MANIFEST.json`; `__pycache__` removed. No `.py` and no bytecode remain there, so no import spelling (sys.path edits, importlib specs, runpy, loaders) can load them: the bad state is removed structurally. The staging-import scanner (`kit/test_staging_imports.py`, split from the former `test_staging.py`, now `test_staging.py.retired`) is therefore report-only (structural change 3); `kit/` is the one home for these modules.
