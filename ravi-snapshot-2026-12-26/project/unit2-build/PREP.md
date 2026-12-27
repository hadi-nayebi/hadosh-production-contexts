# Unit 2 rebuild prep (INV-U2-PREP, Dec 25, 2026 ~01:50 EST)

Research only; no Blender run (Unit 1 full render holds the lock until ~04:25).
Goal: rebuild Unit 2 the Unit 1 way — declarative spec layers + kit/build_unit.py,
library assets linked, checks proven on the reference before any Blender session.

## Source files (measured Dec 25, 2026)

| File | Size | SHA-256 (first 16) | Role |
|---|---|---|---|
| unit2-ravi-v1/work/project/opening/Picture-02-FIX1.blend | 1,208,972 | c4b010e9f017fc90 | **Current best scene**: FINAL + FA-J22/23/27 (Dec 24). Rebuild reference. |
| unit2-ravi-v1/work/project/opening/Picture-02-FINAL.blend | 1,210,129 | 5fb0ff2d50c10cf3 | Locked scene (Hadi, Dec 23 02:16) incl. canoe/reader fixes. Never write. |
| unit2-final/Unit-02-FINAL.mp4 | 18,386,389 | bb0243107e45c05d | Locked delivery. 2748 frames, 1280x720, 30 fps, 91.6 s (ffprobe). Untagged colour = BT.601; normalize before any tagged join. |
| unit2-ravi-v1/Picture-02-Ravi-v1.blend | 1,209,190 | 32510d0d9b338982 | Pre-lock v1 (canoe blink + reader overshoot still in it). History only. |
| cut16-build/sceneA/Direction-02-FINAL.blend | 67,948,309 | 6bf2b65aca67cdaa | Cut 16 packed copy (= drive/ copy, same hash). Not a source. |
| unit2-ravi-v1/work/audio/u2-v1.wav + u2-v1-music-bed.wav | 26,380,844 ea | — | Shipped mix + music bed (one continuous run). Audio reference. |
| unit2-ravi-v1/work/scene.json, anim.json, anim_by_object.txt | — | — | Existing dumps (Dec 23): objects/anim/pos; beats B009–B019. Stale vs FIX1; re-dump. |

Frames: **1–2748** (91.6 s). Beats B009–B019. Camera `Camera | Wide → Tray`
(same name/rig as Unit 1; push f1–59, then overhead tray).

## Lock state and known defects

- Locked by Hadi Dec 23, 2026 02:16 after two fixes (unit2-final/scripts/fix_u2_final.py):
  canoe-card blink (stale scale keys 1@1108/0@1109) and brass-reader overshoot (x=1.518@2410).
  Lesson: stale keys left behind by a replaced motion — audit leftovers in spec extraction.
- Reopened in new files only (locked file untouched): FA-J22 gold "Right means larger" arrow
  hold (exit +16 f; full size to f1697, hidden f1712; changed frames f1682–1711 only),
  FA-J23 merged Fraunces font, FA-J27 ENGLISH/NUMBERS bevel. All in FIX1, method right,
  **not yet rendered** (RENDER-S1-U2 held). Desk words never on screen in Unit 2
  (projection check f1–2748), so FA-J23/27 are scene-consistency only here.
- GATE-U2 done on edited scene; **GATE-U2-FRESH still scheduled**: fresh evaluated dump with
  fixed reader, remove waiver. The rebuild's gate run supersedes it — fold in, don't duplicate.
- Render route is the divergent one: custom C++ `fast` rasterizer (opening/fast/raster.cpp)
  over Cycles plates (PIPE-UNIFY). RD-U2-NATIVE scheduled: decide native Cycles route.
  Full Cycles at Unit 1's ~7 s/f ≈ 5.3 h for 2748 f — changed-stretch/frame-reuse or a
  measured lean preset is essential; benchmark before committing (Unit 2 unmeasured in CYCLES-LEAN).
- Exits (corrected 02:45, REV-INV-U2-FIX): in v1/FINAL all 7 exit groups are 2-key 14-frame shrinks; only the walnut cover roll (29 objects, at most ~16 frames) still fades. Historical note: Cut 13 groups left by alpha dissolve (297 faded objects carry `dissolves`, each with a `Clear plate` copy = 594 objects; corrected by INV-U2-DRAFT-FIX; second view
  layer + compositor) vs Unit 1 shrink. Per-asset decision in spec, neighbourhood-checked;
  dissolve mechanism must become a kit/spec layer, not per-object baked copies (`Clear plate` dupes).
- Set is a frozen duplicate of Unit 1's workshop (~650 meshes, no library links) — RD-SET-U2
  scheduled. Rebuild links kit/workshop_set.blend instead.

## Shared with Unit 1 (already built, reuse)

- `kit/workshop_set.blend` — linked set incl. LANGUAGE MODELS sign (visible f1–9 of the push),
  tray/sign collections exposed, CRT material inputs exposed. Unit 2 links
  `Workshop set` whole (environment + sign/tray rest instances; neither moves in
  Unit 2, set rest pose = Unit 1 f1356 = Unit 2 f1) — RD-SET-U2, unit2-build/SET-LINK.md.
