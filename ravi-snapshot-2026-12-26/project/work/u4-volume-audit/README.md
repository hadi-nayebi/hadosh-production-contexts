# Unit 4 volume audit

Read-only prep, Dec 26 2026. Evidence: audit.py, known-bad.log,
run.log, rerun.log, volume.csv (1376 rows). Re-run diff-empty,
CSV byte-identical.

## Method

One production method film-wide (section_zero_standards): GEN
volume, pointcloud, curves and light-probe state is declared by
object, datablock and settings, or zero by declaration, never
carried silently. Vocabulary from the Blender API Volume and
LightProbe pages (api/4.3, fetched Dec 26 2026): sequence_mode
CLIP/EXTEND/REPEAT/PING_PONG, probe type SPHERE/PLANE/VOLUME,
frame and clip ranges as printed in audit.py. Claimed object
kinds are the seventeen Blender 4.3 object types from the Object
Type Items page (CURVES and GPENCIL included, no HAIR spelling).

## Known-bad first

KNOWN-BAD PASS plants 48 bad 0 through classify()+judge():
duplicate, blank, whitespace and padded datablock names; NaN,
inf, bool and string density; NaN velocity_scale; bool and
fractional frame_start; string frame_duration; blank and list
filepath; blank grid; is_sequence int; negative and bool count;
NaN clip_start; string influence NONFINITE; lowercase, plural,
joined and list sequence_mode UNKNOWN-MODE; lowercase, plural
and legacy probe type UNKNOWN-PROBE; density and velocity below
zero, frame past the doc ceiling, duration below zero, clip
below the doc floor and influence below zero FAIL-RANGE;
unnamed target datablock UNRECORDED; plural, lowercase, joined
and unhashable owner kinds UNKNOWN-OWNER.

## Census

u4 source 1376 judged 1376 named_unjudged 0 difference 0.
Verdicts PASS-NONE 1376. Target objects CURVES 0 LIGHT_PROBE 0
POINTCLOUD 0 VOLUME 0, datablocks_recorded 0. Owner kinds
CAMERA 1 CURVE 49 EMPTY 201 FONT 102 LIGHT 1 MESH 1022,
count_outside 0. Object type is recorded for every object, so
presence on objects is measured, not blind.

field_synonyms claimed_volumes 0 claimed_pointclouds 0
claimed_lightprobes 0 count_outside 0 across dump, geom, sdna
and extras. top_level_keys 16, counts_keys 13, neither names a
volumes, pointclouds or lightprobes family; the counts curves
key counts legacy Curve datablocks (the CURVE kind), not CURVES.
extractor_volume_reads 3 are the sequencer sound volume lines;
extractor_pointcloud_reads 0, extractor_lightprobe_reads 0,
extractor_VOLUME_reads 0. The extractor has no data_info branch
for the four target kinds, so a target object would record only
datablock name, lib, users and anim. An orphan datablock of any
of the four families would be invisible: the one blind spot.

Modifiers BEVEL 253 WEIGHTED_NORMAL 253, volume_modifiers 0,
objects_with_modifiers 253.

Locked Unit 3 reference, same judge: reference_u3_source source
1631 judged 1631 named_unjudged 0 difference 0, PASS-NONE 1631,
target objects all 0, datablocks_recorded 0, same modifier pair.

## Decisions for U4-GEN-INPUTS

1. GEN volume, pointcloud, curves and light-probe objects
   declared by owner and datablock name, or zero by declaration;
   GEN check reads the four datablock families from the built
   scene re-proving zero NONFINITE, UNKNOWN-MODE, UNKNOWN-PROBE,
   FAIL-RANGE, UNKNOWN-OWNER and UNRECORDED (the dump records
   none, and an orphan datablock is invisible in it).
2. Every volume declared with filepath, grid name, density,
   velocity_scale, is_sequence, sequence_mode, frame_start and
   frame_duration, or dropped by name; shared datablocks
   declared once and named by each object.
3. Every pointcloud and curves datablock declared with its
   point or curve count, every light probe with type, clip_start
   and influence, or dropped by name; a volume modifier with no
   declared volume object, or a declared object with an
   undeclared modifier, refused by name.

## Named limits

Filepath, grids, density, point and curve counts, probe
settings and orphan datablocks are absent from every dump file
and judged on plants only. Volume display and render
sub-settings, pointcloud and curves attributes and probe
visibility collections are unjudged here. Whether any orphan
datablock sits in the source blend is unmeasured by design (no
Blender).
