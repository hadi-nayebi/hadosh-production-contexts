"""kit/preflight_build.py: ONE plain-Python pass over a unit spec that surfaces every
build_unit layer failure BEFORE a Blender session is admitted.

Why (SYS-GEN-LAYER-PREFLIGHT, process review Dec 25 2026 09:39): U2-GEN-BUILD admission
was the discovery mechanism, one layer at a time -- 07:00 L0 KeyError 'scene_props',
08:02 L4_anim duplicate editable owner, 09:18/09:34 L6_camera key merge in Blender
storage, then composition/font/label stops at 09:45/10:12. The slot sat idle between
admissions and focus-to-render ran 263 min against Unit 1's 97. Each individual class
got a gate after it bit (dryrun_build, selftest_checks owner-resolution/placement/fonts,
sparse_keys.validate_keys); what was missing is the single pre-admission pass that runs
ALL of them, per layer, and lists every failure at once instead of the first.

Method (professional practice, researched): shift-left / fail-fast pipeline gates --
run each check at the earliest point it can catch the defect, in CI, before the
expensive stage (here: the one Blender slot) is spent on it; a gate that reports only
the first failure re-runs the expensive stage per defect. Sources:
https://nmadiraju.com/posts/shift-left-engineering/ (checks at the earliest point,
fast pre-merge tier gates every change), https://www.campuxlearn.com/chapter-39h-testing-quality-gates
(shift-left, tests as pipeline steps). Blender-side semantics modelled, not guessed:
keyframe co/handles are float[2] (float32 storage), insert/update merge keys within
0.01 (BEZT_BINARYSEARCH_THRESH / BKE_fcurve_deduplicate_keys), Combine Color has
3 RGB inputs (measured Dec 25 2026) -- all already encoded in kit/sparse_keys.py,
kit/dryrun_build.py fakes and build_unit.look_groups, which this file reuses.

What one pass does, collecting problems per layer and never stopping at the first:
  1. LAYER ENUMERATION (mechanical, from source): EVERY top-level function in
     kit/build_unit.py is classified -- a layer (a FAILURE_MODES row, called from
     main(), executed by dryrun run_layer()) or a named helper in
     NON_LAYER_FUNCTIONS. No name pattern: a layer spelled L4c_extra / L8_new2 /
     L8_New / anything else is unclassified until it has a row + dryrun execution,
     and computed dispatch in main() (alias/getattr/globals/eval/attribute call
     outside the named allowlist) or a computed run_layer() name in dryrun fails
     closed. The layer set must equal main() call order == dryrun order ==
     FAILURE_MODES rows (verify included).
     ENUM ENUMERATION (mechanical, from builder consumption --
     REV-SYS-GEN-LAYER-PREFLIGHT-3 re-scope): AST over build_unit.py plus
     every kit module it transitively imports; every attribute assignment
     is an enum attribute with declared vocabulary + validator or a named
     non-enum attribute, every enum site shape / .new() type argument /
     computed setattr / spec-field dispatch is classified, and anything
     unclassified fails closed by name. (Preflight-3 enumerated enums from
     fields the probes already read, so layout rot_mode='FOO' passed the
     full preflight and would have raised at L3 in Blender.)
  2. STATIC PROBES per layer over the spec JSONs the builder consumes (the consumed
     file list is also read from build_unit.py source: every spec(d, 'x') literal):
     declared-but-missing files/paths/names, malformed shapes, field TYPES and
     enum VALUES for every value Blender dereferences through a typed RNA/API
     argument (sound channel/start ints, render look against the vocabulary the
     preset's view transform offers, camera track/up/constraint vocabularies,
     world.color arity, members lists of names, ...), empty-dict spec files
     naming their missing keys, key
     sets validated
     against Blender storage semantics (sparse_keys.validate_keys: strictly
     increasing, gap > 0.01, float32-distinct, enum fields), node-socket arity
     (look component 0..2, no duplicate component), duplicate written channel
     (second write_keys clears the first curve), duplicate editable owner model
     (check_expect.owner_resolution_problems -- the 08:02 shape), unknown rig job.
  3. EXECUTION: kit/dryrun_build.run_spec executes the real layer functions against
     the recording fake bpy (float32 co, 0.01 insert/update merge, node arity), so
     dereferences the static probes did not model still fail by layer+key.
  4. EXPECTATIONS: kit/selftest_checks.run proves build_unit.verify's expectations
     (composition/camera/hide/fades) and the census gates (builder_resolution,
     placement, fonts) on the reference and against known-bads.
Out of scope: Blender evaluation itself (depsgraph, render), spec content fixes, and
present-but-wrong picture values (roundtrip/compare own those). A green preflight
means admission should not discover a layer failure; it does not prove the film.

Usage:
  python3 kit/preflight_build.py SPEC_DIR [--json]  # exit 1 on any problem
  python3 kit/preflight_build.py --selftest         # live U1+U2 pass; known-bads fail
  python3 kit/preflight_build.py --ci               # selftest (CI gate, kit/ci.py)
Run it before every GEN admission, after the last spec/kit edit:
  python3 kit/preflight_build.py unit2-build/spec
"""
import ast
import copy
import json
import math
import os
import re
import shutil
import sys
import tempfile

KIT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KIT)
sys.path.insert(0, KIT)
import check_expect as X      # noqa: E402
import sparse_keys as SK      # noqa: E402
import spec_eval as E         # noqa: E402
import asset_place as AP      # noqa: E402  (KIT-TEXT-FACING plan oracle)

# Every layer's Blender-only failure modes, and which probe below covers each.
# Keys are checked for set equality against build_unit.py + dryrun_build.py source.
FAILURE_MODES = {
    'L0_render': ['declared-but-missing spec key (scene_props 07:00)',
                  'malformed render/world/marker shape or typed field (look enum value under the preset view transform, world.color arity, exposure/gamma/film_transparent/name)',
                  'render_preset PRESET enum value outside RNA vocabulary (engine/device/pixel_filter_type/view_transform)'],
    'L1_sets': ['declared-but-missing library file/collection',
                'rigid mover root not in layout', 'dictionary asset/control missing',
                'control key set merges in Blender storage',
                'layout rot_mode outside Object.rotation_mode vocabulary (place_like)'],
    'L2_assets': ['declared-but-missing library file/collection',
                  'duplicate editable owner from per-group overrides (08:02)',
                  'procedural spec/stroke/reveal keys missing or merging'],
    'L3_desk_words': ['desk-words declaration malformed or library missing',
                      'word root not in layout', 'glint key set merges',
                      'desk-word root rot_mode missing/outside vocabulary (place_like)'],
    'L2c_arrows': ['arrows/leaders/boats_map spec malformed, TODO unfilled, or hub fill missing/mismatched '
                   '(arrow_layer.plan_layer refuses by name; zero map arrows only inside a chunk scope)',
                   'arrow material absent from assets library or ambiguous in shot (explicit link, then resolve)',
                   'arrow-built object name already in shot / leader target missing'],
    'L4_anim': ['owner/owner_kind/path/index malformed',
                'key set merges in float32/0.01 storage (09:34 class)',
                'duplicate written channel silently clears the first curve '
                '(owner_kind-resolved identity; DATA collides via exposed property)',
                'static channel assigns a number to an enum attribute by path'],
    'L4b_hide': ['hide layer missing/duplicated/malformed', 'hide plan unbuildable'],
    'L5_look': ['node socket arity: component outside 0..2 (Combine Color RGB)',
                'duplicate look component', 'key set merges in storage',
                'extend outside CONSTANT|LINEAR extrapolation vocabulary'],
    'L5b_fades': ['fades spec invalid', 'control/member name undeclared',
                  'fade span outside render range'],
    'L6_camera': ['camera/rig shape malformed or track/up/constraint enum value '
                  'outside the rig vocabulary (constraint typo falls through to TRACK_TO)',
                  'dolly/aim key set merges after percent scaling (09:34)'],
    'L6b_rigs': ['unknown rig job (builder fails closed)', 'rig spec/name missing',
                 'pencil modifier/function_type/mapping_end enum value outside '
                 'vocabulary, or rig field shape malformed'],
    'L6d_camera_children': ['camera/arrow child missing or not editable (refuses by name)'],
    'L6e_facing': ['facing declaration wrong method / missing, duplicate or non-FONT object / '
                   'census engraved or label omitted / anim rotation also keyed (asset_place.facing_plan)'], 
    'L6c_grid': ['grid occurrence fails kit proof (grid_asset.check_occurrences)',
                 'kit/assets/grid.blend stale: linked collection/node group/material missing (link_asset asserts)',
                 'hub not translation-only / camera missing for screen-width modifier'],
    'L7_sound': ['strip shape malformed or channel/start not ints (new_sound typed args)',
                'declared-but-missing sound file'],
    'verify': ['composition/camera/hide/fades expectation wrong or unproven',
               'builder-resolved name not exactly one ID in its library census',
               'placement/font census gate'],
}
# Every top-level build_unit function that is NOT a layer, named explicitly
# (REV-SYS-GEN-LAYER-PREFLIGHT: a name pattern for layers lets the next spelling
# escape; classification is exhaustive instead). A new helper is added here in
# the same edit that defines it; a new layer gets a FAILURE_MODES row + a
# dryrun run_layer() instead. Stale entries here fail by name too.
NON_LAYER_FUNCTIONS = {
    'main', 'log', 'R', 'spec', 'write_keys', 'fcurve', 'place_like', 'lkeys',
    'local_obj', '_has_local', '_resolve_value', '_static_source', 'dash_spec',
    'hide_plan', 'hide_carrier', 'verify_hide', 'verify_fades', 'verify_facing', 'exposed_param',
    'look_groups',
    '_look_attr', 'ensure_look_input', 'verify_pencil', 'verify_dash',
    'arrow_material_names', 'L2c_link_arrow_materials',
    'selftest_info',   # KIT-SELFTEST-CHECKS-OFF-BLENDER: selftest_checks as information beside the build
}
# main() dispatch allowlists: bare builtin calls and attribute calls that are
# not layer dispatch. Anything else called from main() is a layer (classified
# above) or unclassified dispatch and fails closed by name.
MAIN_BUILTIN_CALLS = {'dict', 'len', 'open', 'print', 'sorted'}
MAIN_ATTRIBUTE_CALLS = {
    'E.refuse_placeholder', 'bpy.ops.wm.read_factory_settings',
    'bpy.ops.wm.save_as_mainfile', 'ci.check_fresh', 'hashlib.sha256',
    'json.dumps', 'os.listdir', 'os.path.basename', 'os.path.join',
    'os.path.relpath', 'selftest_checks.run', 'sys.argv.index',
    'AL.verify_layer', 'argv.index', 'chunk_scope.parse_range', 'chunk_scope.scope_spec',
    'chunk_scope.default_dump',
    # method calls on values (root is not a module name)
    'endswith', 'startswith', 'join', 'read', 'hexdigest',
}
COMPUTED_DISPATCH = {'getattr', 'eval', 'exec', 'globals', 'locals', 'vars',
                     '__import__'}

# Enum vocabularies for spec fields the builder assigns to Blender RNA / rig
# dispatch (REV-SYS-GEN-LAYER-PREFLIGHT-2: string type alone let look='FOO',
# track/up='FOO' pass the full preflight; the dryrun fake stores any string).
# view_settings.look is a DYNAMIC enum: the items Blender offers depend on the
# view transform already set when L0 assigns it, and L0 sets that from
# kit/render_preset.PRESET first. The bundled OCIO config
# (blender-4.3.2/4.3/datafiles/colormanagement/config.ocio) declares contrast
# looks only for Filmic (bare names), AgX and False Color (prefixed names);
# under the preset's Standard transform the only assignable look is 'None'
# (both live specs). A preset view transform with no declared vocabulary here
# fails closed by name -- declare its looks before admitting, never guess.
LOOKS_BY_VIEW_TRANSFORM = {
    'Standard': ('None',),
    'Filmic': ('None', 'Very Low Contrast', 'Low Contrast',
               'Medium Low Contrast', 'Medium Contrast',
               'Medium High Contrast', 'High Contrast', 'Very High Contrast'),
    'AgX': ('None', 'AgX - Punchy', 'AgX - Greyscale',
            'AgX - Very Low Contrast', 'AgX - Low Contrast',
            'AgX - Medium Low Contrast', 'AgX - Base Contrast',
            'AgX - Medium High Contrast', 'AgX - High Contrast',
            'AgX - Very High Contrast'),
    'False Color': ('None', 'False Color - Punchy', 'False Color - Greyscale',
                    'False Color - Very Low Contrast',
                    'False Color - Low Contrast',
                    'False Color - Medium Low Contrast',
                    'False Color - Base Contrast',
                    'False Color - Medium High Contrast',
                    'False Color - High Contrast',
                    'False Color - Very High Contrast'),
    'Raw': ('None',),
    'Khronos PBR Neutral': ('None',),
}
# Track To / Damped Track track_axis and Track To up_axis RNA enums
# (Blender constraint track_axis/up_axis items); kit/rigs.camera_rig assigns
# rig track/up to them. constraint is the rig's own dispatch vocabulary:
# anything but DAMPED_TRACK silently builds TRACK_TO, so a typo is a wrong
# rig, not an error -- only the two declared values may appear.
TRACK_AXES = ('TRACK_X', 'TRACK_Y', 'TRACK_Z',
              'TRACK_NEGATIVE_X', 'TRACK_NEGATIVE_Y', 'TRACK_NEGATIVE_Z')
UP_AXES = ('UP_X', 'UP_Y', 'UP_Z')
CAMERA_CONSTRAINTS = ('TRACK_TO', 'DAMPED_TRACK')
# Object.rotation_mode RNA items; place_like assigns layout rot_mode at L1/L3
# (REV-SYS-GEN-LAYER-PREFLIGHT-3: rot_mode='FOO' on a desk-word root passed
# the full preflight because the enum enumeration was drawn from fields the
# probes already read, not from builder consumption).
ROTATION_MODES = ('XYZ', 'XZY', 'YXZ', 'YZX', 'ZXY', 'ZYX',
                  'AXIS_ANGLE', 'QUATERNION')
# F-curve modifiers the pencil rig actually builds (kit/rigs.gen: GENERATOR
# gets coefficients, anything else is treated as Built-in Function and read
# for function_type/amplitude/... -- an ENVELOPE/CYCLES spec would die there,
# so the consumed vocabulary is these two, not every FModifier type).
FCURVE_MODIFIERS = ('GENERATOR', 'FNGENERATOR')
# FModifierFunctionGenerator.function_type items (Blender rna_fcurve.c).
FUNCTION_TYPES = ('SIN', 'COS', 'TAN', 'SQRT', 'LN', 'SINC')
EXTRAPOLATIONS = ('CONSTANT', 'LINEAR')
OWNER_KINDS = ('OBJECT', 'DATA', 'MATERIAL', 'SHAPE_KEY')
# render_preset.PRESET enum values, assigned to RNA in apply() at L0.
PRESET_VOCAB = {
    'engine': ('CYCLES', 'BLENDER_EEVEE_NEXT', 'BLENDER_WORKBENCH'),
    'device': ('CPU', 'GPU'),
    'pixel_filter_type': ('BOX', 'GAUSSIAN', 'BLACKMAN_HARRIS'),
    'view_transform': tuple(LOOKS_BY_VIEW_TRANSFORM),
}