- `kit/assets/dictionary.blend` — dictionary is closed in Unit 2; cards fly from its page edge.
  Link it; key presence Constant hide_render on overrides (asset_place.key_presence).
- `kit/assets/desk_words.blend` — desk words off-screen all unit; still link for join continuity
  or omit with proof (projection check exists). Decide in spec, prove either way.
- Camera rig: kit/rigs.py camera dolly (rails + Track To), proven 0.0062 px in Unit 1.
- kit/build_unit.py + spec layers (sets/layout/anim/look/render/sound/hide-render),
  kit/check_expect.py + selftest_checks.py (check proven on reference + known-bad first),
  kit/spec_eval.py (rig_subtree, composition_expected, hide_plan), kit/sparse_keys.py,
  kit/ink_dash.py (printed dashes), kit/labels.py (Unit 2 Lora plaque style exists),
  kit/motion.py (arc/grow/bounce — Unit 2 v1 already used it), kit/audio.py, kit/encode.py
  (BT.709 tag/normalize/join), kit/eval_state.py, gate (origin-grid/stability/motion_audit.py).
- Audio: u2-v1.wav/bed are the reference; kit/audio.py must reproduce sample-identical
  (as proven for Unit 1) or the difference is a flagged defect.

## Inventory dump: one admitted Blender session (after Unit 1 render / between chunks)

Reuse unit1-inventory tooling, parameterised for Unit 2:
1. `inv_method/dump_build.py` pattern → dump FIX1: every object (type, parent, collections,
   linked/appended, materials, modifiers, constraints/drivers), every F-curve (keys, handles,
   interpolation), custom props (`dissolves`, `lesson`, `background`), view layers/compositor.
2. `unit1-build/gen_proof_dump.py` pattern → evaluated render state every frame 1–2748
   (instances by source name, matrices, hide_render, colour, camera) with provenance
   eval_mode='depsgraph', not_evaluated=[] — feeds compare + gate (closes GATE-U2-FRESH).
3. Hash FIX1/FINAL before/after; assert unchanged. Session est. 5–10 min wall (2748 f dump).
Then plain Python: inventory rows (item/animation/method), completeness score,
spec extraction (extract_spec.py pattern), round-trip proof vs dump.

## Atomic job list (type, est; all code-first, Blender only where named)

Payoff test (Ravi to Hadi 01:20): Unit 2 must rebuild clearly faster than Unit 1
(~2 h to code-complete) or the machinery gets cut back. Estimates assume kit reuse.

1. INV-U2-DUMP (build, 10 min + 1 Blender session): dump scripts from Unit 1 patterns,
   self-test on Unit 1 dumps first; Ravi admits session on FIX1.
2. INV-U2 (research, 15 min): complete item/animation list + completeness score from dump.
3. REV-INV-U2 (review, 10 min): right/shortcut per row, cited; no unsure.
4. U2-SPEC (build, 15 min): extract spec layers from dump; round-trip PASS every frame
   (223-channel Unit 1 pattern); stale-key audit (canoe/reader lesson).
5. U2-DISSOLVE (build, 15 min): dissolve exits as spec layer (one mechanism, no Clear-plate
   dupes); research professional method first; check proven on reference + known-bad.
6. REV-U2-DISSOLVE (review, 8 min): independent method verdict.
7. U2-ASSETS (build, 10 min): link workshop set + dictionary (+ desk words decision);
   extract Unit-2-only props to kit/assets/u2_props.blend if any (session 1 pattern).
8. U2-GEN-BUILD (build, 10 min + 1 Blender session): build_unit.py → Picture-02-GEN.blend;
   builder refuses unless selftest_checks passes.
9. U2-COMPARE (build, 10 min): GEN vs FIX1 every frame on dumps; intended diffs mapped
   (dissolve mechanism, set link), required fixes present; changed-frame count vs shipped
   FINAL.mp4 (letter/colour lesson: scope is against footage actually reused).
10. REV-U2-COMPARE (review, 8 min).
11. INV-U2-RECHECK (review, 10 min): re-list GEN 100% mapped; G-SCALEHIDE per-frame.
12. GATE-U2-GEN (build, 5 min): gate PASS all 2748 f on evaluated dump (closes GATE-U2-FRESH).
13. U2-RENDER-ROUTE (research, 10 min): Cycles benchmark 3 frames + look-match vs shipped;
    decide full vs changed-stretch render from measured rate (closes RD-U2-NATIVE).
14. U2-AUDIO (build, 8 min): kit/audio.py reproduces u2-v1 mix/bed sample-identical.
15. RENDER-U2 (build, render time separate): render proven scope, resumable PNGs;
    assemble + joined Units 1–2 via kit/encode.py; dailies contact sheet to Hadi early.
16. REV-U2-FINAL (review, 8 min): frames looked at, QA checklist, join check both sides.

Total code/review ≈ 2 h 20 min across parallel workers; Blender sessions: dump, assets,
build, render — each admitted by Ravi, render last and only when gate+compare+recheck pass.
