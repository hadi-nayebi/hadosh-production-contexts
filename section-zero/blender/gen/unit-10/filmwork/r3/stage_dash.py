"""CI-only depth rulers for the public GEN grid.

The production dash module is external to this checkout. This replacement
preserves the grid's native NodeTree interface for the English map's z+/z-
rulers. It measures distances in camera pixels, including perspective.
It does not replace the GEN grid mesh, its width group, or its materials.
"""
import bpy
import grid_asset as ga


def build_group():
    tree = bpy.data.node_groups.new(ga.GN_DASH, 'GeometryNodeTree')
    tree['origin'] = 'Unit 10 public survey depth rulers'
    tree.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    ga._sock(tree, 'Geometry', 'NodeSocketGeometry')
    for name in ('Start', 'End', 'Camera'):
        ga._sock(tree, name, 'NodeSocketObject')
    for name, value in (('Radius', .001), ('Dash', 20.), ('Gap', 16.), ('Pixels', 1244.)):
        ga._sock(tree, name, 'NodeSocketFloat', value)
    ga._sock(tree, 'Material', 'NodeSocketMaterial')
    new, link = tree.nodes.new, tree.links.new
    source, sink = new('NodeGroupInput'), new('NodeGroupOutput')
    inputs = source.outputs

    def scalar(operation, a, b):
        n = new('ShaderNodeMath')
        n.operation = operation
        link(a, n.inputs[0])
        if isinstance(b, (int, float)):
            n.inputs[1].default_value = b
        else:
            link(b, n.inputs[1])
        return n.outputs[0]

    def info(key):
        n = new('GeometryNodeObjectInfo')
        n.transform_space = 'RELATIVE'
        link(inputs[key], n.inputs['Object'])
        return n.outputs

    start = info('Start')['Location']
    end = info('End')['Location']
    inv = new('FunctionNodeInvertMatrix')
    link(info('Camera')['Transform'], inv.inputs[0])

    def project(vec):
        p = new('FunctionNodeTransformPoint')
        link(inv.outputs[0], p.inputs['Transform'])
        link(vec, p.inputs['Vector'])
        xyz = new('ShaderNodeSeparateXYZ')
        link(p.outputs[0], xyz.inputs[0])
        depth = scalar('MAXIMUM', scalar('MULTIPLY', xyz.outputs['Z'], -1.), .0001)
        focal = scalar('DIVIDE', inputs['Pixels'], depth)
        xy = new('ShaderNodeCombineXYZ')
        for axis in ('X', 'Y'):
            link(scalar('MULTIPLY', xyz.outputs[axis], focal), xy.inputs[axis])
        return xy.outputs[0]

    length = new('ShaderNodeVectorMath')
    length.operation = 'DISTANCE'
    link(project(start), length.inputs[0])
    link(project(new('GeometryNodeInputPosition').outputs[0]), length.inputs[1])
    period = scalar('ADD', inputs['Dash'], inputs['Gap'])
    phase = scalar('MODULO', length.outputs['Value'], period)

    line = new('GeometryNodeMeshLine')
    line.mode = 'END_POINTS'
    line.count_mode = 'TOTAL'
    line.inputs['Count'].default_value = 1025
    link(start, line.inputs[2])
    link(end, line.inputs[3])
    cut = new('GeometryNodeDeleteGeometry')
    cut.domain = 'POINT'
    link(line.outputs['Mesh'], cut.inputs['Geometry'])
    link(scalar('GREATER_THAN', phase, inputs['Dash']), cut.inputs['Selection'])
    spline = new('GeometryNodeMeshToCurve')
    link(cut.outputs[0], spline.inputs['Mesh'])
    circle = new('GeometryNodeCurvePrimitiveCircle')
    circle.inputs['Resolution'].default_value = 6
    link(inputs['Radius'], circle.inputs['Radius'])
    tubes = new('GeometryNodeCurveToMesh')
    link(spline.outputs[0], tubes.inputs['Curve'])
    link(circle.outputs['Curve'], tubes.inputs['Profile Curve'])
    mat = new('GeometryNodeSetMaterial')
    link(tubes.outputs[0], mat.inputs['Geometry'])
    link(inputs['Material'], mat.inputs['Material'])
    link(mat.outputs[0], sink.inputs[0])
    tree.use_fake_user = True
    return tree


def make_dash_line(name, start, end, camera, dash_px, gap_px, *, radius,
                   material, collection, res_x):
    """The survey only needs the two native grid depth rulers."""
    nt = next(t for t in bpy.data.node_groups if t.name == ga.GN_DASH and t.library)
    obj = bpy.data.objects.new(name, bpy.data.meshes.new(name + ' base'))
    collection.objects.link(obj)
    modifier = obj.modifiers.new('Screen dash', 'NODES')
    modifier.node_group = nt
    args = {'Start': start, 'End': end, 'Camera': camera, 'Material': material,
            'Dash': float(dash_px), 'Gap': float(gap_px), 'Radius': float(radius),
            'Pixels': float(res_x * camera.data.lens / camera.data.sensor_width)}
    for key, value in args.items():
        modifier[ga._ident(nt, key)] = value
    return obj