# ------------------------------------------------------- enum consumption
# REV-SYS-GEN-LAYER-PREFLIGHT-3 re-scope: enumerate enum assignments and
# dispatch MECHANICALLY from builder consumption -- AST over build_unit.py
# plus every kit module it transitively imports -- instead of from the
# fields the static probes happen to read. Every attribute assignment in
# those modules is classified: an enum attribute (ENUM_ATTRS, with the
# vocabulary and the probe/validator that checks the spec value) or a named
# non-enum attribute (NON_ENUM_ATTRS). An enum assignment site is allowed
# only in the (module, attribute, right-hand-side shape) forms ENUM_SITES
# declares; a new attribute, a new site shape, a literal outside the
# vocabulary, a computed setattr/getattr outside the named sites, a .new()
# type argument outside its receiver vocabulary, or a dispatch comparison
# on an unclassified spec field fails closed by name. Stale table entries
# fail too, so the tables cannot drift from the code they classify.
_LIT = ('literal',)
ENUM_ATTRS = {
    # attr: (vocabulary, where the spec value is validated)
    'rotation_mode': (ROTATION_MODES, 'layout rot_mode, _probe_L1'),
    'look': (tuple(v for vs in LOOKS_BY_VIEW_TRANSFORM.values() for v in vs),
             'render.look under preset view transform, _probe_L0'),
    'track_axis': (TRACK_AXES, 'camera.rig.track, _probe_L6; facing TRACK_Z literal, _probe_L6e'),
    'up_axis': (UP_AXES, 'camera.rig.up, _probe_L6'),
    'function_type': (FUNCTION_TYPES, 'pencil heading/tilt, _probe_L6b'),
    'interpolation': (SK.INTERPOLATIONS, 'sparse_keys.validate_keys'),
    'handle_left_type': (SK.HANDLE_TYPES, 'sparse_keys.validate_keys'),
    'handle_right_type': (SK.HANDLE_TYPES, 'sparse_keys.validate_keys'),
    'easing': (SK.EASINGS, 'sparse_keys.validate_keys'),
    'extrapolation': (EXTRAPOLATIONS, 'anim/look extend, _probe_L4/_probe_L5'),
    'engine': (PRESET_VOCAB['engine'], 'render_preset.PRESET, _probe_L0'),
    'device': (PRESET_VOCAB['device'], 'render_preset.PRESET, _probe_L0'),
    'pixel_filter_type': (PRESET_VOCAB['pixel_filter_type'],
                          'render_preset.PRESET, _probe_L0'),
    'view_transform': (PRESET_VOCAB['view_transform'],
                       'render_preset.PRESET, _probe_L0'),
    # Literal-only enum attributes: code constants, never spec values. A
    # non-literal right-hand side at these sites is unclassified.
    'attribute_type': (('GEOMETRY', 'OBJECT', 'INSTANCER', 'VIEW_LAYER'),
                       'code literal only'),
    'data_type': (('FLOAT', 'INT', 'FLOAT_VECTOR', 'FLOAT_COLOR', 'BYTE_COLOR',
                   'BOOLEAN', 'FLOAT2', 'INT8', 'INT32_2D', 'QUATERNION',
                   'FLOAT4X4'), 'code literal only'),
    'dimensions': (('2D', '3D'), 'code literal only'),
    'domain': (('POINT', 'EDGE', 'FACE', 'CORNER', 'CURVE', 'SPLINE',
                'INSTANCE', 'LAYER'), 'code literal only'),
    'id_type': (('SCENE', 'LIBRARY', 'OBJECT', 'MATERIAL', 'TEXTURE',
                 'WORLD', 'CAMERA', 'LIGHT', 'MESH', 'CURVE', 'ACTION',
                 'NODETREE', 'KEY'), 'code literal only'),
    'instance_type': (('NONE', 'VERTS', 'FACES', 'COLLECTION'),
                      'code literal only'),
    'mode': (('LENGTH', 'FACTOR', 'POLYNOMIAL', 'FACTORISED'),
             'code literal only (trim-curve / generator mode)'),
    'operation': (('ADD', 'SUBTRACT', 'MULTIPLY', 'DIVIDE', 'CEIL',
                   'MINIMUM', 'MAXIMUM', 'LESS_THAN', 'GREATER_THAN',
                   'SIGN', 'COMPARE', 'SMOOTH_MIN', 'SMOOTH_MAX', 'ROUND',
                   'FLOOR', 'MODULO', 'WRAP', 'SNAP', 'PINGPONG', 'SINE',
                   'COSINE', 'TANGENT', 'ARCSINE', 'ARCCOSINE',
                   'ARCTANGENT', 'ARCTAN2', 'SINH', 'COSH', 'TANH',
                   'POWER', 'LOGARITHM', 'SQRT', 'INVERSE_SQRT', 'ABSOLUTE',
                   'EXPONENT', 'RADIANS', 'DEGREES', 'MULTIPLY_ADD',
                   'TRUNCATE'), 'code literal / ink_dash.m call sites only'),
    'threads_mode': (('AUTO', 'FIXED'), 'code literal only'),
    # Driver type (assignment, literal) and keyframe type (setattr in
    # sparse_keys.put, validated by validate_keys): one attribute name, two
    # RNA enums, vocabulary is the union and sites are pinned below.
    'type': (('AVERAGE', 'SCRIPTED', 'SUM', 'MIN', 'MAX', 'SINGLE_PROP')
             + SK.KEYFRAME_TYPES,
             'code literal / sparse_keys.validate_keys'),
}
# Allowed enum-assignment sites: (module, attr) -> right-hand-side shapes.
# Shapes: ('literal',) code constant in vocabulary; ('field', name) spec
# subscript/.get of that field; ('name', var) that variable;
# ('guarded', field) ternary guarded by membership in a literal tuple.
ENUM_SITES = {
    ('build_unit', 'rotation_mode'): {('field', 'rot_mode')},
    ('build_unit', 'look'): {('field', 'look')},
    ('rigs', 'track_axis'): {('field', 'track')},
    ('asset_place', 'track_axis'): {_LIT},
    ('rigs', 'up_axis'): {('field', 'up')},
    ('rigs', 'function_type'): {('field', 'function_type')},
    ('build_unit', 'interpolation'): {('field', 'ipo')},
    ('sparse_keys', 'interpolation'): {('field', 'ipo')},
    ('asset_place', 'interpolation'): {_LIT, ('name', 'interpolation')},
    ('fades', 'interpolation'): {_LIT},
    ('ink_dash', 'interpolation'): {_LIT},
    ('build_unit', 'handle_left_type'): {_LIT, ('guarded', 'h1')},
    ('build_unit', 'handle_right_type'): {_LIT, ('guarded', 'h2')},
    ('sparse_keys', 'handle_left_type'): {('field', 'h1')},
    ('sparse_keys', 'handle_right_type'): {('field', 'h2')},
    ('asset_place', 'handle_left_type'): {_LIT},
    ('asset_place', 'handle_right_type'): {_LIT},
    ('fades', 'handle_left_type'): {_LIT},
    ('fades', 'handle_right_type'): {_LIT},
    ('ink_dash', 'handle_left_type'): {_LIT},
    ('ink_dash', 'handle_right_type'): {_LIT},
    ('rigs', 'handle_left_type'): {_LIT},
    ('rigs', 'handle_right_type'): {_LIT},
    ('build_unit', 'extrapolation'): {('name', 'extend')},
    ('sparse_keys', 'extrapolation'): {('field', 'extrapolation')},
    ('asset_place', 'extrapolation'): {_LIT},
    ('fades', 'extrapolation'): {_LIT},
    ('ink_dash', 'extrapolation'): {_LIT},
    ('rigs', 'extrapolation'): {_LIT},
    ('render_preset', 'engine'): {('field', 'engine')},
    ('render_preset', 'device'): {('field', 'device')},
    ('render_preset', 'pixel_filter_type'): {('field', 'pixel_filter_type')},
    ('render_preset', 'view_transform'): {('field', 'view_transform')},
    ('render_preset', 'threads_mode'): {_LIT},
    ('build_unit', 'attribute_type'): {_LIT},
    ('fades', 'attribute_type'): {_LIT},
    ('ink_dash', 'data_type'): {_LIT},
    ('ink_dash', 'dimensions'): {_LIT},
    ('rigs', 'dimensions'): {_LIT},
    ('ink_dash', 'domain'): {_LIT},
    ('fades', 'id_type'): {_LIT},
    ('rigs', 'id_type'): {_LIT},
    ('asset_place', 'instance_type'): {_LIT},
    ('ink_dash', 'mode'): {_LIT},
    ('rigs', 'mode'): {_LIT},
    ('build_unit', 'operation'): {_LIT},
    ('fades', 'operation'): {_LIT},
    ('ink_dash', 'operation'): {('name', 'op')},
    ('fades', 'type'): {_LIT},
    ('rigs', 'type'): {_LIT},
    ('sparse_keys', 'type'): {('field', 'type')},
    ('sparse_keys', 'easing'): {('field', 'easing')},
}
# Every other attribute assigned in the builder modules, named: numeric,
# string-name, bool, ID-reference or plain-Python attributes. A new
# assigned attribute is unclassified until it is named here or in
# ENUM_ATTRS with its vocabulary and validator.
NON_ENUM_ATTRS = {
    'EPS', 'action', 'amplitude', 'attribute_name', 'back', 'camera', 'materials',
    'clip_end', 'clip_start', 'co', 'collections', 'color',
    'data_path', 'default_value', 'exposure', 'filepath', 'film_transparent',
    'filter_width', 'fps', 'frame_end', 'frame_start', 'gamma',
    'handle_left', 'handle_right', 'hide_render', 'id',
    'instance_collection', 'is_system_override', 'lens', 'location',
    'matrix_parent_inverse', 'matrix_world', 'max_bounces', 'name',
    'node_group', 'offset_factor', 'parent', 'period', 'phase_multiplier',
    'phase_offset', 'poly_order', 'resolution_percentage', 'resolution_u',
    'resolution_x', 'resolution_y', 'rotation_euler', 'samples', 'scale',
    'sensor_width', 'shift_x', 'shift_y', 'target', 'threads',
    'transparent_max_bounces', 'use_adaptive_sampling', 'use_additive',
    'use_clamp', 'use_curve_follow', 'use_curve_radius', 'use_denoising',
    'use_dof', 'use_fixed_location', 'use_motion_blur', 'use_nodes',
    'use_path', 'use_persistent_data', 'use_target_z', 'value_offset',
    'volume', 'world',
}
# Dispatch on a spec field (comparison / dict-literal subscript): field ->
# (vocabulary or None, validator). None = special-case comparison where
# other values are legitimate (channel path, layout type/group/name...);
# the field is still classified, so a comparison on a NEW field fails
# closed until someone decides which kind it is. A literal outside a
# declared vocabulary fails by name.
DISPATCH_FIELDS = {
    'owner_kind': (OWNER_KINDS, '_probe_L4'),
    'ipo': (SK.INTERPOLATIONS, 'sparse_keys.validate_keys'),
    'h1': (SK.HANDLE_TYPES, 'sparse_keys.validate_keys'),
    'h2': (SK.HANDLE_TYPES, 'sparse_keys.validate_keys'),
    'job': (('U1-PENCIL-PATH',), '_probe_L6b, unknown job fails closed'),
    'kind': (('exit', 'enter', 'rail', 'map', 'history', 'label', 'engraved'),
             'fades.check_spec / rig declaration; arrow kind set by arrow_layer.plan_arrows; '
             'facing census kind, asset_place.facing_plan'),
    'layer': (('facing',), 'facing declaration layer, asset_place.facing_plan'),
    'method': (None, 'facing declaration method, exact canonical sentence in asset_place.facing_plan'),
    'curve': (('smoothstep', 'bezier_flat'), 'fades.check_spec'),
    'timing': (('episode',), 'arrow_layer overlap episodes refuse by name'),
        'constraint': (CAMERA_CONSTRAINTS + ('STRETCH_TO',),
                   '_probe_L6; leader Stretch To checked in arrow_layer.plan_leaders'),
    'modifier': (FCURVE_MODIFIERS, '_probe_L6b'),
    'decision': (('omit',), 'check_expect.desk_words_plan fails closed'),
    'members': (('children_recursive',), 'fades.check_spec (or a name list)'),
    'property': (('sz_fade',), 'fades.check_spec'),
    'schema': (('sz-fades/1',), 'fades.check_spec'),
    'path': (None, 'channel/fade path special cases; other paths legitimate'),
    'type': (None, 'layout/census type special cases'),
    'group': (None, 'layout group special cases'),
    'parent': (None, 'layout parent special cases'),
    'name': (None, 'name special cases'),
    'filepath': (None, 'font filepath special case'),
    'verdict': (None, 'selftest/CI verdict, internal'),
}
# Dispatch on a bpy object attribute (read-only RNA): attr -> vocabulary
# or None (special case). A literal outside the vocabulary is a typo that
# would silently never match.
ATTRIBUTE_DISPATCH = {
    'type': ('CAMERA', 'EMPTY', 'FOLLOW_PATH', 'POLY', 'COMPOSITE',
             'MIX_RGB', 'ALPHAOVER', 'MIX', 'OUTPUT_MATERIAL', 'R_LAYERS',
             'FONT', 'DAMPED_TRACK'),
    'track_axis': TRACK_AXES,
    'bl_idname': ('ShaderNodeAttribute', 'ShaderNodeCombineColor',
                  'ShaderNodeMath'),
    'attribute_type': ENUM_ATTRS['attribute_type'][0],
    'instance_type': ENUM_ATTRS['instance_type'][0],
    'operation': ENUM_ATTRS['operation'][0],
    'data_path': None, 'name': None, 'filepath': None,
    'attr': None, 'id': None, 'module': None,
}
# .new() calls whose argument is an RNA type: receiver attribute ->
# (type-argument index, vocabulary, allowed non-literal shape or None).
NEW_TYPE_RECEIVERS = {
    'constraints': (0, ('FOLLOW_PATH', 'TRACK_TO', 'DAMPED_TRACK'), None),
    'splines': (0, ('POLY', 'BEZIER', 'NURBS'), None),
    'nodes': (0, None, None),          # node class name, literal only
    'curves': (1, ('CURVE', 'SURFACE', 'FONT'), None),
    'node_groups': (1, ('GeometryNodeTree', 'ShaderNodeTree',
                        'CompositorNodeTree'), None),
    # modifiers: 1 arg = F-curve modifier type (pencil spec field),
    # 2 args = object modifier (name, type), literal only.
    'modifiers': (None, None, ('field', 'modifier')),
}
# .new() receivers whose arguments are names/paths/sockets, not enum types.
NEW_NAME_RECEIVERS = {'actions', 'cameras', 'collections', 'fcurves',
                      'links', 'objects', 'timeline_markers', 'variables',
                      'worlds'}
# Computed setattr/getattr/hasattr sites, named with their reason; any
# other computed attribute access in the builder modules is unclassified.
COMPUTED_ATTR_SITES = {
    ('build_unit', 'L4_anim'):
        'static channel setattr by spec path; value numeric-validated and '
        'enum final component refused in _probe_L4',
    ('rigs', 'expose_data_channel'):
        'getattr by data path component, read-only',
    ('sparse_keys', 'put'):
        'setattr over the literal key-field tuple, validate_keys vocabularies',
}
# Literal getattr/hasattr names that are neither enum nor assigned attrs.
GETATTR_ATTRS = {'children_recursive', 'data_path', 'in_out',
                 'is_active_output', 'library', 'override_library',
                 'reference', 'shape_keys', 'use_nodes', 'users_collection',
                 '__len__', 'get',
                 # ci._docstring_ids reads ast node .value (plain Python,
                 # not an RNA enum); unclassified it failed enum
                 # consumption in the Dec 25 19:36 snapshot CI and live
                 # (U3-PREFLIGHT-SELFTEST-FAIL, Dec 26 2026).
                 'value'}
# Keyword arguments that are RNA enums (interface.new_socket).
KW_ENUM_ARGS = {
    'in_out': ('INPUT', 'OUTPUT'),
    'socket_type': ('NodeSocketGeometry', 'NodeSocketFloat', 'NodeSocketInt',
                    'NodeSocketMaterial', 'NodeSocketBool',
                    'NodeSocketVector', 'NodeSocketColor', 'NodeSocketString',
                    'NodeSocketRotation', 'NodeSocketMatrix',
                    'NodeSocketObject', 'NodeSocketImage',
                    'NodeSocketCollection', 'NodeSocketTexture',
                    'NodeSocketBundle', 'NodeSocketClosure'),
}


def _builder_modules():
    """Kit modules build_unit transitively imports, read mechanically from
    source (literal imports at any level). A computed import of a kit
    module cannot be enumerated and is reported by enum_consumption."""
    seen, stack = {}, ['build_unit']
    while stack:
        mod = stack.pop()
        if mod in seen:
            continue
        path = os.path.join(KIT, mod + '.py')
        if not os.path.isfile(path):
            continue
        seen[mod] = open(path).read()
        try:
            tree = ast.parse(seen[mod])
        except SyntaxError:
            continue
        for n in ast.walk(tree):
            names = []
            if isinstance(n, ast.Import):
                names = [a.name.split('.')[0] for a in n.names]
            elif isinstance(n, ast.ImportFrom) and n.module:
                names = [n.module.split('.')[0]]
            elif isinstance(n, ast.Call) and n.args \
                    and isinstance(n.args[0], ast.Constant) \
                    and isinstance(n.args[0].value, str) \
                    and ((isinstance(n.func, ast.Name)
                          and n.func.id == '__import__')
                         or (isinstance(n.func, ast.Attribute)
                             and n.func.attr == 'import_module')):
                names = [n.args[0].value.split('.')[0]]
            stack += [x for x in names if x not in seen]
    return seen


def _field_of(node, varmap):
    """Spec field a node reads: x['f'], x.get('f'), or a variable assigned
    from one of those in the same function. Else None."""
    if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant) \
            and isinstance(node.slice.value, str):
        return node.slice.value
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) \
            and node.func.attr == 'get' and node.args \
            and isinstance(node.args[0], ast.Constant) \
            and isinstance(node.args[0].value, str):
        return node.args[0].value
    if isinstance(node, ast.Name):
        return varmap.get(node.id)
    return None


def _rhs_shape(node, varmap):
    """(shape, literal-or-None) for an enum assignment right-hand side."""
    if isinstance(node, ast.Constant):
        return _LIT, node.value
    f = _field_of(node, varmap)
    if f is not None:
        return ('field', f), None
    if isinstance(node, ast.Name):
        return ('name', node.id), None
    if isinstance(node, ast.IfExp):
        # guarded ternary: value if field in (literals) else literal
        t = node.test
        if isinstance(t, ast.Compare) and len(t.ops) == 1 \
                and isinstance(t.ops[0], ast.In) and len(t.comparators) == 1:
            f = _field_of(t.left, varmap)
            comp = t.comparators[0]
            if f is not None and _field_of(node.body, varmap) == f \
                    and isinstance(comp, (ast.Tuple, ast.List)) and comp.elts \
                    and all(isinstance(e, ast.Constant)
                            and isinstance(e.value, str) for e in comp.elts) \
                    and isinstance(node.orelse, ast.Constant):
                return ('guarded', f), tuple(e.value for e in comp.elts)
    return ('expr', type(node).__name__), None


