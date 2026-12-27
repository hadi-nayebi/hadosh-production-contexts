# U4-PARENT-STRUCTURE-AUDIT (Dec 26, 2026)

Read-only Unit 4 prep. Rules: objects live in the world, only the
camera moves; no camera-derived placement (deliberate
camera-relative moment is the one declared exception); the Unit 3
bead defect shape (pop scale baked into matrix_parent_inverse)
never returns. Evidence: audit.py, known-bad.log, run.log,
rerun.log (diff-empty), chains.csv 1376 rows.

## Known-bad first, PASS

Plants through classify()+judge() together: bead inverse
FAIL-INV-NORM, aniso inverse FAIL-INV-NORM, shear inverse
FAIL-INV-SHEAR, camera-parented card CAMERA-PARENT, camera
grandchild CAMERA-ANCESTOR, cycle FAIL-CYCLE, missing parent
FAIL-MISSING-PARENT, bone/vertex FAIL-PARENT-TYPE, NaN/string/
bool/none inverse NONFINITE, clean/root/extra member PASS,
synonym Cam rig near-miss named PASS.

Reference: Unit 3 source source 1631 judged 1631 verdicts PASS 1615
CAMERA-PARENT 2 (B033,Flash) CAMERA-ANCESTOR 9 NONFINITE 5 (the
five leader/tether rigs absent from geom-v6, named in
known-bad.log, no inverse to judge). Locked Unit 3 GEN spec layout
camera_parent 2 B033,Flash: camera parenting in the locked film is
exactly the photo rig roots, declared precedent, not zero.

## Census and findings

source 1376 judged 1376 named_unjudged 0 difference 0. Verdicts
PASS 1361 CAMERA-PARENT 3 CAMERA-ANCESTOR 12. Families
camera-subtree 15 near-miss 1 (the camera itself) other 1360.
parent_type OBJECT 1376, has_parent 1341, roots 35, depth_max 6.
parentinv_identity 1376 of 1376: every parent inverse is exact
identity, sdna/geom/dump agree 1376 of 1376. No cycle, no missing
parent, no bone/vertex parenting, constraints 0.

Camera subtree 15: roots B040, B040 | Photograph, Flash; descendants
the viewfinder corners, photo paper/rim/full frame, shutter blades
— and Tag | 02, Ink | 02, 02 | enamel, a register tag riding the
camera rig. This is the photo/viewfinder moment, same shape as the
locked Unit 3 precedent, one root more (Photograph split out).

Flags: DELTA-LOC 9 (Arrowhead.001/.003/.005/.006/.009/.011/.012/
.013/.015), DELTA-SCALE 5 (Ink | smaller, Tag | EARLIER/RECENT/
SIZE/SPEED). Delta transforms are placement hidden outside the
loc/scale channels. No DELTA-ROT, no CONSTRAINT.

## Decisions for U4-GEN-INPUTS

(1) GEN parent check re-proves with same judge: inverse norms and
determinant at identity, parent_type OBJECT, zero cycle/missing,
camera subtree exactly the declared set. (2) Camera subtree 15
declared the deliberate camera-relative photo/viewfinder rig (Unit
3 B033/Flash precedent) or rebuilt in world space; Tag | 02 family
inside it decided by name, never carried silently. (3) Delta-loc
arrowheads and delta-scale axis tags folded into loc/scale or
declared per family. (4) Roots 35 and depth_max 6 are the declared
shape: origins, set pieces, camera, light; a new root family is
declared, never silent. (5) Placement stays parent-only: any GEN
constraint declared per object.

## Named limits

Static dump parent inverse only (inverse animation not in dump;
channel audit owns animated channels). Parent scale over time is
motion/scale audit scope. Census is dump objects 1376; evaluated
duplicate keys are not separate objects here. Bone subtarget not
in dump, parent_type OBJECT everywhere makes it moot live.
