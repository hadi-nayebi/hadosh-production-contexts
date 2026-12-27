import bpy, json, sys, os, inspect, mathutils
P = '/home/hatch/workspace/projects/section-zero-blender'
sys.path.insert(0, P + '/kit')
out = {}
# (a) grid.blend contents vs grid_asset constants
import grid_asset as G
with bpy.data.libraries.load(P + '/kit/assets/grid.blend', link=False) as (src, dst):
    out['grid_collections'] = sorted(src.collections)
    out['grid_node_groups'] = sorted(src.node_groups)
    out['grid_materials'] = sorted(src.materials)
want = dict(collections=[G.COLL_GRID, G.COLL_RING, G.COLL_SPINDLE], node_groups=[G.GN_WIDTH, G.GN_DASH],
            materials=[G.MAT, G.MAT_RING, G.MAT_BRASS, G.MAT_RULER])
out['grid_missing'] = {k: [n for n in v if n not in out['grid_' + k]] for k, v in want.items()}
# (b) real link of all 41 arrow/leader materials via build_unit.L2c_link_arrow_materials, then resolve_material
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.argv = ['x', '--', 'dummy', 'dummy']
import importlib.util
spec = importlib.util.spec_from_file_location('build_unit', P + '/kit/build_unit.py')
bu = importlib.util.module_from_spec(spec); spec.loader.exec_module(bu)
import arrow_layer as AL
names = json.load(open('/tmp/rvc1/matnames.json'))
plan = {'arrows': [{'material': {'shaft': names, 'head': names[0]}}], 'leaders': []}
d = P + '/unit3-build/spec'
linked = bu.L2c_link_arrow_materials(bpy.context.scene, d, plan)
res = {}
for n in names:
    try:
        m = AL.resolve_material(bpy, n, 'probe'); res[n] = 'ok lib=%s' % (m.library.filepath if m.library else None)
    except Exception as e:
        res[n] = 'FAIL %s' % e
out['linked_count'] = len(linked); out['resolve_fail'] = [n for n, v in res.items() if not v.startswith('ok')]
out['all_linked_not_local'] = all(m.library is not None for m in bpy.data.materials if m.name in names)
again = bu.L2c_link_arrow_materials(bpy.context.scene, d, plan)
out['second_call_links'] = len(again)
out['dup_after_second'] = [n for n in names if len([m for m in bpy.data.materials if m.name == n]) != 1]
try:
    bu.L2c_link_arrow_materials(bpy.context.scene, d, {'arrows': [{'material': {'shaft': ['Map | nosuch'], 'head': 'Map | nosuch'}}], 'leaders': []})
    out['absent_refuses'] = False
except AssertionError as e:
    out['absent_refuses'] = 'Map | nosuch' in str(e)
out['materials_after_absent'] = len(bpy.data.materials)
# (c) real API for fake additions
me = bpy.data.meshes.new('t'); me.from_pydata([(0,0,0),(1,0,0),(0,1,0)], [], [(0,1,2)])
out['from_pydata_sig'] = str(inspect.signature(type(me).from_pydata)) if hasattr(type(me).from_pydata, '__wrapped__') else 'ok'
out['poly_use_smooth_default'] = me.polygons[0].use_smooth
ob = bpy.data.objects.new('t', me)
out['obj_attrs'] = {a: hasattr(ob, a) for a in ('matrix_parent_inverse', 'color', 'active_material')}
M = mathutils.Matrix()
out['matrix'] = dict(to_scale=tuple(M.to_scale()), q_angle=M.to_quaternion().angle, identity_ret=repr(M.identity()))
ng = bpy.data.node_groups.new('t', 'GeometryNodeTree')
out['ng_items_tree'] = hasattr(ng.interface, 'items_tree')
s = ng.interface.new_socket('W', in_out='INPUT', socket_type='NodeSocketFloat')
out['socket_fields'] = {a: hasattr(s, a) for a in ('name', 'in_out', 'socket_type', 'identifier')}
# linking a collection name a file lacks
with bpy.data.libraries.load(P + '/kit/assets/grid.blend', link=True) as (src, dst):
    dst.collections = ['NoSuchCollection']
out['missing_coll_after_link'] = [c for c in dst.collections]
print('BPROBE ' + json.dumps(out, default=str))