def enum_consumption(sources=None):
    """(sites, problems): every enum assignment / dispatch site in the
    builder modules, classified against ENUM_ATTRS / ENUM_SITES /
    NON_ENUM_ATTRS / DISPATCH_FIELDS (see the table comment). sources is
    {module: source text} for selftest mutations; default reads the live
    transitive builder modules. Fail closed: anything unclassified is a
    named problem, never silently skipped."""
    if sources is None:
        sources = _builder_modules()
    probs, sites = [], []
    seen_attrs, seen_sites, seen_dispatch = set(), set(), set()
    seen_attr_dispatch = set()
    for mod in sorted(sources):
        try:
            tree = ast.parse(sources[mod])
        except SyntaxError as e:
            probs.append('%s.py unparseable, enum consumption unknown: %s'
                         % (mod, e))
            continue
        # Module-level string/tuple constants (KINDS, PROP, _AUTO, ...).
        consts = {}
        for n in tree.body:
            if isinstance(n, ast.Assign) and len(n.targets) == 1 \
                    and isinstance(n.targets[0], ast.Name):
                v = n.value
                if isinstance(v, ast.Constant) and isinstance(v.value, str):
                    consts[n.targets[0].id] = (v.value,)
                elif isinstance(v, (ast.Tuple, ast.List)) and v.elts and all(
                        isinstance(e, ast.Constant)
                        and isinstance(e.value, str) for e in v.elts):
                    consts[n.targets[0].id] = tuple(e.value for e in v.elts)

        def literal_set(node):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                return (node.value,)
            if isinstance(node, (ast.Tuple, ast.List, ast.Set)) and node.elts \
                    and all(isinstance(e, ast.Constant)
                            and isinstance(e.value, str) for e in node.elts):
                return tuple(e.value for e in node.elts)
            if isinstance(node, ast.Name) and node.id in consts:
                return consts[node.id]
            return None

        # Per-function variable -> spec field tracing, and loop-variable ->
        # literal tuple (sparse_keys.put setattr over key fields).
        def function_maps(fn):
            varmap, loopmap, recvmap = {}, {}, {}
            for n in ast.walk(fn):
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) \
                        and n is not fn:
                    continue
                if isinstance(n, ast.Assign) and len(n.targets) == 1:
                    tg, val = n.targets[0], n.value
                    pairs = [(tg, val)]
                    if isinstance(tg, (ast.Tuple, ast.List)) \
                            and isinstance(val, (ast.Tuple, ast.List)) \
                            and len(tg.elts) == len(val.elts):
                        pairs = list(zip(tg.elts, val.elts))
                    for t, v in pairs:
                        if not isinstance(t, ast.Name):
                            continue
                        f = _field_of(v, varmap)
                        if f is not None:
                            varmap[t.id] = f
                        if isinstance(v, ast.Attribute):
                            # receiver alias: N = nt.nodes, Lk = nt.links
                            recvmap[t.id] = v.attr
                elif isinstance(n, ast.For) and isinstance(n.target, ast.Name):
                    lits = literal_set(n.iter)
                    if lits:
                        loopmap[n.target.id] = lits
            return varmap, loopmap, recvmap

        def check_assignment(attr, value, fn_name, varmap, line):
            seen_attrs.add(attr)
            if attr in NON_ENUM_ATTRS and attr not in ENUM_ATTRS:
                return
            if attr not in ENUM_ATTRS:
                probs.append('%s.py:%d attribute %s assigned but unclassified: '
                             'an enum attribute needs ENUM_ATTRS vocabulary + '
                             'validator, a non-enum attribute needs naming in '
                             'NON_ENUM_ATTRS' % (mod, line, attr))
                return
            vocab, validator = ENUM_ATTRS[attr]
            shape, lit = _rhs_shape(value, varmap)
            seen_sites.add((mod, attr))
            sites.append('%s.%s <- %s (%s)' % (mod, attr, shape, validator))
            if shape not in ENUM_SITES.get((mod, attr), set()):
                probs.append('%s.py:%d enum assignment %s from %s is an '
                             'unclassified site: declare it in ENUM_SITES '
                             'with its validator (%s)'
                             % (mod, line, attr, shape, validator))
            if shape == _LIT and lit not in vocab:
                probs.append('%s.py:%d enum assignment %s = %r outside '
                             'vocabulary %s' % (mod, line, attr, lit, vocab))
            if shape[0] == 'guarded' and lit is not None \
                    and not set(lit) <= set(vocab):
                probs.append('%s.py:%d guarded enum assignment %s guard %r '
                             'outside vocabulary %s'
                             % (mod, line, attr, lit, vocab))

        def check_dispatch(field, lits, line, attr_dispatch=False):
            table = ATTRIBUTE_DISPATCH if attr_dispatch else DISPATCH_FIELDS
            (seen_attr_dispatch if attr_dispatch else seen_dispatch).add(field)
            if field not in table:
                probs.append('%s.py:%d dispatch on unclassified %s %r: '
                             'declare its vocabulary/validator in %s'
                             % (mod, line,
                                'attribute' if attr_dispatch else 'spec field',
                                field,
                                'ATTRIBUTE_DISPATCH' if attr_dispatch
                                else 'DISPATCH_FIELDS'))
                return
            entry = table[field]
            vocab = entry if attr_dispatch else entry[0]
            if vocab is not None and lits is not None \
                    and not set(lits) <= set(vocab):
                probs.append('%s.py:%d dispatch on %r against %r outside '
                             'vocabulary %s' % (mod, line, field, lits, vocab))

        def targets(tg, val):
            if isinstance(tg, ast.Attribute):
                yield tg.attr, val
            elif isinstance(tg, (ast.Tuple, ast.List)):
                if isinstance(val, (ast.Tuple, ast.List)) \
                        and len(val.elts) == len(tg.elts):
                    for a, b in zip(tg.elts, val.elts):
                        yield from targets(a, b)
                else:
                    for a in tg.elts:
                        yield from targets(a, val)

        def visit(node, fn_name, varmap, loopmap, recvmap=None):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                vm, lm, rm = function_maps(node)
                # nested functions close over the enclosing scope's aliases
                vm = {**varmap, **vm}
                lm = {**loopmap, **lm}
                rm = {**(recvmap or {}), **rm}
                for child in node.body:
                    visit(child, node.name, vm, lm, rm)
                return
            if isinstance(node, ast.Match):
                probs.append('%s.py:%d match statement is unclassified '
                             'dispatch' % (mod, node.lineno))
            if isinstance(node, ast.Assign):
                for tg in node.targets:
                    for attr, val in targets(tg, node.value):
                        check_assignment(attr, val, fn_name, varmap,
                                         node.lineno)
            elif isinstance(node, (ast.AnnAssign, ast.AugAssign)) \
                    and node.value is not None:
                for attr, val in targets(node.target, node.value):
                    check_assignment(attr, val, fn_name, varmap, node.lineno)
            elif isinstance(node, ast.Compare) and len(node.ops) == 1 \
                    and isinstance(node.ops[0],
                                   (ast.Eq, ast.NotEq, ast.In, ast.NotIn)):
                left, right = node.left, node.comparators[0]
                pairs = [(left, right)]
                if isinstance(node.ops[0], (ast.Eq, ast.NotEq)):
                    pairs.append((right, left))
                for a, b in pairs:
                    lits = literal_set(b)
                    if lits is None:
                        continue
                    f = _field_of(a, varmap)
                    if f is not None:
                        check_dispatch(f, lits, node.lineno)
                        break
                    if isinstance(a, ast.Attribute):
                        check_dispatch(a.attr, lits, node.lineno,
                                       attr_dispatch=True)
                        break
            elif isinstance(node, ast.Subscript) \
                    and isinstance(node.value, ast.Dict) and node.value.keys \
                    and all(isinstance(k, ast.Constant)
                            and isinstance(k.value, str)
                            for k in node.value.keys):
                f = _field_of(node.slice, varmap)
                if f is not None:
                    check_dispatch(f, tuple(k.value for k in node.value.keys),
                                   node.lineno)
            if isinstance(node, ast.Call):
                f = node.func
                if isinstance(f, ast.Name) and f.id in (
                        'setattr', 'getattr', 'hasattr') and len(node.args) > 1:
                    name_arg = node.args[1]
                    if isinstance(name_arg, ast.Constant) \
                            and isinstance(name_arg.value, str):
                        attr = name_arg.value
                        if f.id == 'setattr' and len(node.args) > 2:
                            check_assignment(attr, node.args[2], fn_name,
                                             varmap, node.lineno)
                        elif attr not in ENUM_ATTRS \
                                and attr not in NON_ENUM_ATTRS \
                                and attr not in GETATTR_ATTRS:
                            probs.append('%s.py:%d %s of unclassified '
                                         'attribute %r'
                                         % (mod, node.lineno, f.id, attr))
                    elif isinstance(name_arg, ast.Name) \
                            and name_arg.id in loopmap:
                        for attr in loopmap[name_arg.id]:
                            # value reads the same field: k[f]
                            check_assignment(
                                attr,
                                ast.Subscript(
                                    value=ast.Name(id='k', ctx=ast.Load()),
                                    slice=ast.Constant(value=attr),
                                    ctx=ast.Load()),
                                fn_name, varmap, node.lineno)
                    elif (mod, fn_name) not in COMPUTED_ATTR_SITES:
                        probs.append('%s.py:%d computed %s is unclassified: '
                                     'name the site in COMPUTED_ATTR_SITES '
                                     'with its reason'
                                     % (mod, node.lineno, f.id))
                if isinstance(f, ast.Name) and (
                        f.id == '__import__'
                        or (isinstance(f, ast.Attribute)
                            and f.attr == 'import_module')):
                    if not (node.args and isinstance(node.args[0],
                                                     ast.Constant)):
                        probs.append('%s.py:%d computed import cannot be '
                                     'enumerated' % (mod, node.lineno))
                if isinstance(f, ast.Attribute) and f.attr == 'import_module' \
                        and not (node.args and isinstance(node.args[0],
                                                          ast.Constant)):
                    probs.append('%s.py:%d computed import cannot be '
                                 'enumerated' % (mod, node.lineno))
                if isinstance(f, ast.Attribute) and f.attr == 'new':
                    recv = f.value
                    # alias: N = nt.nodes / Lk = nt.links in the function
                    rname = recv.attr if isinstance(recv, ast.Attribute) \
                        else (recvmap or {}).get(recv.id) \
                        if isinstance(recv, ast.Name) else None
                    if rname in NEW_NAME_RECEIVERS:
                        pass
                    elif rname == 'modifiers':
                        if len(node.args) == 1:
                            shape, lit = _rhs_shape(node.args[0], varmap)
                            sites.append('%s.modifiers.new <- %s' % (mod, shape))
                            if shape != ('field', 'modifier'):
                                probs.append(
                                    '%s.py:%d f-curve modifiers.new type from '
                                    '%s is unclassified (pencil modifier '
                                    'field, _probe_L6b)'
                                    % (mod, node.lineno, shape))
                        elif len(node.args) == 2:
                            shape, lit = _rhs_shape(node.args[1], varmap)
                            if shape != _LIT:
                                probs.append(
                                    '%s.py:%d object modifiers.new type from '
                                    '%s is unclassified (literal only)'
                                    % (mod, node.lineno, shape))
                        else:
                            probs.append('%s.py:%d modifiers.new with %d args '
                                         'is unclassified'
                                         % (mod, node.lineno, len(node.args)))
                    elif rname in NEW_TYPE_RECEIVERS:
                        idx, vocab, _allowed = NEW_TYPE_RECEIVERS[rname]
                        arg = node.args[idx] if len(node.args) > idx else None
                        shape, lit = _rhs_shape(arg, varmap) if arg else (None, None)
                        sites.append('%s.%s.new <- %s' % (mod, rname, shape))
                        if shape != _LIT:
                            probs.append('%s.py:%d %s.new type from %s is '
                                         'unclassified (literal only)'
                                         % (mod, node.lineno, rname, shape))
                        elif vocab is not None and lit not in vocab:
                            probs.append('%s.py:%d %s.new type %r outside '
                                         'vocabulary %s'
                                         % (mod, node.lineno, rname, lit, vocab))
                    else:
                        probs.append('%s.py:%d .new() on unclassified '
                                     'receiver %r: declare it in '
                                     'NEW_TYPE_RECEIVERS or NEW_NAME_RECEIVERS'
                                     % (mod, node.lineno,
                                        ast.unparse(recv)[:40]))
                for kw in node.keywords:
                    if kw.arg in KW_ENUM_ARGS:
                        shape, lit = _rhs_shape(kw.value, varmap)
                        if shape != _LIT or lit not in KW_ENUM_ARGS[kw.arg]:
                            probs.append('%s.py:%d keyword %s=%r outside '
                                         'vocabulary %s (literal only)'
                                         % (mod, node.lineno, kw.arg,
                                            lit if shape == _LIT else shape,
                                            KW_ENUM_ARGS[kw.arg]))
            for child in ast.iter_child_nodes(node):
                visit(child, fn_name, varmap, loopmap, recvmap)

        visit(tree, '<module>', {}, {})
    # Stale tables: classification that no longer matches the code.
    for attr in sorted(set(ENUM_ATTRS) - seen_attrs):
        probs.append('ENUM_ATTRS names %s but no builder module assigns it '
                     '(stale classification)' % attr)
    for attr in sorted(NON_ENUM_ATTRS - seen_attrs):
        probs.append('NON_ENUM_ATTRS names %s but no builder module assigns '
                     'it (stale classification)' % attr)
    for site in sorted(set(ENUM_SITES) - seen_sites):
        probs.append('ENUM_SITES names %s.%s but no such assignment exists '
                     '(stale classification)' % site)
    for field in sorted(set(ATTRIBUTE_DISPATCH) - seen_attr_dispatch):
        probs.append('ATTRIBUTE_DISPATCH names %r but no builder module '
                     'dispatches on it (stale classification)' % field)
    for field in sorted(set(DISPATCH_FIELDS) - seen_dispatch):
        probs.append('DISPATCH_FIELDS names %r but no builder module '
                     'dispatches on it (stale classification)' % field)
    overlap = set(ENUM_ATTRS) & NON_ENUM_ATTRS
    for attr in sorted(overlap):
        probs.append('%s is both an enum and a non-enum attribute' % attr)
    return sites, probs


# ------------------------------------------------------------------ enumeration
def _tree(path):
    return ast.parse(open(path).read(), filename=path)


def _dotted(node):
    """'a.b.c' for an Attribute chain rooted at a Name, else the bare attr."""
    parts, x = [], node
    while isinstance(x, ast.Attribute):
        parts.append(x.attr)
        x = x.value
    if isinstance(x, ast.Name):
        parts.append(x.id)
        return '.'.join(reversed(parts))
    return parts[0] if parts else '?'


def layer_enumeration(build_src=None, dryrun_src=None):
    """(layers_in_main_order + ['verify'], problems) read mechanically from source.

    build_src/dryrun_src are source TEXT (selftest feeds mutated copies); default
    reads the live kit files. Classification is exhaustive, never a name pattern
    (REV-SYS-GEN-LAYER-PREFLIGHT): every top-level function in build_unit.py is
    a layer (FAILURE_MODES row, called from main(), executed by dryrun
    run_layer() with a literal name) or a named helper in NON_LAYER_FUNCTIONS.
    Any other spelling (L4c_extra, L8_new2, L8_New, async, nested, lambda),
    alias/helper/getattr/globals/eval dispatch in main(), an attribute call
    outside MAIN_ATTRIBUTE_CALLS, or a computed run_layer() name in dryrun
    fails closed by name -- the next layer cannot escape enumeration."""
    probs = []
    try:
        bt = ast.parse(build_src) if build_src is not None else _tree(os.path.join(KIT, 'build_unit.py'))
    except SyntaxError as e:
        return [], ['build_unit.py unparseable, layers cannot be enumerated: %s' % e]
    defined = {}
    for n in bt.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if n.name in defined:
                probs.append('top-level function %s defined twice in build_unit.py '
                             '(second definition shadows the first)' % n.name)
            defined[n.name] = n
    for name in sorted(set(NON_LAYER_FUNCTIONS) & set(FAILURE_MODES)):
        probs.append('%s is both a FAILURE_MODES layer and a named helper' % name)
    for name in sorted(set(NON_LAYER_FUNCTIONS) - set(defined)):
        probs.append('NON_LAYER_FUNCTIONS names %s, not defined in build_unit.py '
                     '(stale helper exclusion)' % name)
    unclassified = sorted(set(defined) - set(FAILURE_MODES) - NON_LAYER_FUNCTIONS)
    for name in unclassified:
        probs.append('top-level function %s in build_unit.py is unclassified: a layer '
                     'needs a FAILURE_MODES row + dryrun run_layer(), a helper needs '
                     'naming in NON_LAYER_FUNCTIONS' % name)
    main = defined.get('main')
    if main is None:
        return [], probs + ['build_unit.py: no main() to enumerate layers from']
    # Aliases bound in main(): alias = <defined function> (also walrus/annotated).
    alias = {}
    for n in ast.walk(main):
        targets = value = None
        if isinstance(n, ast.Assign):
            targets, value = n.targets, n.value
        elif isinstance(n, (ast.AnnAssign, ast.NamedExpr)):
            targets, value = [n.target], n.value
        if targets and isinstance(value, ast.Name) and value.id in defined:
            for t in targets:
                if isinstance(t, ast.Name):
                    alias[t.id] = value.id
    layer_names = (set(FAILURE_MODES) | set(unclassified)) - {'verify'}
    refs = []          # (lineno, col, name) layer/verify references in main()
    for n in ast.walk(main):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n is not main:
            probs.append('nested function %s defined in build_unit.main() is '
                         'unclassified dispatch' % n.name)
        elif isinstance(n, ast.Lambda):
            probs.append('lambda in build_unit.main() (line %d) is unclassified '
                         'dispatch' % n.lineno)
        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
            name = alias.get(n.id, n.id)
            if name in layer_names or name == 'verify':
                refs.append((n.lineno, n.col_offset, name))
        elif isinstance(n, ast.Constant) and isinstance(n.value, str) \
                and (n.value in layer_names or n.value == 'verify'):
            refs.append((n.lineno, n.col_offset, n.value))
        elif isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Name):
                name = alias.get(f.id, f.id)
                if f.id in COMPUTED_DISPATCH:
                    probs.append('computed dispatch %s() in build_unit.main() cannot '
                                 'be enumerated' % f.id)
                elif name in defined or f.id in MAIN_BUILTIN_CALLS:
                    pass
                else:
                    probs.append('build_unit.main() calls %s(), not a defined layer, '
                                 'named helper or allowlisted builtin' % f.id)
            elif isinstance(f, ast.Attribute):
                if _dotted(f) not in MAIN_ATTRIBUTE_CALLS \
                        and f.attr not in MAIN_ATTRIBUTE_CALLS:
                    probs.append('build_unit.main() attribute call %s() is '
                                 'unclassified dispatch (name it in '
                                 'MAIN_ATTRIBUTE_CALLS if it is not a layer)'
                                 % _dotted(f))
            else:
                probs.append('computed dispatch in build_unit.main() (line %d) '
                             'cannot be enumerated' % n.lineno)
    called = [name for _, _, name in sorted(refs)]
    layers = [c for c in called if c != 'verify']
    if 'verify' not in called:
        probs.append('build_unit.main() does not call verify()')
    if len(layers) != len(set(layers)):
        probs.append('build_unit.main() calls a layer twice: %s' % layers)
    # A layer reached only through a helper is still execution main() starts,
    # in an order enumeration cannot see: name it, and count it as called so
    # its row/dryrun gaps are named in the same pass.
    helper_called = set()
    for fname, fn in defined.items():
        if fname in ('main', 'verify'):
            continue
        for n in ast.walk(fn):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) \
                    and n.id in layer_names and n.id != fname:
                helper_called.add(n.id)
                probs.append('layer %s called from %s, not directly in '
                             'build_unit.main() order' % (n.id, fname))
            elif isinstance(n, ast.Constant) and isinstance(n.value, str) \
                    and n.value in layer_names and n.value != fname:
                helper_called.add(n.value)
                probs.append('layer %s named for dispatch inside %s, not '
                             'directly in build_unit.main() order' % (n.value, fname))
    for name in sorted((set(FAILURE_MODES) - {'verify'}) - set(layers) - helper_called):
        probs.append('layer %s has a FAILURE_MODES row but is never called in main()' % name)
    try:
        dt = ast.parse(dryrun_src) if dryrun_src is not None else _tree(os.path.join(KIT, 'dryrun_build.py'))
    except SyntaxError as e:
        return layers + ['verify'], probs + ['dryrun_build.py unparseable: %s' % e]
    # dryrun run_layer() in every spelling: bare, aliased, attribute; the layer
    # name must be a string literal (positional or name=), never computed.
    dry_alias = set()
    for n in ast.walk(dt):
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.Name) \
                and n.value.id == 'run_layer':
            dry_alias.update(t.id for t in n.targets if isinstance(t, ast.Name))
    dry = []
    for n in ast.walk(dt):
        if not isinstance(n, ast.Call):
            continue
        f = n.func
        is_run_layer = (isinstance(f, ast.Name) and f.id in dry_alias | {'run_layer'}) \
            or (isinstance(f, ast.Attribute) and f.attr == 'run_layer')
        if not is_run_layer:
            continue
        arg = n.args[0] if n.args else next(
            (k.value for k in n.keywords if k.arg == 'name'), None)
        if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
            dry.append((n.lineno, n.col_offset, arg.value))
        else:
            probs.append('dryrun_build run_layer() with a computed layer name '
                         '(line %d) cannot be enumerated' % n.lineno)
    dry = [name for _, _, name in sorted(dry)]
    for name in sorted(set(layers) - set(dry)):
        probs.append('layer %s not executed by dryrun_build.run_spec' % name)
    for name in sorted(set(dry) - set(layers)):
        probs.append('dryrun_build executes %s, not a build_unit layer' % name)
    if set(dry) == set(layers) and dry != layers:
        probs.append('dryrun_build layer order %s != build_unit.main() order %s' % (dry, layers))
    for name in sorted(set(layers + ['verify']) - set(FAILURE_MODES)):
        probs.append('layer %s has no FAILURE_MODES row in preflight_build' % name)
    for name in sorted(set(FAILURE_MODES) - set(layers + ['verify']) - helper_called):
        probs.append('FAILURE_MODES row %s is not a build_unit layer' % name)
    for name, modes in FAILURE_MODES.items():
        if not modes or not all(isinstance(m, str) and m.strip() for m in modes):
            probs.append('FAILURE_MODES[%s] is empty' % name)
    return layers + ['verify'], probs


