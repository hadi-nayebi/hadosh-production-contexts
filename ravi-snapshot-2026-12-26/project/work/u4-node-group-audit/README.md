# Unit 4 node-group / library-link / override audit

Read-only prep, Dec 26 2026. Evidence: audit.py, known-bad.log,
run.log, rerun.log (diff-empty, CSV byte-identical),
node-group.csv (3222 rows).

Method: shared assets published once as versioned library files
and linked into shots, never overwritten (section_zero_standards);
GEN node groups, library links and overrides declared by name or
zero by declaration. Blender API ID, Library and NodeTree pages
(docs.blender.org, fetched Dec 26 2026): every ID carries library,
override_library and users; a Library carries filepath; node
groups live in bpy.data.node_groups with bl_idname ShaderNodeTree,
GeometryNodeTree, CompositorNodeTree or TextureNodeTree.

Known-bad first: KNOWN-BAD PASS plants 45 bad 0 through
classify()+judge() together — duplicate, blank, whitespace and
padded names, NaN/inf/bool/string/fractional users, negative users
FAIL-RANGE, lowercase/plural/joined tree names UNKNOWN-TREE,
unknown families UNKNOWN-FAMILY, malformed lib spellings
NONFINITE, lib missing UNRECORDED, valid linked and override
records LINKED and OVERRIDE.

Census: source 3222 judged 3222 named_unjudged 0 difference 0.
Families: object 1376, data 1175, material 224, action 427,
collection 18, image 1, world 1, node_group 0, library 0.
Verdicts PASS-LOCAL 3222, LINKED 0, OVERRIDE 0, UNRECORDED 0.
Libraries 0, node_groups 0, counts agree. Reference channels:
material_group_refs 0, world_group_refs 0,
compositor_group_refs 0, nodes_modifiers 0,
collection_instances 0, action_lib_local 344, action_lib_other 0.
Locked Unit 3 reference through the same judge: source 3711
PASS-LOCAL 3711, libraries 0, node_groups 0.

Finding: nothing in Unit 4 is linked, overridden or grouped —
every datablock is a local copy, matching the material audit's
local copies and unlike the shared-asset standard the GEN build
must follow. Link state itself is measured, not blind: the
extractor lib() records linked, override or local per record
(extractor node_groups reads 3, libraries reads 3,
override_library reads 1, ShaderNodeGroup reads 1,
CompositorNodeGroup reads 0, GeometryNodeGroup reads 0).
Synonym census: field_synonyms claimed 4, count_outside 48, all
48 the collection name Dissolve linked surfaces, not a library
link.

Blind spots named: fonts_no_lib_field 5, texts_no_lib_field 5,
scene_no_lib_field 1; a node group's internal nodes and interface
are not recorded (name, bl_idname, lib, users only); an override's
reference target and overridden properties are not recorded; a
compositor or geometry group reference is not captured by the
shader-group scan; a NODES modifier records the group name
without its lib.

Decisions written into U4-GEN-INPUTS: (1) GEN node groups
declared by name and bl_idname with lib and users, or zero by
declaration; GEN check reads bpy.data.node_groups from the built
scene re-proving zero NONFINITE, UNKNOWN-TREE, FAIL-RANGE and
UNRECORDED, and every group reference (shader, compositor,
geometry modifier) names a declared group; (2) GEN libraries
declared by name and filepath, every linked datablock declared
by family and name with its library, shared assets linked from
the versioned kit library per standards rather than copied, or
zero libraries by declaration with every record local re-proved
in the built scene; (3) GEN overrides declared by family and
name with reference target, or zero by declaration; an
undeclared LINKED or OVERRIDE record refused by name.
