# U4-PALETTE-BRUSH-AUDIT (Dec 26, 2026)

Read-only census of palette/brush/paint datablock state recorded in
`unit4-build/dump/dump-v3.json`, judged by the same classify()+judge()
as the locked Unit 3 reference (`unit3-build/dump/dump-v9.json`). No
Blender, spec, pins or delivery touched. Method: evidence-first
re-derivation from the dump and the extractor source; vocabulary from
the Blender Python API Palette page (api/4.3, fetched Dec 26, 2026) —
Palette is an ID datablock in BlendData.palettes whose only own field
is colors, a collection of PaletteColor, referenced by Paint.palette —
and the Brush page (api/4.0, fetched Dec 26, 2026) — Brush is an ID
datablock in BlendData.brushes with a blend enum, size, strength,
weight, color and use_paint_* mode flags. Declare-by-name with
built-scene read-back is the professional carry, as in the sibling
datablock audits.

## Known-bad first

KNOWN-BAD PASS plants 48 bad 0 through classify()+judge(): duplicate,
blank, whitespace, padded, None and list names NONFINITE; lowercase,
joined and list blend UNKNOWN-BLEND; NaN, bool, fractional and string
size NONFINITE, size outside the doc range FAIL-RANGE; NaN, inf, bool
and string strength NONFINITE, strength and weight outside their doc
ranges FAIL-RANGE; NaN, short, string and out-of-range color
NONFINITE or FAIL-RANGE; int and string use_paint flags NONFINITE;
palette colors None, NaN, short and out-of-range NONFINITE or
FAIL-RANGE; plural, uppercase and paint family UNKNOWN-FAMILY; HAIR,
lowercase and list owner kind UNKNOWN-OWNER; a recorded palette and
brush PASS, an absent family UNRECORDED.

## Census

u4 source 1376 judged 1376 named_unjudged 0 difference 0, verdicts
UNRECORDED 1376, owner count_outside 0. top_level_keys 16,
counts_keys 13, palettes_recorded 0, brushes_recorded 0,
paint_recorded 0. brush_name_objects 37, paint_name_objects 1 — prop
names, not datablocks. Reference Unit 3: source 1631 judged 1631
named_unjudged 0 difference 0, verdicts UNRECORDED 1631, owner
count_outside 0. Re-run diff-empty, palette-brush.csv byte-identical,
palette_brush_csv_rows 1376.

## Finding: whole families unrecorded, presence unmeasured

No palettes or brushes family is recorded anywhere: no top-level or
counts key names either, no object record carries a palette, brush or
paint field, and paint tool settings (active brush, active palette,
unified paint settings) live outside the scene dump. Extractor reads
palette 0, brush 0, paint 0, bpy.data.palettes 0, bpy.data.brushes 0,
tool_settings 0. Unlike object-type families, presence is not
measured through another channel: a palette or brush datablock in the
source blend, orphan or active, would be invisible. The synonym
census across dump/geom/sdna/extras proves the text hits are names
only: brush 154, paint 5 in dump-v3, brush 91, paint 3 in geom-v3,
brush 159, paint 4 in sdna-v3, palette 0, sculpt 0, swatch 0
everywhere, and stripping every object, material and collection name
leaves field_synonyms count_outside 0.

## Decisions for U4-GEN-INPUTS

(1) GEN palettes declared by name with every color, or zero by
declaration; GEN check reads bpy.data.palettes from the built scene
re-proving zero NONFINITE, FAIL-RANGE and UNKNOWN-FAMILY, and an
undeclared palette refused by name.
(2) GEN brushes declared by name with blend, size, strength, weight,
color and use_paint flags, or zero by declaration; GEN check reads
bpy.data.brushes from the built scene re-proving zero NONFINITE,
UNKNOWN-BLEND, FAIL-RANGE and UNKNOWN-FAMILY, and an undeclared brush
refused by name.
(3) GEN paint state declared explicitly: active brush and palette per
paint mode named or none by declaration, since tool settings are
absent from every dump; a paint consumer with no declared brush or
palette refused by name.

## Named limits

Palette colors, brush settings beyond the judged fields (falloff
curve, texture, sculpt and grease-pencil tool fields, cursor and
stencil state), users, fake-user and library state, and all paint
tool settings absent from every dump file, judged on plants only;
presence of palette/brush datablocks in the source blend unmeasured
by design (no Blender); whether the source blend's active paint
brush or palette differs from Blender defaults unjudged.