def consumed_spec_files(build_src=None):
    """{spec_name: [layers]} from every spec(d, 'name') literal in build_unit.py,
    attributed to the enclosing function. A computed spec name fails closed."""
    try:
        bt = ast.parse(build_src) if build_src is not None else _tree(os.path.join(KIT, 'build_unit.py'))
    except SyntaxError as e:
        return {}, ['build_unit.py unparseable, consumed spec files unknown: %s' % e]
    out, probs = {}, []
    for fn in bt.body:
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for n in ast.walk(fn):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == 'spec':
                if len(n.args) == 2 and isinstance(n.args[1], ast.Constant) \
                        and isinstance(n.args[1].value, str):
                    out.setdefault(n.args[1].value, [])
                    if fn.name not in out[n.args[1].value]:
                        out[n.args[1].value].append(fn.name)
                elif fn.name == 'hide_plan':
                    pass    # the one computed name: *-hide-render.json, enumerated
                            # by spec_eval.hide_layer_name and probed at L4b
                elif fn.name == 'L6e_facing':
                    pass    # computed name: *-facing.json, enumerated by
                            # asset_place.facing_layer_name and probed at L6e
                else:
                    probs.append('%s: spec() with a computed name cannot be preflighted' % fn.name)
    return out, probs


# ------------------------------------------------------------------ spec loading
def _load_spec(spec_dir):
    """({name: data-or-None}, {name: problem}) for every consumed spec file plus
    the conditional layers (fades.json, *-hide-render.json, *-facing.json, INDEX.json)."""
    consumed, probs = consumed_spec_files()
    data, bad = {}, {}
    if not os.path.isdir(spec_dir):
        return {}, {'<spec dir>': 'spec dir missing or not a directory: %s' % spec_dir}, consumed, probs
    # fades.json is conditional (L5b/verify check existence first; Unit 1 has
    # none by design) -- required only when present, never declared-but-missing.
    names = (set(consumed) - {'fades'}) | {'INDEX'}
    if os.path.exists(os.path.join(spec_dir, 'fades.json')):
        names.add('fades')
    for f in sorted(os.listdir(spec_dir)):
        if f.endswith('-hide-render.json') or f.endswith('-facing.json'):
            names.add(f[:-5])
    for name in sorted(names):
        p = os.path.join(spec_dir, name + '.json')
        if not os.path.exists(p):
            bad[name] = 'declared-but-missing spec file %s.json (consumed by %s)' % (
                name, ', '.join(consumed.get(name, ['main'])))
            data[name] = None
            continue
        try:
            v = json.load(open(p))
        except Exception as e:
            bad[name] = 'spec file %s.json unreadable: %s' % (name, e)
            data[name] = None
            continue
        if not isinstance(v, dict):
            bad[name] = 'spec file %s.json is not a JSON object (%s)' % (name, type(v).__name__)
            data[name] = None
            continue
        data[name] = v
    return data, bad, consumed, probs


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _int(v):
    """Blender RNA int / C int argument: bool is not an int here, float neither
    (new_sound(channel=1.0) raises in Blender; the dryrun fake stores it)."""
    return isinstance(v, int) and not isinstance(v, bool)


def _str(v):
    return isinstance(v, str) and bool(v)


def _str_list(v):
    return isinstance(v, list) and all(_str(x) for x in v)


def _vec(v, n):
    return isinstance(v, list) and len(v) == n and all(_num(c) for c in v)


def _path_problem(what, p):
    if not isinstance(p, str) or not p:
        return '%s: path missing or not a string (%r)' % (what, p)
    full = p if os.path.isabs(p) else os.path.join(ROOT, p)
    if not os.path.isfile(full):
        return '%s: declared-but-missing file %s' % (what, p)
    return None


def _keys_problem(what, keys):
    try:
        SK.validate_keys(keys, what)
    except AssertionError as e:
        return '%s: %s' % (what, e.args[0] if e.args else e)
    return None


def _row_keys_problem(what, rows):
    """List-row keys [x, y, ipo, hlx, hly, hrx, hry] (dictionary control, desk glint)."""
    if not isinstance(rows, list) or not rows:
        return '%s: key rows missing or empty' % what
    xs = []
    for i, r in enumerate(rows):
        if not isinstance(r, (list, tuple)) or len(r) != 7 or not all(_num(c) for c in r):
            return '%s: key row %d is not 7 finite numbers (%r)' % (what, i, r)
        if not _int(r[2]) or r[2] not in (0, 1, 2):
            return '%s: key row %d interpolation code %r is not int 0|1|2' % (what, i, r[2])
        xs.append(r[0])
    try:
        SK.validate_key_xs(xs, what)
    except AssertionError as e:
        return '%s: %s' % (what, e.args[0] if e.args else e)
    return None


# ------------------------------------------------------------------ static probes
def _probe_L0(S):
    r, p = S.get('render'), []
    if r is None:
        return p    # missing/malformed file already named per consuming layer
    for k in ('name', 'frame_start', 'frame_end', 'look', 'exposure', 'gamma',
              'film_transparent', 'world', 'markers', 'scene_props'):
        if k not in r:
            p.append('render.%s missing (builder dereferences it)' % k)
    # Typed RNA assignments in L0_render: presence is not enough, a string
    # exposure / int film_transparent raises in Blender, not in the fake.
    if 'name' in r and not _str(r['name']):
        p.append('render.name is not a non-empty string: %r' % (r['name'],))
    if 'look' in r and not _str(r['look']):
        p.append('render.look is not a non-empty string (view_settings.look enum): %r'
                 % (r['look'],))
    elif 'look' in r:
        # Enum VALUE, in context: render_preset.apply sets the view transform
        # before L0 assigns look, and Blender's look items depend on it.
        import render_preset
        view = render_preset.PRESET.get('view_transform')
        looks = LOOKS_BY_VIEW_TRANSFORM.get(view)
        if looks is None:
            p.append('render_preset view_transform %r has no declared look '
                     'vocabulary in preflight (declare it before admitting)'
                     % (view,))
        elif r['look'] not in looks:
            p.append('render.look %r is not a view_settings.look value under '
                     'view_transform %r (vocabulary %s): Blender RNA assignment '
                     'raises at L0' % (r['look'], view, '|'.join(looks)))
    for k in ('exposure', 'gamma'):
        if k in r and not _num(r[k]):
            p.append('render.%s is not a finite number: %r' % (k, r[k]))
    if 'film_transparent' in r and not isinstance(r['film_transparent'], bool):
        p.append('render.film_transparent is not a bool: %r' % (r['film_transparent'],))
    if not (_int(r.get('frame_start')) and _int(r.get('frame_end'))
            and r['frame_start'] <= r['frame_end']):
        p.append('render frame range malformed: %r..%r' % (r.get('frame_start'), r.get('frame_end')))
    w = r.get('world')
    if not isinstance(w, dict) or not _str(w.get('name')):
        p.append('render.world malformed: %r' % (w,))
    elif not _vec(w.get('color'), 3):
        # World.color is a float[3] RNA array: length 4 (RGBA habit) raises
        # on assignment in Blender, the fake stores it.
        p.append('render.world.color is not exactly 3 finite numbers '
                 '(World.color float[3]): %r' % (w.get('color'),))
    if not isinstance(r.get('markers'), list) or not all(
            isinstance(m, list) and len(m) == 2 and _str(m[0]) and _int(m[1])
            for m in r.get('markers') or []):
        p.append('render.markers is not [[name, int frame], ...]')
    if not isinstance(r.get('scene_props'), dict):
        p.append('render.scene_props is not an object')
    # render_preset.apply assigns PRESET enum values to RNA at L0; an
    # invalid preset value raises in Blender, not in the fake.
    import render_preset
    for k in sorted(PRESET_VOCAB):
        if render_preset.PRESET.get(k) not in PRESET_VOCAB[k]:
            p.append('render_preset.PRESET.%s %r is not an RNA enum value '
                     '(vocabulary %s): Blender assignment raises at L0'
                     % (k, render_preset.PRESET.get(k),
                        '|'.join(PRESET_VOCAB[k])))
    return p


def _probe_L1(S):
    s, lay, p = S.get('sets'), S.get('layout') or {}, []
    # place_like assigns layout rot_mode to Object.rotation_mode (rigid
    # mover roots here, desk-word roots at L3): every declared rot_mode
    # must be an RNA value, wherever it sits in the layout.
    for name, o in (lay.get('objects') or {}).items():
        if isinstance(o, dict) and 'rot_mode' in o \
                and o['rot_mode'] not in ROTATION_MODES:
            p.append('layout object %r rot_mode %r is not an '
                     'Object.rotation_mode value (vocabulary %s): Blender '
                     'RNA assignment raises in place_like'
                     % (name, o['rot_mode'], '|'.join(ROTATION_MODES)))
    if s is None:
        return p
    # KIT-SETS-OPTIONAL-2: declared-absent set (Unit 5, inside the
    # computer) is library null + library_reason, exactly as
    # build_unit.set_library judges it; same refusals, by name.
    if 'library' not in s:
        p.append('sets.library missing or not an object')
    elif s['library'] is None:
        why = s.get('library_reason')
        if not (isinstance(why, str) and why.strip()):
            p.append('sets.library is null but sets.library_reason is '
                     'missing: name why this unit links no set: %r' % (why,))
        movers = (s.get('groups') or {}).get('rigid_movers') \
            if isinstance(s.get('groups'), dict) else None
        if movers:
            p.append('sets.library is null but sets.groups.rigid_movers '
                     'declares movers instanced from the set library: %r'
                     % (sorted(movers) if isinstance(movers, dict)
                        else movers,))
    elif not isinstance(s['library'], dict):
        p.append('sets.library must be an object {path, collection} or '
                 'null: %r' % (s['library'],))
    else:
        lib = s['library']
        q = _path_problem('sets.library.path', lib.get('path'))
        if q:
            p.append(q)
        if not _str(lib.get('collection')):
            p.append('sets.library.collection missing or not a string')
    groups = s.get('groups')
    if not isinstance(groups, dict):
        return p + ['sets.groups missing or not an object (rigid_movers/rigged_assets)']
    movers = groups.get('rigid_movers')
    if not isinstance(movers, dict):
        p.append('sets.groups.rigid_movers missing or not an object')
    else:
        objs = lay.get('objects') or {}
        for g, v in movers.items():
            if not isinstance(v, dict):
                p.append('rigid mover %s: not an object' % g)
                continue
            # members is a list of object names; a bare string would make
            # members[0] its first character and could pass the layout check.
            if not _str_list(v.get('members')) or not v['members']:
                p.append('rigid mover %s: members is not a non-empty list of names: %r'
                         % (g, v.get('members')))
                continue
            if 'collection' in v and v['collection'] is not None \
                    and not _str(v['collection']):
                p.append('rigid mover %s: collection is not a string: %r'
                         % (g, v['collection']))
            if not v.get('collection') and not (isinstance(v.get('how'), str)
                                                and "'" in v['how']):
                p.append('rigid mover %s: no collection and no quoted collection in how' % g)
            if v['members'][0] not in objs:
                p.append('rigid mover %s: root %r not in layout.objects' % (g, v['members'][0]))
            elif not isinstance(objs[v['members'][0]], dict) \
                    or 'rot_mode' not in objs[v['members'][0]]:
                p.append('rigid mover %s: root %r has no rot_mode '
                         '(place_like dereferences it)' % (g, v['members'][0]))
    rigged = groups.get('rigged_assets')
    if not isinstance(rigged, dict):
        p.append('sets.groups.rigged_assets missing or not an object')
    else:
        for g, v in rigged.items():
            if not isinstance(v, dict):
                p.append('rigged asset %s: not an object' % g)
                continue
            if 'members' in v and not _str_list(v['members']):
                p.append('rigged asset %s: members is not a list of names: %r'
                         % (g, v['members']))
            if 'collection' in v and not _str(v['collection']):
                p.append('rigged asset %s: collection is not a string: %r'
                         % (g, v['collection']))
        if rigged:
            dr = S.get('dictionary_rig')
            if dr is None:
                p.append('rigged_assets declared but dictionary_rig.json missing/malformed')
            else:
                q = _path_problem('dictionary_rig.asset', dr.get('asset'))
                if q:
                    p.append(q)
                if not _str(dr.get('control_object')):
                    p.append('dictionary_rig.control_object missing or not a string')
                if 'owners' in dr and not (
                        isinstance(dr['owners'], dict) and all(
                            _str(k) and isinstance(v, list) and len(v) == 2
                            and all(_str(x) for x in v)
                            for k, v in dr['owners'].items())):
                    p.append('dictionary_rig.owners is not {action: [kind, owner]}: %r'
                             % (dr['owners'],))
                rig = dr.get('rig')
                if not isinstance(rig, dict) or not rig:
                    p.append('dictionary_rig.rig missing or empty')
                else:
                    for prop, v in rig.items():
                        q = _row_keys_problem(
                            'dictionary_rig.rig.%s.control_keys' % prop,
                            v.get('control_keys') if isinstance(v, dict) else None)
                        if q:
                            p.append(q)
    return p


def _probe_L2(S):
    a, lay, anim, p = S.get('assets'), S.get('layout') or {}, S.get('anim') or {}, []
    if a is None:
        return p
    q = _path_problem('assets.library', a.get('library'))
    if q:
        p.append(q)
    groups = a.get('groups')
    if not isinstance(groups, dict) or not groups:
        p.append('assets.groups missing or empty')
        groups = {}
    for g, v in groups.items():
        if not isinstance(v, dict):
            p.append('assets group %s is not an object' % g)
            continue
        if 'animated' not in v:
            p.append('assets group %s: animated flag missing' % g)
        elif not isinstance(v['animated'], bool) and not _str_list(v['animated']):
            # live shape: the list of animated member names ([] = static group);
            # a bare string/int would read truthy and override the wrong group
            p.append('assets group %s: animated is neither bool nor list of names: %r'
                     % (g, v['animated']))
        if not _str(v.get('collection')):
            p.append('assets group %s: collection missing or not a string' % g)
        if not _str_list(v.get('members')):
            p.append('assets group %s: members is not a list of names: %r'
                     % (g, v.get('members')))
    try:
        X.animated_root_plan(a)
    except Exception as e:
        p.append('assets.animated_root malformed: %s' % ((e.args[0],) if getattr(e, 'args', None) else (e,)))
    # 08:02 shape: every anim owner in an animated group must resolve to ONE
    # editable object under the override model the builder will create.
    owners = [c.get('owner') for c in (anim.get('channels') or []) + (anim.get('static') or [])
              if isinstance(c, dict)]
    try:
        for prob in X.owner_resolution_problems(a, lay, owners):
            p.append('duplicate/unresolved editable owner: %s' % (prob,))
    except Exception as e:
        p.append('owner resolution model unbuildable: %r' % (e,))
    proc = a.get('procedural')
    if not isinstance(proc, list):
        p.append('assets.procedural missing or not a list (builder iterates it)')
    else:
        for ent in proc:
            if not isinstance(ent, dict):
                p.append('assets.procedural entry is not an object: %r' % (ent,))
                continue
            q = _path_problem('procedural spec (%s)' % ent.get('job'), ent.get('spec'))
            if q:
                p.append(q)
                continue
            try:
                ds = json.load(open(os.path.join(ROOT, ent['spec'])
                                    if not os.path.isabs(ent['spec']) else ent['spec']))
            except Exception as e:
                p.append('procedural spec %s unreadable: %s' % (ent['spec'], e))
                continue
            if not isinstance(ds, dict) or not isinstance(ds.get('strokes'), list) or not ds['strokes']:
                p.append('procedural spec %s: strokes missing or empty' % ent['spec'])
                continue
            # Fields L2_assets/dash_spec dereference with typed arguments.
            if not (ds.get('parent') is None or _str(ds.get('parent'))):
                p.append('procedural spec %s: parent is not a name or null: %r'
                         % (ent['spec'], ds.get('parent')))
            if not _str(ds.get('material')):
                p.append('procedural spec %s: material missing or not a string'
                         % ent['spec'])
            if not _num(ds.get('radius')):
                p.append('procedural spec %s: radius is not a finite number: %r'
                         % (ent['spec'], ds.get('radius')))
            if 'replaces' in ds and not _str_list(ds['replaces']):
                p.append('procedural spec %s: replaces is not a list of names'
                         % ent['spec'])
            for st in ds['strokes']:
                if not isinstance(st, dict) or not _str(st.get('name')):
                    p.append('procedural spec %s: stroke name missing or not a string'
                             % ent['spec'])
                    continue
                if not isinstance(st.get('points'), list) or not st['points'] or not all(
                        isinstance(pt, list) and len(pt) >= 2 and all(_num(c) for c in pt)
                        for pt in st['points']):
                    p.append('stroke %s: points is not a list of numeric points'
                             % st['name'])
                for k in ('dash', 'gap', 'phase'):
                    if not _num(st.get(k)):
                        p.append('stroke %s: %s is not a finite number: %r'
                                 % (st['name'], k, st.get(k)))
                rk = st.get('reveal_keys') if isinstance(st, dict) else None
                if rk is None:
                    continue
                xs = [r[0] for r in rk if isinstance(r, (list, tuple)) and r and _num(r[0])]
                if len(xs) != len(rk):
                    p.append('stroke %s: reveal_keys malformed' % st.get('name'))
                    continue
                try:
                    SK.validate_key_xs(xs, 'stroke %s reveal_keys' % st.get('name'))
                except AssertionError as e:
                    p.append('stroke %s reveal_keys: %s' % (st.get('name'), e.args[0]))
    return p


