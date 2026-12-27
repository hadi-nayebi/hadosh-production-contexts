# REV-GATE-EVAL + REV-UNREVIEWED — method review of the 3 unreviewed finished builds (Dec 25, 2026 00:04–00:12 EST)

Reviewer researched independently (Blender 4.3 Python API, Depsgraph "Evaluated ID example":
`evaluated_depsgraph_get()` + `evaluated_get()` is needed "every time one needs to access state
with animation, constraints, and modifiers taken into account"; Cycles manual Performance /
Light Paths; Geometry node Backfacing). Verdicts written to jobs.json via jobsdb.py.
After this review: **0 finished builds without a method_verdict.**

## GATE-EVAL — RIGHT (flags)
Shared `kit/eval_state.EvalReader`: `frame_set` + evaluated depsgraph per frame, evaluated
matrices/alpha/hide/bbox/mesh verts/lens; direct gate run refuses `--eval fcurve` (FAIL G0).
**Proven hole (probe, synthetic dump, Dec 25):** `frame_rules(fd, gate=True)` returns PASS for a
dump with `eval_mode='fcurve'` and `not_evaluated=['Origin grid','Shaft | canoe']` — eval_mode is
never checked on the `--from-frame-dump` path, and `not_evaluated` is only listed in the dump
(GATE.md: "review must check"), never a gate failure. → **GATE-EVAL-HOLES** scheduled: gate FAILs
G0 on non-depsgraph dumps (frame + world, incl. analyse path) and on non-empty `not_evaluated`
(per-name waiver only), with stub tests.

## RENDER-STATE-EVAL — RIGHT (flags)
`frame_signature` hashes evaluated state: matrices, colour, camera/light, Geometry-Nodes /
other-object-modifier geometry, collection/GN instances, final animated+driven values via
`path_resolve` on evaluated IDs; unresolved property makes the frame unique (never false reuse).
10 route files patched. Flags: selftest log ends `RESULT FAIL` — only the CONTROL check
(`old_state` iterates `bpy.data.actions` including driver fcurves, so the "old" key changes; test
bug — all 13 evaluated checks PASS). Status correctly stays code-done. → **RSE-SELFTEST** (fix
control, rerun to PASS), **RSE-CROP2** (`render-s1-u1/crop2.py` still hashes stored keys; swap
before next use).

## CYCLES-LEAN — RIGHT (flags)
Measurement done the professional way: /tmp copies only, Unit 1 preset + identical speed settings
every unit (persistent data, spatial splits off, one tile, caustics/light-tree off — manual-cited),
blur ratio measured by impulse test (3.032), backface culling only on verified closed meshes
(Geometry > Backfacing; Cycles has no material culling switch), look-match reported honestly
(f1950 PASS, f300/f1500 FAIL), stray identified (alpha-0 House arrows exhausting transparent
bounces). Flags: U5 hours extrapolated from U6 rate, U2 unmeasured, 3 frames/unit — a measurement,
not a shipped render. → **ALPHA0-HIDE** scheduled (hide whole-span alpha-0 objects in conversion).
Cost result stands (~10–14 s/f); RENDER-SPEED owns the faster method.
