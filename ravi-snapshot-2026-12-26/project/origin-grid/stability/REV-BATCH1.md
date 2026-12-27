# REV-batch1 — FA-J2, FA-J23, FA-J27, GATE-U1 (Dec 24, 2026, review worker 92f815c7)
Code/data only. No Blender, no renders. Yardstick: section_zero_standards (one coordinate system, world-space, constant contrast, no camera-derived placement).

## FA-J2 Unit 5 re-frame — FLAG
Proof (`unit5-ravi-v2/fix-v8/stage1.py`, `stage1.log`): one static FILM_FRAME empty, rot = TURN^-1 about O, all 1234 roots + camera parented under it; camera-relative matrices identical, worst diff 6.5e-07; grid axes now world, basis err 0.012° (inside G8's 0.1° tolerance). Rigid-parent construction means the picture cannot change and grid/arrow geometry now sits in the one film frame. That part is sound.
Holes:
- Proof sampled only the first 40 roots at 5 frames (f1/441/1101/1800/3236), not all roots, not every frame. Construction covers transforms, but the world background shader was not rotated and never checked, and no check for drivers/constraints referencing world or camera coordinates. → FA-J34.
- AX axes came from audit numbers rounded to 3 decimals, orthonormalised; residual 0.012° between arrows and grid axes. Within tolerance, recorded here so nobody reads it as exact.
- Task said "replace TURN with FILM_FRAME in u5geom/camera_lookback"; the scene was re-framed but `origin-grid/prep/u5geom.py:13-15` and `origin-grid/stability/camera_lookback.py:48` still build from camera TURN. Any rebuild reintroduces the 55.8° grid. → FA-J33.
- Re-frame preserves the existing hub offset by design (Common grid root at [3.7926, 3.2373, 0.8848], not on FAR); grid-on-hub is FA-J4, still pending. FA-J2 alone does not prove grid origin = arrow tails.

## FA-J23 merged fonts — PASS for Units 1+2, FLAG on status
Proof (`fixes-u12/REPORT.md`, `fix_u12.py`, run logs): merged Fraunces Bold has zero glyphs where even-odd fill differs from nonzero (U+0020–U+2265), advance widths identical, shape XOR ≤0.03% em²; font file md5 re-verified 19afd308…; script repoints all four font slots wherever old Fraunces appears and asserts exactly the 4 desk-word objects use it as main font; enamel holes WORDS 308→0, `1, 2, 3…` 130→0 cells in both scenes; bboxes move ≤0.0006 u; layout/keys/materials untouched; locked files untouched (md5s in report). This proves the fix against the letter-face defect.
Flag: task scope is U1–U4 but job is marked done with only U1+U2 applied; U3/U4 application is in U34-APPLY2. Status overstates until that lands. Fraunces Italic was not merged; no object in U1/U2 uses it (assert covers all slots), so no live defect — U3/U4 lane must assert the same.

## FA-J27 border bevel — PASS on code proof, FLAG on look + status
Proof: old offset/bevel/extrude asserted before editing in both scenes; coverage beyond allowed ring → 0 far cells on every layer of ENGLISH and NUMBERS (619/513/58/31 → 0); all 10 front planes identical to 1e-5; ring outer bboxes identical (ring width unchanged); no animation on the objects. Wedge cause (offset spill) is removed at the structure, not patched.
Flags: cream ring is now a rounded bevel slope instead of a flat ring — same width/edge, but shading/contrast of the slope is unproven until the proof frame (~f300) Hadi was promised. Same status flag as FA-J23: U3/U4 not yet applied.

## GATE-U1 — PASS as a gate run, FLAG on what it proves
Proof (`fixes-u12/gate-u1.log`, `gate-u1.json`, u1 spec in motion_audit.py): all 1356 frames step 1, G0 pass, G1–G7/W pass (112 objects, 0 violations), GATE RESULT PASS, source is the edited Atelier-Ravi-FIX1.blend. G10/G11 waived with written reasons in the spec (Unit 1 workshop opening: no origin grid, no arrow fan, no cards/pins) — consistent with the audit; first grid is Unit 3.
Flags: the pass is vacuous for G8/G9/G10/G11 (no grids exist to check; covers/points patterns resolve to 0 under the g11_empty waiver, resting on the Dec 24 scout claim). It proves no camera-parented/world-space violations and full sampling; it does not prove the desk-word fixes (that is FA-J23/J27's raster) or brightness/contrast. Eval mode is fcurve; constraints/drivers are not evaluated in that mode — acceptable for Unit 1 given W passed, worth knowing before trusting the same mode on Units 5/6.

## New atomic jobs
- FA-J33 (build): remove camera-derived TURN from u5geom.py + camera_lookback.py; builders use kit/film_frame.py; no_camera_basis clean.
- FA-J34 (review): complete FA-J2 proof on v8 dump — all render-visible roots, FILM_FRAME static, no world/camera-referencing drivers/constraints, world background unchanged.
