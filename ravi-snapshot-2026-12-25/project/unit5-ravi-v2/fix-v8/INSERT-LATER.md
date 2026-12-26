# Unit 5 v8b — grids/dashes to insert later (Hadi 23:22: not built in the apply session)

Apply session (apply_u5_v2.py) saves Direction-05-Ravi-v8b.blend WITHOUT any grid or dash object.
Hubs in v8b: `Hub | local` at O = (3.7927, 2.2242, 1.0270); `Hub | distant` at
FAR = (4.38333, 2.81483, 0.43637) (equal-angle D4 = (-1,-1,1)/sqrt3, |O-FAR| = 1.023).
Old-grid snapshot for verification: fix-v8/old_grids_snapshot.jsonl.gz (21,774 objects: transforms,
parents, sparsified F-curves; v8 .blend itself stays on disk as the full-fidelity source).

## Grids needed (stored linked asset kit/assets/grid.blend, placed per hub)
| Grid | Hub | Windows (frames) | Old centre in v8 |
|---|---|---|---|
| local ("Origin grid") | Hub \| local (O) | 186-879, 1744-2224, 2972-3236 | O (exact) |
| distant ("Common grid") | Hub \| distant (FAR) | 880-1743, 2225-2971 | (3.7926, 3.2373, 0.8848) — v8 grid root = v8 shaft tails (measured 04:54Z; audit FAR (3.9355,2.8962,1.7850) is 0.973 away, not the v8 tail point) |

Old line-parent scale-on ranges measured in the snapshot: Origin grid line Px scale>0 f187-3236;
Common grid line Px f1355-3122 (the envelope windows above are the narration windows from the gate spec).
Gate spec u5 (motion_audit.py) still describes the old 'lines' grids with alpha_min 0.9 on the lean-mesh
envelope scale — update the spec to the named grid-asset occurrences (like u6) when inserting, with
written reasons; do not lower alpha_min to make a faint grid pass.

## Dashes needed (FA-J32 GN screen-constant method)
| Set | From -> to | Window | Notes |
|---|---|---|---|
| 13 straight-line dash sets (`Dash \| <boat>`) | FAR -> Tip \| <boat> (empties in v8b) | brief f1644-1871; measured old alpha>0 f1701-1810 (canoe) .. f1819 (trireme) | 14 rods/boat deleted; radius 0.0006, old segment length 0.0393 at f1800 |
| Landed dashed axes (6 half-axes) | O +/- 1.5L along world X/Y/Z | brief f3075-3236; measured old colour>0 f3136-3236 | 60 rods deleted; 20/16 px, phase 8 px per FA-J32 |

`Glow run | <boat>` objects (13, in "Grammar dashes") were KEPT and their location keys remapped onto
the new FAR->tip line; they are not dashes.

## Gate expectation before insertion
The full-unit gate (motion_audit --frame-spec u5) will FAIL on the missing grids (G8/G9/G10/G0) by
design. Non-grid results (incl. G4 look-back span, FA-J33) are the readable part. Full PASS only after
grid/dash insertion + spec update. GATE-EVAL (depsgraph) is already in motion_audit, so constraint-based
camera/shafts are evaluated correctly.