def _probe_L3(S):
    a, lay, p = S.get('assets'), S.get('layout') or {}, []
    if a is None:
        return p
    try:
        dw = X.desk_words_plan(a)
    except Exception as e:
        return ['desk_words declaration malformed: %s' % ((e.args[0],) if getattr(e, 'args', None) else (e,))]
    if dw is None:
        return p
    q = _path_problem('desk_words.library', dw.get('library'))
    if q:
        p.append(q)
    objs = lay.get('objects') or {}
    for w, v in (dw.get('words') or {}).items():
        if not isinstance(v, dict) or not v.get('collection') or not v.get('instancer'):
            p.append('desk word %s: collection/instancer missing' % w)
        elif v.get('root') not in objs:
            p.append('desk word %s: root %r not in layout.objects' % (w, v.get('root')))
        elif not isinstance(objs[v['root']], dict) \
                or 'rot_mode' not in objs[v['root']]:
            p.append('desk word %s: root %r has no rot_mode '
                     '(place_like dereferences it)' % (w, v.get('root')))
    g = dw.get('glint') or {}
    q = _row_keys_problem('desk_words.glint.keys', g.get('keys'))
    if q:
        p.append(q)
    return p


def _channel_identity(ch):
    """The ID + data path a channel actually writes, owner_kind resolved
    (REV-SYS-GEN-LAYER-PREFLIGHT-3: the bare (owner, path, index) triple
    named OBJECT vs MATERIAL rows duplicates although they write
    different IDs' animation_data). DATA channels key the exposed object
    custom property rigs.expose_data_channel creates, so a DATA row and an
    OBJECT row naming that property DO collide; SHAPE_KEY rows write the
    shape-key ID, MATERIAL rows the material."""
    kind, owner, path, index = (ch.get('owner_kind'), ch.get('owner'),
                                ch.get('path'), ch.get('index'))
    if kind == 'DATA':
        return ('OBJECT', owner, '["data|%s|%d"]' % (path, index), 0)
    return (kind, owner, path, index)


def _probe_L4(S):
    a, p = S.get('anim'), []
    if a is None:
        return p
    seen = {}   # resolved identity -> (kind, what): ONE map, order-independent
    for field in ('channels', 'static'):
        rows = a.get(field)
        if not isinstance(rows, list):
            p.append('anim.%s missing or not a list' % field)
            continue
        for i, ch in enumerate(rows):
            what = 'anim.%s[%d]' % (field, i)
            if not isinstance(ch, dict):
                p.append('%s is not an object' % what)
                continue
            if not _str(ch.get('owner')):
                p.append('%s: owner missing or not a string' % what)
            if ch.get('owner_kind') not in OWNER_KINDS:
                p.append('%s (%s): owner_kind %r not in builder vocabulary'
                         % (what, ch.get('owner'), ch.get('owner_kind')))
            if not _str(ch.get('path')):
                p.append('%s (%s): path missing or not a string' % (what, ch.get('owner')))
            if not _int(ch.get('index')) or ch['index'] < 0:
                p.append('%s (%s): index malformed %r' % (what, ch.get('owner'), ch.get('index')))
            if not _str(ch.get('action')):
                p.append('%s (%s): action missing or not a string (builder concatenates it)'
                         % (what, ch.get('owner')))
            if 'extend' in ch and ch['extend'] not in EXTRAPOLATIONS:
                p.append('%s (%s): extend %r is not CONSTANT|LINEAR (F-curve '
                         'extrapolation enum)' % (what, ch.get('owner'), ch['extend']))
            if 'extrapolation' in ch and ch['extrapolation'] not in EXTRAPOLATIONS:
                p.append('%s (%s): extrapolation %r is not CONSTANT|LINEAR'
                         % (what, ch.get('owner'), ch['extrapolation']))
            if 'replaced_by' in ch and ch['replaced_by'] is not None \
                    and not _str(ch['replaced_by']):
                p.append('%s (%s): replaced_by is not a string: %r'
                         % (what, ch.get('owner'), ch['replaced_by']))
            triple = _channel_identity(ch)
            # Duplicate detection is ORDER-INDEPENDENT over one seen map:
            # keyed/static x channels/static-list, either row first. The old
            # two-map version named static-after-keyed but let a static row
            # in channels before a keyed row for the same triple through
            # unnamed (REV-SYS-GEN-LAYER-PREFLIGHT-2 flag). Identity is
            # owner_kind-resolved (_channel_identity), so the same triple
            # under OBJECT and MATERIAL is two channels, not a duplicate.
            # replaced_by rows are reference only (builder skips them) and
            # never counted. A malformed identity (non-string owner/path,
            # non-int index, unknown owner_kind) is already named above; it
            # is not tracked (and cannot crash here as unhashable).
            kind = None
            if ch.get('keys') is not None:
                kind = 'keyed'
                q = _keys_problem('%s %s %s[%s] keys' % (what, ch.get('owner'),
                                                         ch.get('path'), ch.get('index')),
                                  ch['keys'])
                if q:
                    p.append(q)
            elif not _num(ch.get('value')):
                p.append('%s (%s): static channel value not a finite number' % (what, ch.get('owner')))
            else:
                kind = 'static'
            if kind == 'static' and _str(ch.get('path')):
                # Static channels setattr by spec path with a numeric value:
                # a final component naming an enum attribute raises in
                # Blender (computed-setattr site, COMPUTED_ATTR_SITES).
                final = ch['path'].rsplit('.', 1)[-1]
                if final in ENUM_ATTRS:
                    p.append('%s (%s): static channel path %r assigns a '
                             'number to enum attribute %s (vocabulary %s)'
                             % (what, ch.get('owner'), ch['path'], final,
                                '|'.join(ENUM_ATTRS[final][0])))
            if kind and not ch.get('replaced_by') \
                    and ch.get('owner_kind') in OWNER_KINDS \
                    and _str(ch.get('owner')) and _str(ch.get('path')) \
                    and _int(ch.get('index')):
                if triple in seen:
                    prev_kind, prev_what = seen[triple]
                    if kind == 'keyed' and prev_kind == 'keyed':
                        p.append('duplicate written channel %s (%s also %s): '
                                 'second write_keys clears the first curve'
                                 % (triple, what, prev_what))
                    elif kind == 'static' and prev_kind == 'static':
                        p.append('duplicate static channel %s (%s also %s): '
                                 'second assignment silently overwrites the first'
                                 % (triple, what, prev_what))
                    else:
                        p.append('%s channel %s at %s duplicates %s channel at '
                                 '%s: one resolved channel, two declarations -- the curve '
                                 'wins and the static value is dead'
                                 % (kind, triple, what, prev_kind, prev_what))
                else:
                    seen[triple] = (kind, what)
    return p


def _probe_L4b(S, spec_dir):
    p = []
    if not os.path.isdir(spec_dir):
        return ['hide layer cannot be enumerated: spec dir missing: %s' % spec_dir]
    try:
        name = E.hide_layer_name(spec_dir)
    except Exception as e:
        return ['hide layer enumeration failed: %s' % ((e.args[0],) if getattr(e, 'args', None) else (e,))]
    if name is None:
        return p
    hide = S.get(name)
    if hide is None:
        return ['hide layer %s.json missing or malformed' % name]
    if not isinstance(hide.get('objects'), dict) or not hide['objects']:
        p.append('hide layer %s: objects missing or empty' % name)
        return p
    for obj, v in hide['objects'].items():
        runs = v.get('runs', v.get('hidden_runs')) if isinstance(v, dict) else None
        if not isinstance(runs, list) or not all(
                isinstance(r, list) and len(r) == 2 and _int(r[0]) and _int(r[1])
                and r[0] <= r[1] for r in runs):
            p.append('hide layer %s: %s runs/hidden_runs is not [[int, int], ...]: %r'
                     % (name, obj, runs))
    for k in ('always_visible', 'always_hidden'):
        if k in hide and not _str_list(hide[k]):
            p.append('hide layer %s: %s is not a list of names' % (name, k))
    return p


def _probe_L5(S):
    lk, p = S.get('look'), []
    if lk is None:
        return p
    params = lk.get('params')
    if not isinstance(params, list):
        return ['look.params missing or not a list']
    seen = set()
    for i, ch in enumerate(params):
        what = 'look.params[%d]' % i
        if not isinstance(ch, dict):
            p.append('%s is not an object' % what)
            continue
        prop = ch.get('prop')
        parts = prop.rsplit('|', 3) if isinstance(prop, str) else []
        if len(parts) != 4:
            p.append('%s: prop %r is not look|<owner>|<node>|<input>|<component>' % (what, prop))
            continue
        node, inp, idx = parts[1], parts[2], parts[3]
        if not idx.isdigit() or int(idx) not in (0, 1, 2):
            p.append('%s: component %r outside 0..2 -- Combine Color has 3 RGB inputs, '
                     'no Alpha (%s)' % (what, idx, prop))
            continue
        if not inp.isdigit():
            p.append('%s: input index %r not a number (%s)' % (what, inp, prop))
        if not _str(ch.get('owner')):
            p.append('%s: owner missing or not a string (%s)' % (what, prop))
        if not node:
            p.append('%s: node name empty in prop (%s)' % (what, prop))
        if not _int(ch.get('index', int(idx))) or ch.get('index', int(idx)) != int(idx):
            p.append('%s: index %r disagrees with prop component (%s)' % (what, ch.get('index'), prop))
        key = (ch.get('owner'), node, inp, idx)
        if key in seen:
            p.append('%s: duplicate look component %s' % (what, prop))
        seen.add(key)
        if 'extend' in ch and ch['extend'] not in EXTRAPOLATIONS:
            # L5 passes extend to write_keys -> fc.extrapolation.
            p.append('%s: extend %r is not CONSTANT|LINEAR (F-curve '
                     'extrapolation enum, %s)' % (what, ch['extend'], prop))
        q = _keys_problem('%s %s keys' % (what, prop), ch.get('keys'))
        if q:
            p.append(q)
    return p


def _probe_L5b(S):
    fs, p = S.get('fades'), []
    if fs is None:
        return p
    import fades as FD
    try:
        p += ['fades spec: %s' % x for x in FD.check_spec(fs)]
    except Exception as e:
        p.append('fades spec check raised: %r' % (e,))
    lay = (S.get('layout') or {}).get('objects') or {}
    render = S.get('render') or {}
    for g in fs.get('groups') or []:
        if not isinstance(g, dict):
            p.append('fades group is not an object: %r' % (g,))
            continue
        if not _str(g.get('id')):
            p.append('fades group id missing or not a string: %r' % (g.get('id'),))
        if not _str(g.get('control')):
            p.append('fades group %s: control is not a string: %r'
                     % (g.get('id'), g.get('control')))
        for k in ('first', 'last'):
            if k in g and not _int(g[k]):
                p.append('fades group %s: %s is not an int frame: %r'
                         % (g.get('id'), k, g[k]))
        if g.get('control') not in lay:
            p.append('fades group %s: control %r not in layout.objects'
                     % (g.get('id'), g.get('control')))
        members = g.get('members')
        if isinstance(members, list) and not _str_list(members):
            p.append('fades group %s: members is not a list of names: %r'
                     % (g.get('id'), members))
        elif isinstance(members, list):
            for m in members:
                if m not in lay:
                    p.append('fades group %s: member %r not in layout.objects' % (g.get('id'), m))
        elif members != 'children_recursive':
            p.append('fades group %s: members %r neither list nor children_recursive'
                     % (g.get('id'), members))
        if _int(g.get('first')) and _int(render.get('frame_start')) \
                and not (render['frame_start'] <= g['first'] <= (g.get('last') or 0)
                         <= (render.get('frame_end') or 0)):
            p.append('fades group %s: span %s..%s outside render range %s..%s'
                     % (g.get('id'), g.get('first'), g.get('last'),
                        render.get('frame_start'), render.get('frame_end')))
    return p


def _probe_L6(S):
    c, p = S.get('camera'), []
    if c is None:
        return p
    if not _str(c.get('object')):
        p.append('camera.object missing or not a string')
    data = c.get('data')
    if not isinstance(data, dict):
        p.append('camera.data missing or not an object')
    else:
        for k in ('name', 'lens', 'sensor', 'clip', 'shift', 'dof'):
            if k not in data:
                p.append('camera.data.%s missing (builder dereferences it)' % k)
        # Typed RNA assignments in L6_camera (fake stores any type).
        if 'name' in data and not _str(data['name']):
            p.append('camera.data.name is not a non-empty string: %r' % (data['name'],))
        for k in ('lens', 'sensor'):
            if k in data and not (_num(data[k]) and data[k] > 0):
                p.append('camera.data.%s is not a positive finite number: %r'
                         % (k, data[k]))
        for k in ('clip', 'shift'):
            if k in data and not _vec(data[k], 2):
                p.append('camera.data.%s is not [number, number]: %r' % (k, data[k]))
        if 'dof' in data and not isinstance(data['dof'], bool):
            p.append('camera.data.dof is not a bool: %r' % (data['dof'],))
    rig = c.get('rig')
    if not isinstance(rig, dict):
        return p + ['camera.rig missing or not an object']
    for k in ('controller', 'prop', 'track', 'up', 'constraint'):
        if k in rig and not _str(rig[k]):
            p.append('camera.rig.%s is not a non-empty string: %r' % (k, rig[k]))
    # Enum VALUES (string type is not enough): rigs.camera_rig assigns track
    # to constraint.track_axis and up to Track To up_axis -- Blender RNA
    # raises on a value outside the enum; constraint is dispatch, where a
    # typo silently builds TRACK_TO instead of the declared rig. up is
    # validated whenever declared, even under DAMPED_TRACK (which does not
    # consume it): a declared-but-invalid field is never a silent pass.
    for k, vocab, what in (('track', TRACK_AXES, 'track_axis'),
                           ('up', UP_AXES, 'up_axis'),
                           ('constraint', CAMERA_CONSTRAINTS, 'rig constraint')):
        if k in rig and _str(rig[k]) and rig[k] not in vocab:
            p.append('camera.rig.%s %r is not in the %s vocabulary %s'
                     % (k, rig[k], what, '|'.join(vocab)))
    for k in ('start', 'end', 'look', 'target'):
        if k not in rig:
            p.append('camera.rig.%s missing (rig dereferences it)' % k)
        elif not _vec(rig[k], 3):
            p.append('camera.rig.%s is not [x, y, z] numbers: %r' % (k, rig[k]))
    if 'rail_resolution' in rig and not (_int(rig['rail_resolution'])
                                         and rig['rail_resolution'] > 0):
        p.append('camera.rig.rail_resolution is not a positive int: %r'
                 % (rig['rail_resolution'],))
    for k in ('camera_rail', 'aim_rail'):
        if k in rig and rig[k] is not None and not (
                isinstance(rig[k], list) and rig[k] and all(
                    isinstance(pt, dict) and _vec(pt.get('co'), 3)
                    and _vec(pt.get('hl'), 3) and _vec(pt.get('hr'), 3)
                    for pt in rig[k])):
            p.append('camera.rig.%s is not [{co, hl, hr} 3-vectors]' % k)
    import rigs
    for field, scale in (('dolly_keys', rigs.scale_dolly_keys),
                         ('aim_remap_keys', rigs.scale_remap_keys)):
        if field not in rig:
            if field == 'dolly_keys':
                p.append('camera.rig.dolly_keys missing')
            continue
        try:
            scaled = scale(copy.deepcopy(rig[field]))
        except Exception as e:
            p.append('camera.rig.%s malformed for percent scaling: %r' % (field, e))
            continue
        q = _keys_problem('camera.rig.%s (percent-scaled, as written)' % field, scaled)
        if q:
            p.append(q)
    return p


def _probe_L6b(S):
    a, p = S.get('anim'), []
    if a is None:
        return p
    rigs = a.get('rigs')
    if not isinstance(rigs, list):
        return ['anim.rigs missing or not a list']
    for r in rigs:
        if not isinstance(r, dict):
            p.append('anim.rigs entry is not an object: %r' % (r,))
            continue
        if not _str(r.get('job')):
            p.append('anim.rigs entry job missing or not a string: %r' % (r.get('job'),))
            continue
        if r.get('job') != 'U1-PENCIL-PATH':
            p.append('anim rig %r declared but builder has no such rig (fails closed)'
                     % r.get('job'))
            continue
        q = _path_problem('pencil rig spec', r.get('spec'))
        if q:
            p.append(q)
            continue
        try:
            ps = json.load(open(os.path.join(ROOT, r['spec'])
                                if not os.path.isabs(r['spec']) else r['spec']))
        except Exception as e:
            p.append('pencil rig spec unreadable: %s' % e)
            continue
        for k in ('stroke', 'pencil', 'tilt_child'):
            if not isinstance(ps.get(k), str) or not ps[k]:
                p.append('pencil rig spec: %s name missing' % k)
        p += _pencil_spec_problems(ps)
    return p


