# Unit 4 color attribute audit (Dec 26, 2026)

Read-only prep. Evidence: audit.py, known-bad.log, run.log,
rerun.log (diff-empty, CSV byte-identical), color-attributes.csv
1376 rows.

## Method

Color attributes live on Mesh.color_attributes (also Curves and
PointCloud) as Attribute records with name, domain and data_type;
the colour types are FLOAT_COLOR and BYTE_COLOR on POINT or
CORNER domain, AttributeGroup.active_color and render_color name
the active and render attribute, and a material shows one through
a ShaderNodeAttribute or legacy ShaderNodeVertexColor node
(Blender Python API Attribute page, fetched Dec 26 2026). GEN
color attributes are declared by owner and name or dropped by
name; one no material consumer names is dead state.

## Census (run.log)

- source 1376 judged 1376 named_unjudged 0 difference 0.
- verdicts UNRECORDED 1022, PASS-NONE 354.
  color_attrs_recorded 0: no extractor records color attributes,
  their domain or data_type, active_color, render_color or
  per-element values. field_synonyms claimed_color_attributes 0
  count_outside 0 across dump, geom, sdna and extras;
  extractor_color_attributes_reads 0, extractor_active_color_reads
  0 and extractor_render_color_reads 0 in dump_build.py.
- owner_kinds MESH 1022 CURVE 49 FONT 102 EMPTY 201 CAMERA 1
  LIGHT 1, count_outside 0. Claimed owners are MESH, CURVES and
  POINTCLOUD; CURVE, SURFACE, META, FONT, ARMATURE, LATTICE,
  EMPTY, LIGHT, LIGHT_PROBE, CAMERA, SPEAKER and VOLUME are
  claimed non-owners. GREASEPENCIL is unclaimed and refuses
  UNKNOWN-OWNER, because grease pencil carries its own vertex
  colour.
- The only attribute trace is the mesh attribute name list:
  mesh_attr_names position:1022 sharp_face:1022
  material_index:108 UVMap:1, mesh_attr_combos 3
  (position+sharp_face:913, position+material_index+sharp_face:108,
  position+sharp_face+UVMap:1). No extra attribute name is
  recorded, but the extractor records names only and drops
  dot-prefixed attributes, so a colour attribute's type, domain
  and active/render state would be invisible here even under a
  recorded name.
- materials 224, consumer_materials 0,
  attribute_node_materials 0, vertex_color_node_materials 0,
  materials_with_attributes_key 0: no material consumes a colour
  attribute, so nothing recorded is dead and no consumer lacks
  its attribute.
- object_colour_distinct 1, every object colour white: object
  colour is a separate channel from colour attributes and is
  not tinting anything here.
- reference_u3_source, same judge: source 1631 judged 1631
  difference 0, UNRECORDED 1218 PASS-NONE 413,
  color_attrs_recorded 0, mesh_attr_names position:1218
  sharp_face:1218 material_index:125 UVMap:1, materials 377,
  consumer_materials 0. Locked Unit 3 has the same blind spot.

## Known-bad (known-bad.log)

KNOWN-BAD PASS plants 41 bad 0 through classify()+judge():
duplicate, blank, whitespace and padded attribute names, two
active and two render siblings, non-bool active/render, NaN,
inf, bool and string colour stats, inverted stat ranges, bool or
negative element counts and blank or list consumers all
NONFINITE; EDGE and FACE domains FAIL-DOMAIN, lowercase, joined
and list domains UNKNOWN-DOMAIN; FLOAT and FLOAT2 types
FAIL-TYPE, lowercase and joined types UNKNOWN-TYPE; BYTE_COLOR
stats outside the unit range FAIL-RANGE while FLOAT_COLOR above
it passes; a recorded attribute with no consumer DEAD; a
consumer with no attribute FAIL-NO-COLOR; attribute absent
UNRECORDED on a mesh and PASS-NONE on EMPTY/FONT; plural,
lowercase, joined and unhashable owner kinds and unclaimed
GREASEPENCIL UNKNOWN-OWNER.

## Decisions written into U4-GEN-INPUTS

1. GEN color attributes declared by owner and name with domain,
   data_type, active and render state and value range, or
   dropped by name; the GEN check reads color_attributes,
   active_color and render_color from the built scene and
   re-proves zero NONFINITE/UNKNOWN-DOMAIN/FAIL-DOMAIN/
   UNKNOWN-TYPE/FAIL-TYPE/FAIL-RANGE/DEAD, because the dump
   records none of it.
2. Every ShaderNodeAttribute or ShaderNodeVertexColor consumer
   declared with the attribute name it samples; a consumer
   naming an undeclared attribute is refused by name, and the
   declared-zero consumer state is re-proved on the built scene.
3. Dead colour attributes (no material consumer naming them)
   dropped by name, never carried as silent state; object colour
   declared separately from colour attributes, white unless a
   family declares a tint.

## Named limits

Attribute domain and data_type, active_color, render_color,
per-element values, dot-prefixed attributes and which attribute
a material samples are absent from every dump file and judged on
plants only; a source colour attribute, dead or consumed, is
invisible here beyond the attribute name list and the GEN check
must read the built scene. Colour-stat magnitude beyond finite
and ordered, and consumer spelling beyond presence and type, are
unjudged. Whether any of the 1022 unrecorded owners actually
carries a colour attribute in the source blend is unmeasured by
design (no Blender in this job).
