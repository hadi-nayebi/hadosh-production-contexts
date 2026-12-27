# U4-CONSTRAINT-AUDIT (Dec 26, 2026)

Read-only Unit 4 prep. Rules: objects live in the world at real
locations, only the camera moves; placement is parent-only unless
a constraint is declared per object with target and influence. A
constraint is placement hidden outside the loc/rot/scale channels,
so every one in the source is named before spec fill, never
carried silently. Evidence: audit.py, known-bad.log, run.log,
rerun.log (diff-empty), constraints.csv 1376 rows. The dump field
is read live from each object by the dump extractor, and the same
extractor found the Unit 3 reference constraints below, so an
empty list is measured, not stubbed.

## Known-bad first, PASS

Plants through classify()+judge() together: missing target and
named-target-absent FAIL-MISSING-TARGET, NaN/bool influence,
string mute, short record and constraints-not-list NONFINITE,
muted-but-drawn MUTED-DRAWN, muted never-drawn MUTED, camera
constraint CAMERA-CONSTRAINT, unknown and lowercase type
FAIL-UNKNOWN-TYPE, influence over range FAIL-INFLUENCE-RANGE,
zero influence ZERO-INFLUENCE, clean rig and targetless limit
PRESENT, no constraint PASS-NONE, synonym Track name named
near-miss.

Reference: Unit 3 source source 1631 judged 1631, constraints 7
on owners_with 4, all EMPTY leader/tether rigs (B035 | Tether,
B035 | Tether target, Leader | houseboat rig, Leader | houseboat
target), constraint verdicts PRESENT 6 ZERO-INFLUENCE 1, owner
verdicts PASS-NONE 1627 PRESENT 3 ZERO-INFLUENCE 1. Locked Unit 3
GEN layout nonempty_constraints 0: no source constraint was
carried; the GEN constraints are the declared kit rigs (leaders
STRETCH_TO mentions 1, camera DAMPED_TRACK mentions 1 in the spec
files). Reference drawn is preset for owner class only; no
reference constraint is muted, so no verdict depends on it.

## Census and findings

source 1376 judged 1376 named_unjudged 0 difference 0.
constraints 0, owners_with 0, owner verdicts PASS-NONE 1376.
Classes camera 1 drawn 1250 never-drawn 125. Types CAMERA 1
CURVE 49 EMPTY 201 FONT 102 LIGHT 1 MESH 1022, armature_objects
0. Synonym near-miss 1 (Bench stretcher, a prop name, no
constraint). Drawn basis is the reviewed drawn-inventory CSV,
owners_missing_drawn 0. Animated constraint channels: fcurve
paths 1122, constraint_paths 0, so no influence or mute is keyed.

Unit 4 source placement is already parent-only: unlike Unit 3
there is no leader/tether constraint rig in the source to carry
or drop. Any constraint in GEN is therefore a new declared kit
rig, never an inherited one.

## Decisions for U4-GEN-INPUTS

(1) GEN placement parent-only; GEN check re-proves constraints 0
outside the declared kit rigs (leader STRETCH_TO if leaders are
built, camera DAMPED_TRACK, text-face), each declared per object
with target and influence; any other PRESENT refuses by name.
(2) No source constraint exists to carry: Unit 4 leaders/tethers
are built from the kit rig or baked, never source-carried.
(3) Muted and zero-influence constraints are dead placement:
GEN zero MUTED, MUTED-DRAWN and ZERO-INFLUENCE.
(4) Camera constraint only the declared DAMPED_TRACK rail; zero
CAMERA-CONSTRAINT beyond it.
(5) Animated influence/mute: GEN zero constraint fcurve paths
unless declared per object.

## Named limits

Bone/pose constraints are not in the dump; armature_objects 0
makes that moot live. Constraint settings beyond type, name,
target, influence and mute (axes, space, head/tail) are not
dumped, so a GEN declaration names them itself. Drawn frames come
from the drawn-inventory audit CSV, not re-measured here.
