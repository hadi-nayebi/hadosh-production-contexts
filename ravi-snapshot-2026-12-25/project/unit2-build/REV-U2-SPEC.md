# REV-U2-SPEC — verdict: shortcut (narrow)

Review 2026-12-25 05:37–05:45 EST. No Blender/ffmpeg/full CI; probes under cpu.lock nice 15.

## What holds (independently recomputed)
- Curve accounting exact: FIX1 1,886 curves = spec anim 332 + look 64 + static 301
  + hide_render 297 (presence layer) + Clear deleted 891 + compositor 1 + leftover 0.
  All 1,886 extend=CONSTANT, so the round-trip evaluator's extrapolation is right.
- Objects: 1,591 = 1,223 kept + 297 Clear + 71 Unit-1 leftovers. No deleted name is
  referenced anywhere in spec/*.json (parent, instance_collection, modifiers,
  constraints all checked; extract also asserts kept parents are not deleted).
- Round-trip proof file: PASS, 697 channels, worst 0.363x tol (decimated
  `Rank | yacht` scale, 3.63e-6 vs 1e-5 tol, f1540 — so the 91 decimated channels are
  within tolerance at their worst frame), composition max 3.63e-6 u, presence 0 bad,
  dead-colour alpha diff 0. Dead colour 268 + dead channel 33 static; walnut 29 alpha
  channels kept as fades reference; shrink+hide presence runs for 539 objects.
- P8 checked-no-change is right: focus ring in galleon/era group, pacing condition met.
- Flight-apex, cam-rig, label-size pending items are data in intended-differences.json
  with registered jobs.

## Why shortcut
1. **P1 retime also moved the exit.** Pacing P1 retimes only the number-row *build*
   (f39–67 -> f15–43, pacing/PACING.md). extract_spec shifts the P1 objects' whole
   presence array -24 f, so their hide runs end f1487 instead of f1511: baseline,
   both Datum lines and Registration 2/4/8 vanish 24 frames (0.8 s) early, while
   their children (Line | Inlaid ink, Porcelain pins) stay visible to f1511.
   roundtrip.py presence check shifts the reference the same way, so PASS encodes
   the bug instead of catching it.
2. **Placeholder refusal is prose, not code.** fades-placeholder.json builder_rule says
   "refuse to build a final GEN while PLACEHOLDER", but nothing in kit/ reads
   fades-placeholder, and kit/build_unit.py hide_plan reads only u1-hide-render.json
   (spec layer is u2-hide-render.json) and assumes assets.procedural[0]. As written,
   the shared builder would ignore Unit 2 presence entirely and not refuse the
   placeholder. No registered job generalises the builder.
3. **Round-trip proves only what it iterates.** It checks spec channels and layout
   objects present in the spec; deleting a channel/object, or perturbing layout
   non-transform fields (materials, colour, modifiers, constraints), camera/render/
   sound layers, still PASSes. Known-bads perturb values in memory, not the spec
   files through check_channel. Claim "spec reproduces FIX1 except listed
   differences" reaches further than the proof (extraction accounting mitigates
   channels, not the rest).

## Redo (U2-SPEC-2)
1. P1: shift only build-window presence (run starts), keep exit ends at FIX1 frames;
   round-trip presence reference shifts starts only; known-bad: exit shifted -24 must FAIL.
2. Builder consumption: generalise kit/build_unit.py hide layer name per unit (or rename
   layer to the shared contract) and implement placeholder refusal in code with a
   must-fail test (placeholder spec refused, authored fades accepted), or register the
   builder job as a GEN-BUILD dependency with that exact scope.
3. Round-trip completeness: assert spec channel/object sets account for every FIX1
   curve/object by identity (deleted categories named), and known-bads that delete a
   channel and an object from a spec copy must FAIL.
