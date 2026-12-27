# Unit 4 UV audit (Dec 26, 2026)

Read-only prep. Evidence: audit.py, known-bad.log, run.log,
rerun.log (diff-empty, CSV byte-identical), uv-layers.csv
1376 rows.

## Method

UV layers live on Mesh.uv_layers as MeshUVLoopLayer records
(name, active, active_render, active_clone; per-loop uv data
aligned with Mesh.loops) (Blender Python API MeshUVLoopLayer
and Mesh pages, fetched Dec 26 2026). GEN UV layers are
declared by owner and layer name or dropped by name; an
image-texture consumer with no declared layer is a defect.

## Census (run.log)

- source 1376 judged 1376 named_unjudged 0 difference 0.
- verdicts UNRECORDED 1021, RECORDED-ATTR 1, PASS-NONE 354.
  No extractor records uv_layers, active or active_render
  flags, or loop UV coordinates: field_synonyms
  claimed_uv_layers 0 count_outside 0 across dump, geom, sdna
  and extras; extractor_uv_layers_reads 0 in dump_build.py;
  geom_meshes 1022 with no UV field.
- owner_kinds MESH 1022 CURVE 49 FONT 102 EMPTY 201 CAMERA 1
  LIGHT 1, count_outside 0. The claimed owner is MESH only;
  CURVE, SURFACE, META, FONT, ARMATURE, LATTICE, EMPTY, LIGHT,
  LIGHT_PROBE, CAMERA, SPEAKER and GREASEPENCIL are claimed
  non-owners.
- uv_attr_owners 1, uv_attrs UVMap: the only UV trace in the
  dump is the mesh attribute name list. mesh_attr_combos 3
  (position+sharp_face 913, position+material_index+sharp_face
  108, position+sharp_face+UVMap 1).
- The one UV row is Photo | Full frame, MESH, UVMap attribute,
  consumer B040 | Photograph, verdict RECORDED-ATTR: the photo
  surface carries the layer the image texture samples, but its
  flags and loop coordinates are unrecorded. materials 224,
  tex_image_materials 1, objects_with_consumer 1, so no
  consumer lacks a recorded attribute and no recorded
  attribute lacks a consumer.
- reference_u3_source, same judge: source 1631 judged 1631
  difference 0, UNRECORDED 1217 RECORDED-ATTR 1 PASS-NONE 413,
  uv_attr_owners 1 (Photo | Full frame, consumer
  B033 | Photograph), materials 377, tex_image_materials 1.
  Locked Unit 3 has the same blind spot and the same single
  photo surface.

## Known-bad (known-bad.log)

KNOWN-BAD PASS plants 32 bad 0 through classify()+judge():
duplicate, blank and whitespace layer names, two active and
two active_render siblings, non-bool flags, NaN/inf/bool/string
coordinate stats, inverted coordinate ranges, bool or negative
loop counts and blank or list consumers all NONFINITE; a
recorded layer with no consumer DEAD; an image-texture consumer
with no layer FAIL-NO-UV; layer absent UNRECORDED on a mesh and
PASS-NONE on EMPTY/FONT; plural, lowercase, joined and
unhashable owner kinds UNKNOWN-OWNER.

## Decisions written into U4-GEN-INPUTS

1. GEN UV layers declared by owner and layer name with active
   and active_render flags and coordinate range, or dropped by
   name; the GEN check reads uv_layers from the built scene
   and re-proves zero NONFINITE/FAIL-NO-UV/DEAD/UNKNOWN-OWNER,
   because the dump records none of it beyond one attribute
   name.
2. The photo surface is named: Photo | Full frame declares its
   UVMap layer explicitly, active_render true, coordinates
   covering the full frame, since its material samples the
   packed photograph; a second layer or a renamed layer is
   declared by name or refused.
3. Every other GEN mesh declares zero UV layers or each layer
   by owner and name; a layer no material samples is dropped
   by name, and an image-texture material on a mesh with no
   declared layer is refused by name.

## Named limits

Layer names beyond the attribute list, active, active_render
and active_clone flags, per-loop coordinates and which layer a
material samples (a UVMap node naming a layer is invisible
beyond its node type string) are absent from every dump file,
judged on plants only. Whether any of the 1021 UNRECORDED
meshes carries a layer in the source blend is unmeasured by
design (no Blender). Consumer spelling is judged for presence
and type only, not against a claimed node vocabulary.
