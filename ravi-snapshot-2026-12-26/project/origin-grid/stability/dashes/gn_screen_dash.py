"""FA-J32 (Hadi Dec 24 2026 23:02): dashed lines keep a constant dash/gap length ON SCREEN.
As the camera nears a line, more dashes appear; no long breaks. One object per dashed line,
one Geometry Nodes modifier, no per-frame keys. Pure-Python mirror + proof: dashmath.py, proof.py.

Use inside Blender (apply sessions):
    import sys; sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability/dashes')
    import gn_screen_dash as gd
    ob = gd.make_dash_line('Dash | canoe', start=hub_far_empty, end=tip_empty, camera=sc.camera,
                           dash_px=50, gap_px=41, phase_px=0, radius=shaft_radius,
                           material=shaft.active_material, color=shaft.color, collection=coll)
Start/End are objects (Hub empties, or empties parented to the moving end) so the line follows them.
The dash pattern is locked at Start (s = 0 there): dash where (s - phase) mod (dash+gap) < dash,
s = on-screen arc length in px from Start. `trim` (0..1) hides the line from Start toward End
(animate it with 2 keys to make dashes vanish toward the tip, like the old per-dash lag).
"""
import bpy

GROUP = 'SZ Screen Dash'
NEAR = 0.01


def _sock(nt, name, typ, default=None, minv=None):
    s = nt.interface.new_socket(name, in_out='INPUT', socket_type=typ)
    if default is not None: s.default_value = default
    if minv is not None and hasattr(s, 'min_value'): s.min_value = minv
    return s


def _out(node, *names):
    for n in names:
        if n in node.outputs: return node.outputs[n]
    return node.outputs[0]