def _pencil_spec_problems(ps):
    """Fields kit/rigs.stroke_follower_rig dereferences, enum values
    included: heading/tilt modifier is the F-curve modifier type and
    function_type its RNA enum (REV-SYS-GEN-LAYER-PREFLIGHT-3 sibling of
    rot_mode -- both passed the full preflight unvalidated)."""
    p = []
    if not isinstance(ps, dict):
        return ['pencil rig spec is not an object']
    for part in ('heading', 'tilt'):
        d = ps.get(part)
        if not isinstance(d, dict):
            p.append('pencil rig spec: %s missing or not an object' % part)
            continue
        if d.get('modifier') not in FCURVE_MODIFIERS:
            p.append('pencil rig %s.modifier %r is not an F-curve modifier '
                     'the builder builds (vocabulary %s): modifiers.new / '
                     'function fields raise at L6b'
                     % (part, d.get('modifier'), '|'.join(FCURVE_MODIFIERS)))
        if 'function_type' in d and d['function_type'] not in FUNCTION_TYPES:
            p.append('pencil rig %s.function_type %r is not an '
                     'FModifierFunctionGenerator.function_type value '
                     '(vocabulary %s)'
                     % (part, d['function_type'], '|'.join(FUNCTION_TYPES)))
        if d.get('modifier') == 'FNGENERATOR':
            if 'function_type' not in d:
                p.append('pencil rig %s: FNGENERATOR without function_type '
                         '(builder dereferences it)' % part)
            for k in ('amplitude', 'phase_multiplier', 'phase_offset',
                      'value_offset'):
                if not _num(d.get(k)):
                    p.append('pencil rig %s.%s is not a finite number: %r'
                             % (part, k, d.get(k)))
        if d.get('modifier') == 'GENERATOR':
            c = d.get('coefficients')
            if not isinstance(c, list) or not c or not all(_num(x) for x in c):
                p.append('pencil rig %s.coefficients is not a non-empty list '
                         'of finite numbers: %r' % (part, c))
        for k in ('owner', 'path'):
            if not _str(d.get(k)):
                p.append('pencil rig %s.%s missing or not a string' % (part, k))
        if not _int(d.get('index')) or d['index'] < 0:
            p.append('pencil rig %s.index malformed: %r' % (part, d.get('index')))
    draw = ps.get('draw')
    if not isinstance(draw, dict):
        p.append('pencil rig spec: draw missing or not an object')
    else:
        if not _str(draw.get('prop')):
            p.append('pencil rig draw.prop missing or not a string')
        q = _keys_problem('pencil draw.keys', draw.get('keys'))
        if q:
            p.append(q)
    bevel = ps.get('bevel')
    if not isinstance(bevel, dict):
        p.append('pencil rig bevel missing or not an object')
    else:
        if bevel.get('mapping_end') not in ('RESOLUTION', 'SEGMENTS',
                                            'SPLINE'):
            # Curve.bevel_factor_mapping_end RNA enum, asserted in rigs.
            p.append('pencil rig bevel.mapping_end %r is not a '
                     'bevel_factor_mapping_end value '
                     '(RESOLUTION|SEGMENTS|SPLINE)'
                     % (bevel.get('mapping_end'),))
        if not _str(bevel.get('remove_fcurve')):
            p.append('pencil rig bevel.remove_fcurve missing or not a string')
    follow = ps.get('follow')
    if not isinstance(follow, dict):
        p.append('pencil rig follow missing or not an object')
    else:
        for k in ('use_fixed_location', 'use_curve_radius',
                  'use_curve_follow'):
            if not isinstance(follow.get(k), bool):
                p.append('pencil rig follow.%s is not a bool: %r'
                         % (k, follow.get(k)))
        q = _keys_problem('pencil follow.remap_keys', follow.get('remap_keys'))
        if q:
            p.append(q)
    st = ps.get('pencil_static')
    if not isinstance(st, dict) or not _vec(st.get('location'), 3) \
            or not isinstance(st.get('rotation_euler'), list) \
            or len(st['rotation_euler']) != 3 \
            or not all(v is None or _num(v) for v in st['rotation_euler']):
        p.append('pencil rig pencil_static malformed (location vec3, '
                 'rotation_euler [num|null x3]): %r' % (st,))
    for i, ch in enumerate(ps.get('pencil_channels') or []):
        if not isinstance(ch, dict):
            p.append('pencil_channels[%d] is not an object' % i)
            continue
        q = _keys_problem('pencil_channels[%d] keys' % i, ch.get('keys'))
        if q:
            p.append(q)
    return p


def _probe_L7(S):
    s, p = S.get('sound'), []
    if s is None:
        return p
    strips = s.get('strips')
    if not isinstance(strips, list):
        return ['sound.strips missing or not a list']
    for i, st in enumerate(strips):
        if not isinstance(st, dict):
            p.append('sound.strips[%d] is not an object' % i)
            continue
        for k in ('name', 'src', 'channel', 'start', 'volume'):
            if k not in st:
                p.append('sound.strips[%d] (%s): %s missing' % (i, st.get('name'), k))
        # sequences.new_sound(name, filepath, channel, frame_start): name/src
        # strings, channel/start C ints -- a string channel/start passes the
        # dryrun fake and raises only in Blender (REV-SYS-GEN-LAYER-PREFLIGHT).
        if 'name' in st and not _str(st['name']):
            p.append('sound.strips[%d]: name is not a non-empty string: %r'
                     % (i, st['name']))
        q = _path_problem('sound strip %s src' % st.get('name'), st.get('src'))
        if q:
            p.append(q)
        if 'channel' in st and not (_int(st['channel']) and st['channel'] >= 1):
            p.append('sound strip %s: channel is not an int >= 1: %r'
                     % (st.get('name'), st['channel']))
        if 'start' in st and not _int(st['start']):
            p.append('sound strip %s: start is not an int frame: %r'
                     % (st.get('name'), st['start']))
        if not _num(st.get('volume')):
            p.append('sound strip %s: volume not a finite number' % st.get('name'))
    return p


def _probe_L6e(S, spec_dir):
    """KIT-TEXT-FACING: the facing declaration judged by the builder's own
    plan oracle (asset_place.facing_plan) over layout+anim, so preflight and
    L6e_facing refuse the same shapes by name. No *-facing.json = no layer."""
    keys = sorted(k for k in S if k.endswith('-facing'))
    if not keys:
        if os.path.isdir(spec_dir):
            try:
                name = AP.facing_layer_name(spec_dir)
            except Exception as e:
                return ['facing layer enumeration failed: %s'
                        % ((e.args[0],) if getattr(e, 'args', None) else (e,))]
            if name is not None:
                return ['facing layer %s.json missing or malformed' % name]
        return []
    if len(keys) > 1:
        return ['more than one facing layer: %s' % keys]
    decl = S.get(keys[0])
    if decl is None:
        return ['facing layer %s.json missing or malformed' % keys[0]]
    layout = (S.get('layout') or {}).get('objects')
    try:
        AP.facing_plan(decl, layout, S.get('anim'))
    except AssertionError as e:
        probs = e.args[1] if len(e.args) > 1 and isinstance(e.args[1], list) else [str(e)]
        return ['facing layer %s: %s' % (keys[0], x) for x in probs]
    return []


def _probe_verify(S):
    """Static shape of the files verify()/main() dereference after the layers:
    layout.objects (composition expectation) and INDEX.inputs (build stamp).
    An empty-dict layout/INDEX names its missing key here, not only in the
    selftest execution."""
    p = []
    lay = S.get('layout')
    if lay is not None and (not isinstance(lay.get('objects'), dict)
                            or not lay['objects']):
        p.append('layout.objects missing or empty')
    idx = S.get('INDEX')
    if idx is not None and 'inputs' not in idx:
        p.append('INDEX.inputs missing (main stamps it into the build)')
    return p


PROBES = {
    'L0_render': lambda S, d: _probe_L0(S),
    'L1_sets': lambda S, d: _probe_L1(S),
    'L2_assets': lambda S, d: _probe_L2(S),
    'L3_desk_words': lambda S, d: _probe_L3(S),
    'L4_anim': lambda S, d: _probe_L4(S),
    'L4b_hide': _probe_L4b,
    'L5_look': lambda S, d: _probe_L5(S),
    'L5b_fades': lambda S, d: _probe_L5b(S),
    'L6_camera': lambda S, d: _probe_L6(S),
    'L6b_rigs': lambda S, d: _probe_L6b(S),
    'L6e_facing': _probe_L6e,
    'L7_sound': lambda S, d: _probe_L7(S),
    'verify': lambda S, d: _probe_verify(S),
}


# ------------------------------------------------------------------ one pass
def run_preflight(spec_dir, execute=True):
    """All layer problems in one pass. execute=False runs enumeration+static only
    (selftest mutations); the admission gate is execute=True (dryrun + selftest)."""
    spec_dir = os.path.abspath(spec_dir)
    layers, enum_probs = layer_enumeration()
    # Enum assignments/dispatch enumerated from builder consumption: an
    # unclassified site means a spec enum value could reach Blender
    # unvalidated, so it blocks admission like any layer problem.
    _enum_sites, enum_consumption_probs = enum_consumption()
    S, bad_files, consumed, consumed_probs = _load_spec(spec_dir)
    rows = {name: [] for name in layers}
    global_probs = (list(enum_probs) + list(enum_consumption_probs)
                    + list(consumed_probs))
    if set(PROBES) != set(FAILURE_MODES):
        global_probs.append('PROBES rows %s != FAILURE_MODES rows %s'
                            % (sorted(PROBES), sorted(FAILURE_MODES)))
    # A missing/malformed consumed file is a problem for every layer consuming it.
    # dictionary_rig.json is read only when sets declares rigged assets.
    sets = S.get('sets') or {}
    if not ((sets.get('groups') or {}).get('rigged_assets')):
        bad_files.pop('dictionary_rig', None)
    for name, prob in sorted(bad_files.items()):
        if name.endswith('-hide-render'):
            targets = ['L4b_hide']
        elif name.endswith('-facing'):
            targets = ['L6e_facing']
        else:
            targets = [l for l in consumed.get(name, []) if l in rows]
        if not targets:
            global_probs.append(prob)
        for l in targets:
            rows[l].append(prob)
    try:
        E.refuse_placeholder(spec_dir)
    except Exception as e:
        global_probs.append('placeholder spec layer: %s'
                            % ((e.args[0],) if getattr(e, 'args', None) else (e,)))
    for name in layers:
        try:
            rows[name] += PROBES[name](S, spec_dir)
        except Exception as e:      # a probe crash is a named problem, never a pass
            rows[name].append('preflight probe raised: %r' % (e,))
    dry = selftest = None
    if execute:
        import dryrun_build
        try:
            dry = dryrun_build.run_spec(spec_dir)
            for l in dry['layers']:
                if l['status'] != 'ok':
                    rows[l['layer']].append('dryrun %s: %s' % (l['status'], l.get('error', '')))
        except Exception as e:
            global_probs.append('dryrun raised: %r' % (e,))
        import selftest_checks
        try:
            selftest = selftest_checks.run(spec_dir)
            for r in selftest['results']:
                if not r['ok']:
                    rows['verify'].append('selftest %s: %s' % (r['check'],
                                                               json.dumps(r['evidence'],
                                                                          default=str)[:300]))
        except Exception as e:
            rows['verify'].append('selftest_checks raised: %r' % (e,))
    problems = global_probs + ['%s: %s' % (l, p) for l in layers for p in rows[l]]
    return dict(spec=spec_dir, ok=not problems, layers=layers,
                rows={l: rows[l] for l in layers}, global_problems=global_probs,
                problems=problems, executed=execute,
                dryrun_ok=(dry or {}).get('ok'), selftest=(selftest or {}).get('verdict'))


def print_report(rep):
    print('PREFLIGHT %s: %s' % (rep['spec'], 'PASS' if rep['ok'] else 'FAIL'))
    for l in rep['layers']:
        probs = rep['rows'][l]
        print('  %-14s %s' % (l, 'ok' if not probs else '%d problem(s)' % len(probs)))
        for p in probs:
            print('      - %s' % p)
    for p in rep['global_problems']:
        print('  GLOBAL - %s' % p)
    print('  layers enumerated: %d; problems: %d; dryrun: %s; selftest: %s'
          % (len(rep['layers']), len(rep['problems']), rep['dryrun_ok'], rep['selftest']))


# ------------------------------------------------------------------ selftest
def _mutated(spec_dir, mutate):
    scratch = os.path.join(ROOT, 'work', 'preflight-scratch')
    os.makedirs(scratch, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix='spec-', dir=scratch)
    dst = os.path.join(tmp, 'spec')
    shutil.copytree(spec_dir, dst, ignore=shutil.ignore_patterns('*.lock'))
    mutate(dst)
    return tmp, dst


def _edit(dst, fname, fn):
    p = os.path.join(dst, fname)
    data = json.load(open(p))
    fn(data)
    json.dump(data, open(p, 'w'))


