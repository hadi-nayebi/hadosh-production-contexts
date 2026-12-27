# Unit 4 armature, lattice and metaball audit (Dec 26, 2026)

Read-only prep. Evidence: `audit.py`, `known-bad.log`, `run.log`,
`rerun.log` (rerun diff-empty, CSV byte-identical),
`armature-lattice.csv` (1376 rows).

Method, cited: Blender Python API Bone and Armature pages,
Object Type Items page and Lattice manual page
(docs.blender.org, fetched Dec 26, 2026). Object types
ARMATURE, LATTICE and META carry Armature, Lattice and
MetaBall datablocks; an Armature holds bones (name never None,
length, parent, use_deform) and a pose_position of POSE or
REST; a Lattice is a deformation cage with points_u, points_v
and points_w counts and an interpolation type per axis
(KEY_LINEAR, KEY_CARDINAL, KEY_CATMULL_ROM, KEY_BSPLINE); a
MetaBall holds elements of type BALL, CAPSULE, PLANE,
ELLIPSOID or CUBE (Metaelem Type Items, api/4.3; TUBE is the
legacy pre-CAPSULE spelling and refuses by name) with radius
and stiffness, under a threshold
and resolution. One production method film-wide
(section_zero_standards): GEN armature, lattice and metaball
state is declared by object, datablock and member, or zero by
declaration, never carried silently.

## Known-bad first

KNOWN-BAD PASS, plants 53 bad 0, through classify()+judge()
together: clean bone, rest pose, clean lattice, bspline
lattice, clean element and capsule element PASS; no-data mesh
and empty PASS-NONE; datablock recorded on a mesh, duplicate,
blank, whitespace and padded bone, blank datablock, NaN, inf,
bool and string length, non-bool use_deform, bool, fractional
and string points counts, and NaN radius, inf stiffness, bool
threshold and string resolution NONFINITE; armature, lattice
and meta objects with unnamed datablock UNRECORDED; lowercase,
plural and list pose_position UNKNOWN-POSE; lowercase, joined
and list interpolation UNKNOWN-INTERP; lowercase, legacy
ELIPSOID, legacy TUBE, plural and list element type
UNKNOWN-TYPE; zero and
negative bone length, points below the cage minimum, zero
radius, negative stiffness, zero threshold and negative
resolution FAIL-RANGE; legacy HAIR, plural, lowercase, joined
and unhashable owner kinds UNKNOWN-OWNER.

## Census

Universe is every object record in dump-v3, one row per object;
object type is recorded for every object, so presence on
objects is measured, not blind. Claimed kinds are the sixteen
Blender object types; live kinds CAMERA 1, CURVE 49, EMPTY 201,
FONT 102, LIGHT 1, MESH 1022, count_outside 0. Source 1376,
judged 1376, named_unjudged 0, difference 0. Verdicts PASS-NONE
1376; armature_objects 0, lattice_objects 0, meta_objects 0,
datablocks_recorded 0.

## Finding

No object of the three families exists in Unit 4, and two
further channels agree: modifiers are BEVEL 253 and
WEIGHTED_NORMAL 253 with armature_modifiers 0 and
lattice_modifiers 0 on objects_with_modifiers 253, and
parent_types is OBJECT 1376 with bone_parents 0. The blind
spot is the datablock channel: field_synonyms claimed_armatures
0, claimed_lattices 0, claimed_metaballs 0, count_outside 0
across dump, geom, sdna and extras, top_level_keys 16 and
counts_keys 13 name none of the families, and the extractor
reads armature, bone, lattice, metaball, ARMATURE, LATTICE and
META 0 times each, so an orphan datablock of any family, and
every bone, cage point and element, would be invisible in the
dump. Locked Unit 3 reference, same judge: source 1631, judged
1631, named_unjudged 0, difference 0, PASS-NONE 1631,
armature_objects 0, lattice_objects 0, meta_objects 0,
bone_parents 0 — the same measured zero and the same blind
spot.

## Decisions in U4-GEN-INPUTS

(1) GEN armature, lattice and metaball objects declared by
owner and datablock name, or zero by declaration; GEN check
reads armatures, lattices and metaballs from the built scene
re-proving zero NONFINITE, UNKNOWN-POSE, UNKNOWN-INTERP,
UNKNOWN-TYPE, FAIL-RANGE, UNKNOWN-OWNER and UNRECORDED (the
dump records none, and an orphan datablock is invisible in
it). (2) Every bone declared by armature and name with length,
parent, use_deform and pose_position, every cage by points
counts and interpolation per axis, every element by type,
radius and stiffness under a declared threshold and
resolution, or dropped by name; shared datablocks declared
once and named by each object. (3) An armature or lattice
modifier, or a bone parent, with no declared armature or
lattice object refused by name, and a declared object with an
undeclared modifier or bone parent refused by name.

## Named limits

Bone names, parents, head and tail, roll, envelope and B-bone
fields, pose bone state, cage point positions and shape keys,
element positions, rotations, sizes and negative flags, and
orphan datablocks are absent from every dump file and judged
on plants only; whether any orphan datablock sits in the
source blend is unmeasured by design (no Blender). Read-only
throughout: no Blender, spec, pins or delivery.