def build_group():
    if GROUP in bpy.data.node_groups: return bpy.data.node_groups[GROUP]
    nt = bpy.data.node_groups.new(GROUP, 'GeometryNodeTree')
    nt.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    _sock(nt, 'Geometry', 'NodeSocketGeometry')
    for nm in ('Start', 'End', 'Camera'): _sock(nt, nm, 'NodeSocketObject')
    _sock(nt, 'Dash px', 'NodeSocketFloat', 50.0, 0.1); _sock(nt, 'Gap px', 'NodeSocketFloat', 41.0, 0.0)
    _sock(nt, 'Phase px', 'NodeSocketFloat', 0.0); _sock(nt, 'Radius', 'NodeSocketFloat', 0.003, 0.0)
    _sock(nt, 'Samples', 'NodeSocketInt', 4096, 2)
    _sock(nt, 'Lens', 'NodeSocketFloat', 35.0); _sock(nt, 'Sensor', 'NodeSocketFloat', 36.0)
    _sock(nt, 'Res X', 'NodeSocketFloat', 1280.0); _sock(nt, 'Trim', 'NodeSocketFloat', 0.0, 0.0)
    _sock(nt, 'Material', 'NodeSocketMaterial')
    N = nt.nodes; L = nt.links
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')

    def math(op, a=None, b=None):
        m = N.new('ShaderNodeMath'); m.operation = op
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): m.inputs[i].default_value = v
            else: L.new(v, m.inputs[i])
        return m.outputs[0]

    def oinfo(sock):
        o = N.new('GeometryNodeObjectInfo'); o.transform_space = 'RELATIVE'
        L.new(gi.outputs[sock], o.inputs['Object']); return o
    a, b, c = oinfo('Start'), oinfo('End'), oinfo('Camera')
    line = N.new('GeometryNodeCurvePrimitiveLine')
    L.new(a.outputs['Location'], line.inputs['Start']); L.new(b.outputs['Location'], line.inputs['End'])
    res = N.new('GeometryNodeResampleCurve'); res.mode = 'COUNT'
    L.new(line.outputs[0], res.inputs['Curve']); L.new(gi.outputs['Samples'], res.inputs['Count'])
    geo = res.outputs[0]
    # camera space -> screen px (Blender camera looks down -Z; sensor fit horizontal).
    # Parent-only (KIT-MULTI-HUB-ZFIX-2): Input Position is the modifier object's local
    # space and the camera Object Info is RELATIVE to that same object, so the two
    # transforms cancel the object's own placement -- a dash object parented to a hub
    # (grid Z rulers) measures the identical dash pattern as an identity one (measured
    # in Blender, work/kit-multi-hub-zfix-2/). Do NOT add a Self Object world transform
    # here: that double-counts the hub offset against the RELATIVE camera transform.
    inv = N.new('FunctionNodeInvertMatrix'); L.new(c.outputs['Transform'], inv.inputs['Matrix'])
    tp = N.new('FunctionNodeTransformPoint')
    L.new(N.new('GeometryNodeInputPosition').outputs[0], tp.inputs['Vector'])
    L.new(_out(inv, 'Matrix'), tp.inputs['Transform'])
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(tp.outputs[0], sep.inputs[0])
    depth = math('MULTIPLY', sep.outputs['Z'], -1.0)
    valid = N.new('FunctionNodeCompare'); valid.data_type = 'FLOAT'; valid.operation = 'GREATER_THAN'
    L.new(depth, valid.inputs[0]); valid.inputs[1].default_value = NEAR
    k = math('MULTIPLY', math('DIVIDE', gi.outputs['Lens'], gi.outputs['Sensor']), gi.outputs['Res X'])
    sx = math('MULTIPLY', math('DIVIDE', sep.outputs['X'], depth), k)
    sy = math('MULTIPLY', math('DIVIDE', sep.outputs['Y'], depth), k)
    scr = N.new('ShaderNodeCombineXYZ'); L.new(sx, scr.inputs[0]); L.new(sy, scr.inputs[1])
    # previous sample (index-1, clamped) -> on-screen segment length, zero where either end is behind the camera
    idx = N.new('GeometryNodeInputIndex')
    prev_i = math('MAXIMUM', math('SUBTRACT', idx.outputs[0], 1.0), 0.0)

    def sample(val, dtype):
        si = N.new('GeometryNodeSampleIndex'); si.data_type = dtype; si.domain = 'POINT'
        L.new(geo, si.inputs['Geometry']); L.new(val, si.inputs['Value']); L.new(prev_i, si.inputs['Index'])
        return si.outputs[0]
    pscr = sample(scr.outputs[0], 'FLOAT_VECTOR'); pval = sample(valid.outputs[0], 'BOOLEAN')
    dist = N.new('ShaderNodeVectorMath'); dist.operation = 'DISTANCE'
    L.new(scr.outputs[0], dist.inputs[0]); L.new(pscr, dist.inputs[1])
    both = N.new('FunctionNodeBooleanMath'); both.operation = 'AND'
    L.new(valid.outputs[0], both.inputs[0]); L.new(pval, both.inputs[1])
    seg = math('MULTIPLY', _out(dist, 'Value'), both.outputs[0])
    acc = N.new('GeometryNodeAccumulateField'); acc.data_type = 'FLOAT'; acc.domain = 'POINT'
    L.new(seg, acc.inputs[0])
    s = _out(acc, 'Leading')                       # inclusive running sum = arc px from Start
    period = math('ADD', gi.outputs['Dash px'], gi.outputs['Gap px'])
    ph = math('FLOORED_MODULO', math('SUBTRACT', s, gi.outputs['Phase px']), period)
    isdash = N.new('FunctionNodeCompare'); isdash.data_type = 'FLOAT'; isdash.operation = 'LESS_THAN'
    L.new(ph, isdash.inputs[0]); L.new(gi.outputs['Dash px'], isdash.inputs[1])
    sp = N.new('GeometryNodeSplineParameter')
    shown = N.new('FunctionNodeCompare'); shown.data_type = 'FLOAT'; shown.operation = 'GREATER_EQUAL'
    L.new(_out(sp, 'Factor'), shown.inputs[0]); L.new(gi.outputs['Trim'], shown.inputs[1])
    keep = N.new('FunctionNodeBooleanMath'); keep.operation = 'AND'
    L.new(isdash.outputs[0], keep.inputs[0]); L.new(shown.outputs[0], keep.inputs[1])
    st = N.new('GeometryNodeStoreNamedAttribute'); st.data_type = 'BOOLEAN'; st.domain = 'POINT'
    st.inputs['Name'].default_value = 'sz_keep'
    L.new(geo, st.inputs['Geometry']); L.new(keep.outputs[0], st.inputs['Value'])
    c2m = N.new('GeometryNodeCurveToMesh'); L.new(st.outputs[0], c2m.inputs['Curve'])
    rd = N.new('GeometryNodeInputNamedAttribute'); rd.data_type = 'BOOLEAN'; rd.inputs['Name'].default_value = 'sz_keep'
    notk = N.new('FunctionNodeBooleanMath'); notk.operation = 'NOT'; L.new(_out(rd, 'Attribute'), notk.inputs[0])
    dl = N.new('GeometryNodeDeleteGeometry'); dl.domain = 'POINT'
    L.new(c2m.outputs[0], dl.inputs['Geometry']); L.new(notk.outputs[0], dl.inputs['Selection'])
    m2c = N.new('GeometryNodeMeshToCurve'); L.new(dl.outputs[0], m2c.inputs['Mesh'])
    circ = N.new('GeometryNodeCurvePrimitiveCircle'); circ.inputs['Resolution'].default_value = 10
    L.new(gi.outputs['Radius'], circ.inputs['Radius'])
    tube = N.new('GeometryNodeCurveToMesh'); L.new(m2c.outputs[0], tube.inputs['Curve'])
    L.new(circ.outputs['Curve'], tube.inputs['Profile Curve'])
    if 'Fill Caps' in tube.inputs: tube.inputs['Fill Caps'].default_value = True
    sm = N.new('GeometryNodeSetMaterial'); L.new(tube.outputs[0], sm.inputs['Geometry'])
    L.new(gi.outputs['Material'], sm.inputs['Material'])
    L.new(sm.outputs[0], go.inputs[0])
    return nt