def selftest():
    u1 = os.path.join(ROOT, 'unit1-build', 'spec')
    u2 = os.path.join(ROOT, 'unit2-build', 'spec')
    fails = []

    def check(name, cond, detail=''):
        print('  %-64s %s %s' % (name, 'PASS' if cond else 'FAIL', str(detail)[:220]))
        if not cond:
            fails.append(name)

    print('PREFLIGHT SELFTEST')
    layers, probs = layer_enumeration()
    check('layer enumeration: defined == main == dryrun == FAILURE_MODES',
          not probs and len(layers) == 16, probs or layers)
    consumed, cprobs = consumed_spec_files()
    check('consumed spec files read from source, none computed',
          not cprobs and {'render', 'sets', 'assets', 'anim', 'look', 'camera',
                          'sound', 'layout', 'dictionary_rig'} <= set(consumed),
          cprobs or sorted(consumed))
    # Layer drift known-bads, both ways, on synthetic source.
    src = open(os.path.join(KIT, 'build_unit.py')).read()
    _, p = layer_enumeration(build_src=src + '\ndef L8_new(sc, d):\n    pass\n')
    check('known-bad: new L8 defined, not called/no row -> named',
          any('L8_new' in x for x in p), p)
    _, p = layer_enumeration(build_src=src.replace('L6b_rigs(sc, d); L7_sound(sc, d)',
                                                   'L6b_rigs(sc, d); L7_sound(sc, d); L8_new(sc, d)')
                             + '\ndef L8_new(sc, d):\n    pass\n')
    check('known-bad: L8 called, no dryrun/row -> named',
          any('L8_new' in x and 'dryrun' in x for x in p)
          and any('L8_new' in x and 'FAILURE_MODES' in x for x in p), p)
    dry_src = open(os.path.join(KIT, 'dryrun_build.py')).read()
    _, p = layer_enumeration(dryrun_src=dry_src.replace("run_layer('L7_sound'",
                                                       "run_layer('L7_renamed'"))
    check('known-bad: dryrun layer renamed -> both directions named',
          any('L7_sound' in x for x in p) and any('L7_renamed' in x for x in p), p)

    # Layer-name SPELLINGS (REV-SYS-GEN-LAYER-PREFLIGHT): classification is
    # exhaustive, so every spelling defined+called without a row/dryrun is
    # named -- the old LAYER_RE let L4c_extra/L8_new2/L8_New escape silently.
    for name in ('L4c_extra', 'L8_new2', 'L8_New', 'L8', 'layer_new', 'NewLayer',
                 '_L8_new', 'L8_new_extra'):
        _, p = layer_enumeration(build_src=src.replace(
            'L6b_rigs(sc, d); L7_sound(sc, d)',
            'L6b_rigs(sc, d); L7_sound(sc, d); %s(sc, d)' % name)
            + '\ndef %s(sc, d):\n    pass\n' % name)
        check('known-bad: layer spelling %s defined+called -> named' % name,
              any(name in x and 'unclassified' in x for x in p)
              and any(name in x and 'dryrun' in x for x in p)
              and any(name in x and 'FAILURE_MODES' in x for x in p), p)
    _, p = layer_enumeration(build_src=src.replace(
        'L7_sound(sc, d)\n', 'L7_sound(sc, d); L8_new(sc, d)\n')
        + '\nasync def L8_new(sc, d):\n    pass\n')
    check('known-bad: async layer defined+called -> named',
          any('L8_new' in x and 'unclassified' in x for x in p), p)
    _, p = layer_enumeration(build_src=src + '\ndef extra_helper():\n    pass\n')
    check('known-bad: unclassified helper defined, not called -> named',
          any('extra_helper' in x and 'unclassified' in x for x in p), p)
    # Dispatch spellings in main(): alias / helper / getattr / globals / eval /
    # lambda / nested / attribute / undefined all fail closed by name.
    dispatch = {
        'alias': ("L7_sound(sc, d); fn = L8_new; fn(sc, d)\n",
                  "\ndef L8_new(sc, d):\n    pass\n", 'L8_new'),
        'helper': ("L7_sound(sc, d); run_extra(sc, d)\n",
                   "\ndef run_extra(sc, d):\n    L8_new(sc, d)\n"
                   "def L8_new(sc, d):\n    pass\n", 'L8_new'),
        'getattr literal': ("L7_sound(sc, d); getattr(sys.modules[__name__], 'L8_new')(sc, d)\n",
                            "\ndef L8_new(sc, d):\n    pass\n", 'computed dispatch'),
        'getattr computed': ("L7_sound(sc, d); getattr(sys.modules[__name__], 'L8_' + 'new')(sc, d)\n",
                             "\ndef L8_new(sc, d):\n    pass\n", 'computed dispatch'),
        'globals': ("L7_sound(sc, d); globals()['L8_new'](sc, d)\n",
                    "\ndef L8_new(sc, d):\n    pass\n", 'computed dispatch'),
        'eval': ("L7_sound(sc, d); eval('L8_new')(sc, d)\n",
                 "\ndef L8_new(sc, d):\n    pass\n", 'computed dispatch'),
        'lambda': ("L7_sound(sc, d); (lambda: L8_new(sc, d))()\n",
                   "\ndef L8_new(sc, d):\n    pass\n", 'lambda'),
        'nested': ("L7_sound(sc, d)\n    def L8_new(sc, d):\n        pass\n"
                   "    L8_new(sc, d)\n", '', 'nested function L8_new'),
        'attribute': ("L7_sound(sc, d); layers.L8_new(sc, d)\n", '',
                      'layers.L8_new'),
        'undefined': ("L7_sound(sc, d); L8_new(sc, d)\n", '', 'calls L8_new()'),
    }
    for label, (call, tail, needle) in dispatch.items():
        _, p = layer_enumeration(build_src=src.replace('L7_sound(sc, d)\n', call) + tail)
        check('known-bad: %s dispatch in main() -> named' % label,
              any(needle in x for x in p), p)
    # dryrun run_layer spellings: computed name fails closed; alias/attribute/
    # keyword-literal names are still enumerated (control: no problems).
    for label, mutated in (
            ('computed name', dry_src.replace("run_layer('L7_sound'", 'run_layer(NAME')),
            ('computed binop', dry_src.replace("run_layer('L7_sound'",
                                               "run_layer('L7_' + 'sound'")),
            ('computed f-string', dry_src.replace("run_layer('L7_sound'",
                                                  "run_layer(f'L7_sound'")),
            ('missing arg', dry_src.replace(
                "run_layer('L7_sound', lambda: bu.L7_sound(sc, d))", 'run_layer()'))):
        _, p = layer_enumeration(dryrun_src=mutated)
        check('known-bad: dryrun run_layer %s -> named' % label,
              any('computed layer name' in x for x in p), p)
    for label, mutated in (
            ('alias', dry_src.replace("run_layer('L7_sound'", "rl('L7_sound'")
             + '\nrl = run_layer\n'),
            ('attribute', dry_src.replace("run_layer('L7_sound'",
                                          "x.run_layer('L7_sound'")),
            ('keyword literal', dry_src.replace(
                "run_layer('L7_sound', lambda: bu.L7_sound(sc, d))",
                "run_layer(name='L7_sound', fn=lambda: bu.L7_sound(sc, d))"))):
        _, p = layer_enumeration(dryrun_src=mutated)
        check('control: dryrun run_layer %s still enumerated' % label, not p, p)

    for name, spec in (('unit1', u1), ('unit2', u2)):
        rep = run_preflight(spec)
        check('%s live spec passes every layer in one pass' % name, rep['ok'],
              rep['problems'][:3])

    # Combined known-bad: six historical failure shapes in ONE spec; one pass must
    # list them all, per layer (admission used to discover these one session apart).
    def combined(dst):
        _edit(dst, 'render.json', lambda d: d.pop('scene_props'))                 # L0 07:00
        _edit(dst, 'assets.json', lambda d: d.pop('animated_root', None))         # L2 08:02 dup owner
        def f32(d):                                                                # L4 float32 collision
            k = copy.deepcopy(d['channels'][0]['keys'][0])
            d['channels'][0]['keys'] = [dict(k, co=[1000000.0, 0.0], hl=[1000000.0, 0.0],
                                             hr=[1000000.0, 0.0]),
                                        dict(k, co=[1000000.02, 1.0], hl=[1000000.02, 1.0],
                                             hr=[1000000.02, 1.0])]
        _edit(dst, 'anim.json', f32)
        def alpha(d):                                                              # L5 node arity
            d['params'][0]['index'] = 3
            d['params'][0]['prop'] = d['params'][0]['prop'].rsplit('|', 1)[0] + '|3'
        _edit(dst, 'look.json', alpha)
        def aim(d):                                                                # L6 09:34 merge
            d['rig']['aim_remap_keys'][1]['co'][0] = \
                d['rig']['aim_remap_keys'][0]['co'][0] + 0.00005
        _edit(dst, 'camera.json', aim)
        _edit(dst, 'sound.json', lambda d: d.__setitem__('strips', [               # L7 missing
            dict(name='known-bad', src='unit2-build/spec/no-such-sound.wav',
                 channel='x', start='y', volume=1.0)]))
    tmp, dst = _mutated(u2, combined)
    try:
        rep = run_preflight(dst)
        want = {'L0_render': 'scene_props', 'L2_assets': 'owner', 'L4_anim': 'float32',
                'L5_look': 'Combine Color', 'L6_camera': 'gap', 'L7_sound': 'no-such-sound'}
        for layer, needle in want.items():
            check('combined known-bad: %s named in the same pass' % layer,
                  any(needle in p for p in rep['rows'][layer]), rep['rows'][layer][:2])
        check('combined known-bad: sound channel/start strings named (typed args)',
              any('channel is not an int' in p for p in rep['rows']['L7_sound'])
              and any('start is not an int' in p for p in rep['rows']['L7_sound']),
              rep['rows']['L7_sound'][:3])
        check('combined known-bad: overall FAIL, problems span >=6 layers',
              not rep['ok'] and sum(1 for l in rep['layers'] if rep['rows'][l]) >= 6,
              {l: len(rep['rows'][l]) for l in rep['layers'] if rep['rows'][l]})
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # Declared-but-missing / malformed shapes fail by name, never crash or pass.
    cases = [
        ('missing assets.library file -> L2 named', u2,
         lambda dst: _edit(dst, 'assets.json',
                           lambda d: d.__setitem__('library', 'no/such.blend')),
         'L2_assets', 'no/such.blend'),
        ('unknown rig job -> L6b named', u2,
         lambda dst: _edit(dst, 'anim.json',
                           lambda d: d['rigs'].append({'job': 'U9-NOPE'})),
         'L6b_rigs', 'U9-NOPE'),
        ('duplicate written channel -> L4 named', u2,
         lambda dst: _edit(dst, 'anim.json',
                           lambda d: d['channels'].append(copy.deepcopy(d['channels'][0]))),
         'L4_anim', 'duplicate written channel'),
        ('look.params not a list -> L5 named, no crash', u2,
         lambda dst: _edit(dst, 'look.json', lambda d: d.__setitem__('params', {'x': 1})),
         'L5_look', 'not a list'),
        ('anim channel owner_kind typo -> L4 named', u2,
         lambda dst: _edit(dst, 'anim.json',
                           lambda d: d['channels'][0].__setitem__('owner_kind', 'OBJEC')),
         'L4_anim', 'OBJEC'),
    ]
    for name, src_spec, mutate, layer, needle in cases:
        tmp, dst = _mutated(src_spec, mutate)
        try:
            rep = run_preflight(dst, execute=False)
            check(name, not rep['ok'] and any(needle in p for p in rep['rows'][layer]),
                  rep['rows'][layer][:2])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    # Typed-field + empty-dict enumeration (REV-SYS-GEN-LAYER-PREFLIGHT):
    # presence-only probes let sound channel/start strings pass the FULL
    # preflight; empty-dict files returned [] from `if not x` guards. Every
    # mutation below must be named by its static probe.
    S1, _, _, _ = _load_spec(u1)
    S2, _, _, _ = _load_spec(u2)
    hide_name = E.hide_layer_name(u2)

    def probe_case(label, probe, base, mutate, needle):
        S = copy.deepcopy(base)
        mutate(S)
        probs = probe(S)
        check(label, any(needle in x for x in probs), probs[:2])

    type_cases = [
        ('sound channel string -> named', _probe_L7, S1,
         lambda S: S['sound']['strips'][0].__setitem__('channel', 'x'),
         'channel is not an int'),
        ('sound start string -> named', _probe_L7, S1,
         lambda S: S['sound']['strips'][0].__setitem__('start', 'y'),
         'start is not an int'),
        ('sound channel bool -> named', _probe_L7, S1,
         lambda S: S['sound']['strips'][0].__setitem__('channel', True),
         'channel is not an int'),
        ('sound start float -> named', _probe_L7, S1,
         lambda S: S['sound']['strips'][0].__setitem__('start', 1.5),
         'start is not an int'),
        ('sound name int -> named', _probe_L7, S1,
         lambda S: S['sound']['strips'][0].__setitem__('name', 3),
         'name is not a non-empty string'),
        ('render name int -> named', _probe_L0, S2,
         lambda S: S['render'].__setitem__('name', 3), 'render.name'),
        ('render look int -> named', _probe_L0, S2,
         lambda S: S['render'].__setitem__('look', 3), 'render.look'),
        ('render look FOO -> named (enum value)', _probe_L0, S2,
         lambda S: S['render'].__setitem__('look', 'FOO'),
         'not a view_settings.look value'),
        ('render look AgX - Punchy under Standard -> named', _probe_L0, S2,
         lambda S: S['render'].__setitem__('look', 'AgX - Punchy'),
         'not a view_settings.look value'),
        ('render look Medium Contrast under Standard -> named', _probe_L0, S2,
         lambda S: S['render'].__setitem__('look', 'Medium Contrast'),
         'not a view_settings.look value'),
        ('render look none lowercase -> named', _probe_L0, S2,
         lambda S: S['render'].__setitem__('look', 'none'),
         'not a view_settings.look value'),
        ('render world color len 4 -> named', _probe_L0, S2,
         lambda S: S['render']['world'].__setitem__('color', [0, 0, 0, 1]),
         'world.color is not exactly 3'),
        ('render world color len 2 -> named', _probe_L0, S2,
         lambda S: S['render']['world'].__setitem__('color', [0, 0]),
         'world.color is not exactly 3'),
        ('render world color len 0 -> named', _probe_L0, S2,
         lambda S: S['render']['world'].__setitem__('color', []),
         'world.color is not exactly 3'),
        ('render world color string -> named', _probe_L0, S2,
         lambda S: S['render']['world'].__setitem__('color', 'black'),
         'world.color is not exactly 3'),
        ('render world color bool element -> named', _probe_L0, S2,
         lambda S: S['render']['world'].__setitem__('color', [0, 0, True]),
         'world.color is not exactly 3'),
        ('render world color nan element -> named', _probe_L0, S2,
         lambda S: S['render']['world'].__setitem__('color', [0, 0, float('nan')]),
         'world.color is not exactly 3'),
        ('render exposure string -> named', _probe_L0, S2,
         lambda S: S['render'].__setitem__('exposure', '0'), 'render.exposure'),
        ('render gamma bool -> named', _probe_L0, S2,
         lambda S: S['render'].__setitem__('gamma', True), 'render.gamma'),
        ('render film_transparent int -> named', _probe_L0, S2,
         lambda S: S['render'].__setitem__('film_transparent', 0),
         'film_transparent is not a bool'),
        ('render frame_start bool -> named', _probe_L0, S2,
         lambda S: S['render'].__setitem__('frame_start', True), 'frame range'),
        ('render marker frame string -> named', _probe_L0, S2,
         lambda S: S['render']['markers'][0].__setitem__(1, 'x'), 'markers'),
        # KIT-SETS-OPTIONAL-2: declared-absent set refusals, by name.
        ('sets.library null no reason -> named', _probe_L1, S2,
         lambda S: S['sets'].__setitem__('library', None),
         'library_reason is missing'),
        ('sets.library null blank reason -> named', _probe_L1, S2,
         lambda S: S['sets'].update(library=None, library_reason='  '),
         'library_reason is missing'),
        ('sets.library null with rigid movers -> named', _probe_L1, S1,
         lambda S: S['sets'].update(library=None, library_reason='x'),
         'rigid_movers declares movers'),
        ('sets.library true -> named', _probe_L1, S2,
         lambda S: S['sets'].__setitem__('library', True),
         'must be an object {path, collection} or null'),
        ('rigid mover members string -> named', _probe_L1, S1,
         lambda S: list(S['sets']['groups']['rigid_movers'].values())[0]
         .__setitem__('members', 'B008 | Tray'),
         'members is not a non-empty list of names'),
        ('rigid mover members [int] -> named', _probe_L1, S1,
         lambda S: list(S['sets']['groups']['rigid_movers'].values())[0]
         .__setitem__('members', [3]),
         'members is not a non-empty list of names'),
        ('dictionary_rig owners list -> named', _probe_L1, S2,
         lambda S: S['dictionary_rig'].__setitem__('owners', ['x']),
         'dictionary_rig.owners'),
        ('assets group members string -> named', _probe_L2, S2,
         lambda S: list(S['assets']['groups'].values())[0]
         .__setitem__('members', 'Assignment | canoe'),
         'members is not a list of names'),
        ('assets group animated string -> named', _probe_L2, S2,
         lambda S: list(S['assets']['groups'].values())[0]
         .__setitem__('animated', 'yes'),
         'animated is neither bool nor list of names'),
        ('duplicate static channel -> named', _probe_L4, S2,
         lambda S: S['anim']['static'].append(
             copy.deepcopy(S['anim']['static'][0])),
         'duplicate static channel'),
        ('anim action missing -> named', _probe_L4, S2,
         lambda S: S['anim']['channels'][0].pop('action'), 'action missing'),
        ('anim extend bogus -> named', _probe_L4, S2,
         lambda S: S['anim']['channels'][0].__setitem__('extend', 'LOOP'),
         'extend'),
        ('look owner int -> named', _probe_L5, S2,
         lambda S: S['look']['params'][0].__setitem__('owner', 3),
         'owner missing or not a string'),
        ('look index bool -> named', _probe_L5, S2,
         lambda S: S['look']['params'][0].__setitem__('index', True),
         'index'),
        ('fades first string -> named', _probe_L5b, S2,
         lambda S: S['fades']['groups'][0].__setitem__('first', 'x'),
         'first is not an int frame'),
        ('fades members [int] -> named', _probe_L5b, S2,
         lambda S: S['fades']['groups'][0].__setitem__('members', [3]),
         'members is not a list of names'),
        ('camera lens string -> named', _probe_L6, S2,
         lambda S: S['camera']['data'].__setitem__('lens', '35'),
         'camera.data.lens'),
        ('camera clip string -> named', _probe_L6, S2,
         lambda S: S['camera']['data'].__setitem__('clip', 'x'),
         'camera.data.clip'),
        ('camera dof int -> named', _probe_L6, S2,
         lambda S: S['camera']['data'].__setitem__('dof', 0),
         'camera.data.dof is not a bool'),
        ('camera rig start string -> named', _probe_L6, S2,
         lambda S: S['camera']['rig'].__setitem__('start', 'x'),
         'camera.rig.start'),
        ('camera rail_resolution string -> named', _probe_L6, S2,
         lambda S: S['camera']['rig'].__setitem__('rail_resolution', '64'),
         'rail_resolution is not a positive int'),
        ('camera rig track FOO -> named (enum value)', _probe_L6, S2,
         lambda S: S['camera']['rig'].__setitem__('track', 'FOO'),
         'not in the track_axis vocabulary'),
        ('camera rig track TRACK_NEGATIVE_W -> named', _probe_L6, S2,
         lambda S: S['camera']['rig'].__setitem__('track', 'TRACK_NEGATIVE_W'),
         'not in the track_axis vocabulary'),
        ('camera rig track int -> named', _probe_L6, S2,
         lambda S: S['camera']['rig'].__setitem__('track', 3),
         'camera.rig.track is not a non-empty string'),
        ('camera rig up FOO -> named (enum value)', _probe_L6, S2,
         lambda S: S['camera']['rig'].__setitem__('up', 'FOO'),
         'not in the up_axis vocabulary'),
        ('camera rig up UP_W -> named', _probe_L6, S2,
         lambda S: S['camera']['rig'].__setitem__('up', 'UP_W'),
         'not in the up_axis vocabulary'),
        ('camera rig up int -> named', _probe_L6, S2,
         lambda S: S['camera']['rig'].__setitem__('up', 3),
         'camera.rig.up is not a non-empty string'),
        ('camera rig constraint typo -> named (no TRACK_TO fallthrough)',
         _probe_L6, S2,
         lambda S: S['camera']['rig'].__setitem__('constraint', 'DAMPED_TRAK'),
         'not in the rig constraint vocabulary'),
        ('camera rig constraint lowercase -> named', _probe_L6, S2,
         lambda S: S['camera']['rig'].__setitem__('constraint', 'damped_track'),
         'not in the rig constraint vocabulary'),
        ('camera rig constraint int -> named', _probe_L6, S2,
         lambda S: S['camera']['rig'].__setitem__('constraint', 3),
         'camera.rig.constraint is not a non-empty string'),
        ('anim rig job int -> named', _probe_L6b, S1,
         lambda S: S['anim']['rigs'][0].__setitem__('job', 3),
         'job missing or not a string'),
        ('hide runs string -> named', lambda S: _probe_L4b(S, u2), S2,
         lambda S: list(S[hide_name]['objects'].values())[0]
         .__setitem__('runs', 'x'),
         'runs/hidden_runs is not'),
        # KIT-TEXT-FACING: declaration judged by asset_place.facing_plan.
        ('facing wrong method -> named', lambda S: _probe_L6e(S, u2), S2,
         lambda S: S.__setitem__('u2-facing', dict(
             layer='facing', method='Track To TRACK_NEGATIVE_Z',
             facing=['Ink | canoe'])),
         'wrong method'),
        ('facing missing object -> named', lambda S: _probe_L6e(S, u2), S2,
         lambda S: S.__setitem__('u2-facing', dict(
             layer='facing', method=AP.FACING_METHOD, facing=['No such label'])),
         'missing from layout'),
        ('facing duplicate object -> named', lambda S: _probe_L6e(S, u2), S2,
         lambda S: S.__setitem__('u2-facing', dict(
             layer='facing', method=AP.FACING_METHOD,
             facing=['Ink | canoe', 'Ink | canoe'])),
         'duplicate object'),
        ('facing engraved census -> named', lambda S: _probe_L6e(S, u2), S2,
         lambda S: S.__setitem__('u2-facing', dict(
             layer='facing', method=AP.FACING_METHOD, facing=['Ink | canoe'],
             census={'Ink | canoe': {'kind': 'engraved'}})),
         'not label'),
    ]
    for label, probe, base, mutate, needle in type_cases:
        probe_case('known-bad: ' + label, probe, base, mutate, needle)
    empty_cases = [
        ('render {} names missing keys', _probe_L0, S2, 'render', 'scene_props'),
        ('sets {} names library/groups', _probe_L1, S2, 'sets', 'sets.library'),
        ('dictionary_rig {} names asset/control/rig', _probe_L1, S2,
         'dictionary_rig', 'dictionary_rig.rig'),
        ('assets {} names library/groups/procedural', _probe_L2, S2, 'assets',
         'assets.procedural'),
        ('assets {} desk_words named', _probe_L3, S2, 'assets', 'desk_words'),
        ('anim {} names channels/static', _probe_L4, S2, 'anim', 'anim.static'),
        ('anim {} names rigs', _probe_L6b, S2, 'anim', 'anim.rigs'),
        ('hide {} names objects', lambda S: _probe_L4b(S, u2), S2, hide_name,
         'objects missing or empty'),
        ('look {} names params', _probe_L5, S2, 'look', 'look.params'),
        ('fades {} names schema', _probe_L5b, S2, 'fades', 'schema'),
        ('camera {} names object/data/rig', _probe_L6, S2, 'camera',
         'camera.rig'),
        ('sound {} names strips', _probe_L7, S2, 'sound', 'sound.strips'),
        ('layout {} names objects', _probe_verify, S2, 'layout',
         'layout.objects'),
        ('INDEX {} names inputs', _probe_verify, S2, 'INDEX', 'INDEX.inputs'),
    ]
    for label, probe, base, fname, needle in empty_cases:
        probe_case('known-bad: ' + label, probe, base,
                   lambda S, f=fname: S.__setitem__(f, {}), needle)
    # KIT-SETS-OPTIONAL-2 positive: declared-absent set (Unit 5 shape)
    # passes _probe_L1 with no library problem.
    _S = copy.deepcopy(S2)
    _S['sets'].update(library=None, library_reason='inside the computer')
    _S['sets']['groups']['rigid_movers'] = {}
    _S = copy.deepcopy(S2)
    _S['u2-facing'] = dict(layer='facing', method=AP.FACING_METHOD,
                           facing=['Ink | canoe'])
    check('facing declared label FONT -> accepted by _probe_L6e',
          _probe_L6e(_S, u2) == [], _probe_L6e(_S, u2)[:2])
    check('sets.library null + reason, no movers -> accepted',
          not [x for x in _probe_L1(_S) if 'sets.library' in x],
          _probe_L1(_S)[:2])
    # Integration: an empty-dict file names its keys on the layer row in a
    # full (static) preflight pass, not only in the probe.
    for fname, layer, needle in (('render.json', 'L0_render', 'scene_props'),
                                 ('sound.json', 'L7_sound', 'sound.strips'),
                                 ('layout.json', 'verify', 'layout.objects')):
        tmp, dst = _mutated(u2, lambda d, f=fname: json.dump(
            {}, open(os.path.join(d, f), 'w')))
        try:
            rep = run_preflight(dst, execute=False)
            check('known-bad: empty %s named on %s row' % (fname, layer),
                  not rep['ok'] and any(needle in x for x in rep['rows'][layer]),
                  rep['rows'][layer][:2])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    # Enum controls: every declared vocabulary value passes its probe (a gate
    # that only ever fails is not proven), absent track/up/constraint keep
    # the rig defaults, world.color length 3 is the one good arity.
    for label, probe, base, mutate in (
            ('look None under Standard', _probe_L0, S2,
             lambda S: S['render'].__setitem__('look', 'None')),
            ('world color len 3', _probe_L0, S2,
             lambda S: S['render']['world'].__setitem__('color', [0.1, 0.2, 0.3]))):
        S = copy.deepcopy(base)
        mutate(S)
        check('control: %s passes' % label, probe(S) == [], probe(S)[:2])
    for field, vocab in (('track', TRACK_AXES), ('up', UP_AXES),
                         ('constraint', CAMERA_CONSTRAINTS)):
        bad = []
        for v in vocab:
            S = copy.deepcopy(S2)
            S['camera']['rig'][field] = v
            bad += [x for x in _probe_L6(S) if 'vocabulary' in x]
        check('control: every %s vocabulary value passes' % field, not bad, bad)
    S = copy.deepcopy(S2)
    for k in ('track', 'up', 'constraint'):
        S['camera']['rig'].pop(k, None)
    check('control: absent track/up/constraint keep rig defaults',
          not [x for x in _probe_L6(S) if 'vocabulary' in x], _probe_L6(S)[:2])

    # Duplicate channel orderings (keyed/static x channels/static lists,
    # either row first): every ordering named, replaced_by reference rows
    # and distinct triples are controls.
    def _dup_row(kind):
        row = dict(owner='Dup | probe', owner_kind='OBJECT', path='location',
                   index=0, action='DupAction')
        if kind == 'keyed':
            row['keys'] = [dict(co=[1.0, 0.0], hl=[1.0, 0.0], hr=[1.0, 0.0],
                                ipo='CONSTANT', h1='FREE', h2='FREE')]
        else:
            row['value'] = 0.5
        return row
    dup_misses = []
    for first_list in ('channels', 'static'):
        for second_list in ('channels', 'static'):
            for first_kind in ('keyed', 'static'):
                for second_kind in ('keyed', 'static'):
                    S = {'anim': {'channels': [], 'static': []}}
                    S['anim'][first_list].append(_dup_row(first_kind))
                    S['anim'][second_list].append(_dup_row(second_kind))
                    probs = _probe_L4(S)
                    if not any('duplicat' in x for x in probs):
                        dup_misses.append((first_list, first_kind,
                                           second_list, second_kind, probs))
    check('known-bad: duplicate channel, all 16 list/kind orderings named',
          not dup_misses, dup_misses)
    S = {'anim': {'channels': [_dup_row('keyed'),
                               dict(_dup_row('static'), replaced_by='rig')],
                  'static': [dict(_dup_row('keyed'), index=1)]}}
    check('control: replaced_by + distinct triple, no duplicate named',
          not [x for x in _probe_L4(S) if 'duplicat' in x], _probe_L4(S))
    S = {'anim': {'channels': [dict(_dup_row('keyed'), owner=['x'])],
                  'static': []}}
    check('known-bad: unhashable owner named, probe does not crash',
          any('owner missing' in x for x in _probe_L4(S)), _probe_L4(S))


    # Enum consumption enumeration (REV-SYS-GEN-LAYER-PREFLIGHT-3 re-scope):
    # live builder modules classify clean, and every drift shape -- new enum
    # attribute, known enum from a wrong field, literal typo, literal-only
    # enum from spec, unknown .new receiver/type, spec-derived constraint,
    # computed setattr, new dispatch field, dispatch literal outside the
    # vocabulary -- fails closed by name on synthetic mutated source.
    sites, eprobs = enum_consumption()
    check('enum consumption: live builder modules classified, none unclassified',
          not eprobs and len(sites) >= 100, eprobs[:3] or len(sites))
    live_src = _builder_modules()

    def enum_mutant(label, mod, old, new, needle):
        assert old in live_src[mod], (label, mod, old)
        mutated = dict(live_src)
        mutated[mod] = live_src[mod].replace(old, new, 1)
        _, mp = enum_consumption(mutated)
        check('known-bad: enum enumeration %s -> named' % label,
              any(needle in x for x in mp), mp[:3])

    enum_mutant('new enum attribute from spec', 'build_unit',
                "emp.rotation_mode = lo['rot_mode']",
                "emp.rotation_mode = lo['rot_mode']; emp.blend_type = lo['blend']",
                'blend_type assigned but unclassified')
    enum_mutant('known enum from wrong field', 'build_unit',
                "emp.rotation_mode = lo['rot_mode']",
                "emp.rotation_mode = lo['other']",
                "rotation_mode from ('field', 'other')")
    enum_mutant('literal enum typo', 'rigs',
                "fp = pen.constraints.new('FOLLOW_PATH')",
                "fp = pen.constraints.new('FOLLOW_PAT')",
                "constraints.new type 'FOLLOW_PAT'")
    enum_mutant('literal-only enum from spec', 'fades',
                "v.targets[0].id_type = 'OBJECT'",
                "v.targets[0].id_type = spec['id_type']",
                "id_type from ('field', 'id_type')")
    enum_mutant('unknown .new receiver', 'build_unit',
                "emp.rotation_mode = lo['rot_mode']",
                "emp.rotation_mode = lo['rot_mode']; x = bpy.data.meshes.new('m')",
                ".new() on unclassified receiver")
    enum_mutant('spec-derived constraint type', 'rigs',
                "tt = cam.constraints.new('TRACK_TO')",
                "tt = cam.constraints.new(rig['constraint'])",
                "constraints.new type from ('field', 'constraint')")
    enum_mutant('computed setattr', 'build_unit',
                "emp.rotation_mode = lo['rot_mode']",
                "emp.rotation_mode = lo['rot_mode']; setattr(emp, lo['attr'], 1)",
                'computed setattr is unclassified')
    enum_mutant('new dispatch field', 'build_unit',
                "emp.rotation_mode = lo['rot_mode']",
                "emp.rotation_mode = lo['rot_mode']; x = lo.get('blend') == 'ADD'",
                "dispatch on unclassified spec field 'blend'")
    enum_mutant('dispatch literal outside vocabulary', 'rigs',
                "rig.get('constraint') == 'DAMPED_TRACK'",
                "rig.get('constraint') == 'DAMPED_TRAK'",
                "dispatch on 'constraint' against ('DAMPED_TRAK',)")
    enum_mutant('pencil modifier dispatch typo', 'rigs',
                "d['modifier'] == 'GENERATOR'",
                "d['modifier'] == 'GENERATER'",
                "dispatch on 'modifier' against ('GENERATER',)")
    # Enum probe controls: every vocabulary value passes, invalid named.
    bad = []
    for v in ROTATION_MODES:
        S = copy.deepcopy(S1)
        next(iter(S['layout']['objects'].values()))['rot_mode'] = v
        bad += [x for x in _probe_L1(S) if 'rot_mode' in x]
    check('control: every rot_mode vocabulary value passes', not bad, bad)
    S = copy.deepcopy(S1)
    S['layout']['objects']['B001 | Words']['rot_mode'] = 'FOO'
    check('known-bad: desk-word root rot_mode FOO named (preflight-3 hole)',
          any('rot_mode' in x and 'B001 | Words' in x for x in _probe_L1(S)),
          _probe_L1(S)[:2])
    pencil = json.load(open(os.path.join(
        ROOT, 'unit1-fix2', 'spec', 'u1-pencil-path.json')))
    bad = []
    for v in FUNCTION_TYPES:
        ps = copy.deepcopy(pencil)
        ps['tilt']['function_type'] = v
        bad += _pencil_spec_problems(ps)
    for v in FCURVE_MODIFIERS:
        ps = copy.deepcopy(pencil)
        ps['heading']['modifier'] = v
        if v == 'FNGENERATOR':
            ps['heading'].update(function_type='SIN', amplitude=1.0,
                                 phase_multiplier=1.0, phase_offset=0.0,
                                 value_offset=0.0)
        bad += _pencil_spec_problems(ps)
    check('control: pencil modifier/function_type vocabularies pass',
          not bad, bad[:2])
    for label, mutate, needle in (
            ('modifier FOO', lambda ps: ps['heading'].__setitem__('modifier', 'FOO'),
             'heading.modifier'),
            ('function_type FOO',
             lambda ps: ps['tilt'].__setitem__('function_type', 'FOO'),
             'tilt.function_type'),
            ('mapping_end FOO',
             lambda ps: ps['bevel'].__setitem__('mapping_end', 'FOO'),
             'bevel.mapping_end')):
        ps = copy.deepcopy(pencil)
        mutate(ps)
        check('known-bad: pencil %s named' % label,
              any(needle in x for x in _pencil_spec_problems(ps)),
              _pencil_spec_problems(ps)[:2])
    # Duplicate identity is owner_kind-resolved: same triple under different
    # kinds writes different IDs (control); DATA collides with the OBJECT
    # exposed property it keys (known-bad); same-kind still duplicate.
    for kind in ('MATERIAL', 'SHAPE_KEY', 'DATA'):
        S = {'anim': {'channels': [_dup_row('keyed'),
                                   dict(_dup_row('keyed'), owner_kind=kind)],
                      'static': []}}
        check('control: OBJECT vs %s same triple is not a duplicate' % kind,
              not [x for x in _probe_L4(S) if 'duplicat' in x], _probe_L4(S))
    S = {'anim': {'channels': [
        dict(_dup_row('keyed'), owner_kind='DATA'),
        dict(_dup_row('keyed'), path='["data|location|0"]', index=0)],
        'static': []}}
    check('known-bad: DATA vs OBJECT exposed property duplicate named',
          any('duplicat' in x for x in _probe_L4(S)), _probe_L4(S))
    S = {'anim': {'channels': [dict(_dup_row('static'), path='rotation_mode')],
                  'static': []}}
    check('known-bad: static channel number to enum attribute named',
          any('enum attribute rotation_mode' in x for x in _probe_L4(S)),
          _probe_L4(S))
    S = copy.deepcopy(S2)
    S['look']['params'][0]['extend'] = 'FOO'
    check('known-bad: look extend FOO named',
          any('extend' in x for x in _probe_L5(S)), _probe_L5(S)[:2])

    # Full preflight (execute=True): invalid enum values + world arity +
    # static-before-keyed duplicate in ONE spec must be named on their
    # layers by the admission gate itself, not only by the static probes.
    def enum_bad(dst):
        _edit(dst, 'render.json', lambda d: (d.__setitem__('look', 'FOO'),
                                            d['world'].__setitem__(
                                                'color', [0, 0, 0, 1])))
        _edit(dst, 'camera.json', lambda d: d['rig'].update(
            track='FOO', up='FOO', constraint='DAMPED_TRAK'))
        _edit(dst, 'look.json', lambda d: d['params'][0].__setitem__(
            'extend', 'FOO'))
        def dup(d):
            first = copy.deepcopy(d['channels'][0])
            static_first = {k: first[k] for k in
                            ('owner', 'owner_kind', 'path', 'index', 'action')}
            static_first['value'] = 0.5
            d['channels'].insert(0, static_first)   # static before keyed
        _edit(dst, 'anim.json', dup)
    tmp, dst = _mutated(u2, enum_bad)
    try:
        rep = run_preflight(dst)   # execute=True, the admission gate
        for layer, needle in (('L0_render', 'not a view_settings.look value'),
                              ('L0_render', 'world.color is not exactly 3'),
                              ('L6_camera', 'track_axis vocabulary'),
                              ('L6_camera', 'up_axis vocabulary'),
                              ('L6_camera', 'rig constraint vocabulary'),
                              ('L5_look', 'extend'),
                              ('L4_anim', 'duplicates static channel')):
            check('full preflight: %s named on %s' % (needle, layer),
                  any(needle in x for x in rep['rows'][layer]),
                  rep['rows'][layer][:3])
        check('full preflight: enum known-bad overall FAIL', not rep['ok'])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


    # Full preflight (execute=True), Unit 1: the preflight-3 hole itself --
    # desk-word root rot_mode='FOO' -- plus pencil modifier/function_type,
    # named by the admission gate. Pencil spec is copied to scratch and the
    # copied anim.json pointed at it; the shared spec is never mutated.
    def u1_enum_bad(dst):
        _edit(dst, 'layout.json', lambda d: d['objects']['B001 | Words']
              .__setitem__('rot_mode', 'FOO'))
        ps = json.load(open(os.path.join(
            ROOT, 'unit1-fix2', 'spec', 'u1-pencil-path.json')))
        ps['heading']['modifier'] = 'FOO'
        ps['tilt']['function_type'] = 'FOO'
        bad_pencil = os.path.join(os.path.dirname(dst), 'pencil-bad.json')
        json.dump(ps, open(bad_pencil, 'w'))
        _edit(dst, 'anim.json', lambda d: d['rigs'][0].__setitem__(
            'spec', bad_pencil))
    tmp, dst = _mutated(u1, u1_enum_bad)
    try:
        rep = run_preflight(dst)   # execute=True, the admission gate
        for layer, needle in (('L1_sets', 'rot_mode'),
                              ('L6b_rigs', 'heading.modifier'),
                              ('L6b_rigs', 'tilt.function_type')):
            check('full preflight unit1: %s named on %s' % (needle, layer),
                  any(needle in x for x in rep['rows'][layer]),
                  rep['rows'][layer][:3])
        check('full preflight unit1: enum known-bad overall FAIL',
              not rep['ok'])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    tmp, dst = _mutated(u2, lambda d: os.remove(os.path.join(d, 'render.json')))
    try:
        rep = run_preflight(dst, execute=False)
        check('missing render.json -> L0 named, never vacuous pass',
              not rep['ok'] and any('render.json' in p for p in rep['rows']['L0_render']),
              rep['rows']['L0_render'][:2])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    rep = run_preflight(os.path.join(ROOT, 'work', 'preflight-scratch', 'no-such-spec'),
                        execute=False)
    check('missing spec dir -> FAIL by name', not rep['ok'] and rep['problems'],
          rep['problems'][:2])
    scratch = os.path.join(ROOT, 'work', 'preflight-scratch')
    os.makedirs(scratch, exist_ok=True)
    empty = tempfile.mkdtemp(prefix='empty-', dir=scratch)
    try:
        rep = run_preflight(empty, execute=False)
        check('empty spec dir -> problems on layers, never vacuous pass',
              not rep['ok'] and len(rep['problems']) >= 5, rep['problems'][:3])
    finally:
        shutil.rmtree(empty, ignore_errors=True)
    # Census through a symlink: the CI snapshot symlinks every .blend
    # input, and the zstd CLI refuses a symlinked path, so census must
    # decompress the bytes it read (U3-PREFLIGHT-SELFTEST-FAIL).
    import blend_census
    linkdir = tempfile.mkdtemp(prefix='census-link-', dir=scratch)
    try:
        link = os.path.join(linkdir, 'workshop_set.blend')
        os.symlink(os.path.join(ROOT, 'kit', 'workshop_set.blend'), link)
        try:
            colls = blend_census.census(link)['collections']
            detail = colls
        except Exception as e:
            colls, detail = [], '%s: %s' % (type(e).__name__, e)
        check('census via symlinked .blend (snapshot shape) reads set',
              'Workshop set' in colls and 'Workshop environment' in colls,
              detail)
    finally:
        shutil.rmtree(linkdir, ignore_errors=True)

    print('PREFLIGHT SELFTEST %s (%d failures)' % ('PASS' if not fails else 'FAIL', len(fails)))
    return not fails


def main(argv):
    if '--selftest' in argv or '--ci' in argv:
        return 0 if selftest() else 1
    args = [a for a in argv if not a.startswith('--')]
    if not args:
        print(__doc__)
        return 2
    rep = run_preflight(args[0] if os.path.isabs(args[0]) else os.path.join(ROOT, args[0]))
    if '--json' in argv:
        print(json.dumps(rep, indent=1, default=str))
    else:
        print_report(rep)
    return 0 if rep['ok'] else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
