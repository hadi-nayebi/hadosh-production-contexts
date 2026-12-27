# Unit 4 grease pencil audit (Dec 26, 2026)

Read-only prep. Evidence: `audit.py`, `known-bad.log`, `run.log`,
`rerun.log` (rerun diff-empty, CSV byte-identical),
`grease-pencil.csv` (1376 rows).

Method, cited: Blender Python API GreasePencilLayer page
(docs.blender.org/api/4.3/bpy.types.GreasePencilLayer.html,
fetched Dec 26, 2026). In Blender 4.3 a grease pencil object has
type GREASEPENCIL and its data is a GreasePencil datablock holding
layers; a layer carries name (never None), blend_mode enum
REGULAR/HARDLIGHT/ADD/SUBTRACT/MULTIPLY/DIVIDE, opacity in
[0, 1], hide, and frames keyed by frame_number, one frame per
number per layer; strokes sample materials by material_index and
a material needs grease pencil style data attached. One
production method film-wide (section_zero_standards): GEN grease
pencil state is declared by object, datablock, layer, frame and
material, or zero by declaration, never carried silently.

## Known-bad first

KNOWN-BAD PASS, plants 41 bad 0, through classify()+judge()
together: clean layer frame and opacity zero PASS; no-data mesh,
empty and camera PASS-NONE; grease pencil object with unnamed
datablock UNRECORDED; duplicate, blank, whitespace and padded
layer, blank datablock, duplicate frame, NaN/inf/bool/fractional/
string frame, NaN/inf/bool/string opacity, blank/None/list
material and non-bool hide NONFINITE; lowercase, plural, joined
and list blend_mode UNKNOWN-BLEND; frame past the doc ceiling or
below the doc floor and opacity outside [0, 1] FAIL-RANGE;
legacy GPENCIL, plural, lowercase, joined and unhashable owner
kinds UNKNOWN-OWNER.

## Census

Universe is every object record in dump-v3, one row per object;
object type is recorded for every object, so presence on objects
is measured, not blind. Claimed kinds are the sixteen Blender 4.3
object types; live kinds CAMERA 1, CURVE 49, EMPTY 201, FONT 102,
LIGHT 1, MESH 1022, count_outside 0. Source 1376, judged 1376,
named_unjudged 0, difference 0. Verdicts PASS-NONE 1376:
grease_pencil_objects 0, datablocks_recorded 0, materials 224.

Datablock channel: field_synonyms claimed_grease_pencils 0,
claimed_grease_pencil 0, count_outside 0 across dump, geom, sdna
and extras; top_level_keys 16 and counts_keys 13 name no grease
pencil family, so an orphan grease pencil or annotation
datablock with no object would be invisible, and material records
carry no grease pencil style. Extractor reads: grease 0, gpencil
0, GREASEPENCIL 1 — dump_build.py records a grease pencil
object's datablock name and layer count only, never layer names,
frames, strokes or materials. Modifier channel: BEVEL 253,
WEIGHTED_NORMAL 253, grease_pencil_modifiers 0,
objects_with_modifiers 253.

Locked Unit 3 reference, same judge: source 1631, judged 1631,
named_unjudged 0, difference 0, PASS-NONE 1631,
grease_pencil_objects 0, datablocks_recorded 0, materials 377,
same modifier pair, grease_pencil_modifiers 0.

## Decisions written into U4-GEN-INPUTS

(1) GEN grease pencil objects declared by owner and datablock
name with layer count, or zero by declaration; GEN check reads
grease pencil datablocks from the built scene re-proving zero
NONFINITE/UNKNOWN-BLEND/FAIL-RANGE/UNKNOWN-OWNER/UNRECORDED
(dump records none, and an orphan datablock is invisible in it).
(2) Every layer declared by datablock and name with blend_mode,
opacity and hide, every frame by layer and frame_number, or
dropped by name; shared datablocks declared once and named by
each object. (3) Every material a stroke samples declared with
its grease pencil style data, or the declared-zero material state
re-proved on the built scene; a grease pencil modifier with no
declared object, or a declared object with an undeclared
modifier, refused by name.

## Named limits

Layer names, frame numbers, stroke geometry, material style data
and orphan datablocks are absent from every dump file and judged
on plants only. Layer groups, masks, tint, onion skinning and
stroke attributes are unjudged here. Whether the source blend
holds an orphan grease pencil or annotation datablock is
unmeasured by design (no Blender); the GEN check reads the built
scene.