def _ident(nt, name):
    for it in nt.interface.items_tree:
        if getattr(it, 'in_out', None) == 'INPUT' and it.name == name: return it.identifier
    raise KeyError(name)


def make_dash_line(name, start, end, camera, dash_px=50.0, gap_px=41.0, phase_px=0.0, radius=0.003,
                   material=None, color=(1, 1, 1, 1), collection=None, samples=4096, res_x=None):
    """One dashed line = one object with the GN modifier. Start/End and Camera are read
    RELATIVE to this object, so the object may be parented (grid Z rulers sit on their hub)
    and measures the same dashes as at identity; a fresh object starts at identity."""
    nt = build_group()
    me = bpy.data.meshes.new(name + ' base')                 # empty base; GN builds everything
    ob = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    ob.matrix_world = ob.matrix_world.Identity(4)
    ob.color = color
    md = ob.modifiers.new('Screen dash', 'NODES'); md.node_group = nt
    sc = bpy.context.scene
    vals = {'Start': start, 'End': end, 'Camera': camera, 'Dash px': float(dash_px), 'Gap px': float(gap_px),
            'Phase px': float(phase_px), 'Radius': float(radius), 'Samples': int(samples),
            'Lens': float(camera.data.lens), 'Sensor': float(camera.data.sensor_width),
            'Res X': float(res_x or sc.render.resolution_x * sc.render.resolution_percentage / 100.),
            'Trim': 0.0, 'Material': material}
    for k, v in vals.items():
        if v is not None: md[_ident(nt, k)] = v
    # lens follows the camera data live (driver, not keys)
    fc = ob.driver_add('modifiers["Screen dash"]["%s"]' % _ident(nt, 'Lens'))
    var = fc.driver.variables.new(); var.name = 'lens'; var.type = 'SINGLE_PROP'
    var.targets[0].id_type = 'CAMERA'; var.targets[0].id = camera.data; var.targets[0].data_path = 'lens'
    fc.driver.expression = 'lens'
    return ob


def key_trim(ob, frames_vals):
    """Animate the hide-from-Start factor with a few keys, e.g. [(1820, 0.), (1871, 1.)]."""
    p = 'modifiers["Screen dash"]["%s"]' % _ident(ob.modifiers['Screen dash'].node_group, 'Trim')
    for f, v in frames_vals:
        ob.modifiers['Screen dash'][_ident(ob.modifiers['Screen dash'].node_group, 'Trim')] = v
        ob.keyframe_insert(p, frame=f)
