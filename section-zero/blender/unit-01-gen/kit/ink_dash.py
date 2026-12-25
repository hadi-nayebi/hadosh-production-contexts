"""Ink dash: a dashed stroke PRINTED on a surface (paper card, page, board).

Method (U1-DASH-METHOD, Dec 25 2026): one curve object per stroke + one Geometry Nodes
modifier that cuts the stroke into dashes by arc length, and one `Reveal` value (0..1 of
stroke length, 2 keys) that draws it on like a pen. Dash/gap/phase are lengths in the
object's own space, so the dashes scale with the surface like real ink (contrast: FA-J32
`SZ Screen Dash`, which keeps dash length constant ON SCREEN for 3D computer-space lines).

Node recipe (Blender 4.3 manual, Geometry Nodes > Curve):
  Curve Length -> count = ceil((L - phase) / (dash+gap))
  Duplicate Elements (Domain Spline, Amount = count) -> Duplicate Index k
  Trim Curve (Mode Length): start = phase + k*period, end = min(start+dash, Reveal*L)
  Delete Geometry (Spline) where end <= start (not yet drawn)
  Curve to Mesh (Curve Circle profile, radius, Fill Caps) -> Set Shade Smooth -> Set Material
No per-dash objects, no per-dash keys. Pure-Python mirror: `pattern()` (used by proofs).
"""
import math

GROUP = 'SZ Ink Dash'
EPS = 1e-6  # zero-length dash threshold, shared by pattern() and the node group


def pattern(L, dash, gap, phase, reveal=1.0):
    """Pure-Python mirror of the node group: list of (start, end) arc lengths drawn."""
    period = dash + gap
    n = max(0, math.ceil((L - phase) / period))
    lim = reveal * L
    out = []
    for k in range(n):
        s = phase + k * period
        e = min(s + dash, L, lim)
        if e - s >= EPS:  # same rule as the node group's Delete Geometry (end - start < EPS -> deleted)
            out.append((s, e))
    return out


def reveal_at(reveal_keys, f):
    """Reveal value at frame f: LINEAR between the 2 keys, CONSTANT extrapolation (as make_stroke keys it)."""
    (f0, r0), (f1, r1) = reveal_keys
    if f <= f0: return r0
    if f >= f1: return r1
    return r0 + (r1 - r0) * (f - f0) / (f1 - f0)


def expected_islands(st, L, f):
    """Mesh islands the node group must output at frame f (one tube per drawn dash, partial dash included)."""
    return len(pattern(L, st['dash'], st['gap'], st['phase'], reveal_at(st['reveal_keys'], f)))


def check_frames(st):
    """Frames verify_dash measures for one stroke: its own start and end of draw-on, mid-draw, the shared
    f674/f678 and a steady frame. Each stroke completes at ITS OWN last key (Alt 1 f674, Alt 2 f678)."""
    f0, f1 = st['reveal_keys'][0][0], st['reveal_keys'][1][0]
    return sorted({f0, (f0 + f1) // 2, f1, 674, 678, 1000})


def build_group():
    import bpy
    if GROUP in bpy.data.node_groups:
        return bpy.data.node_groups[GROUP]
    nt = bpy.data.node_groups.new(GROUP, 'GeometryNodeTree')
    io = nt.interface
    io.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    io.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    for nm, dv in (('Dash', .11), ('Gap', .05), ('Phase', 0.0), ('Reveal', 1.0), ('Radius', .026)):
        s = io.new_socket(nm, in_out='INPUT', socket_type='NodeSocketFloat'); s.default_value = dv
    s = io.new_socket('Profile resolution', in_out='INPUT', socket_type='NodeSocketInt'); s.default_value = 12
    io.new_socket('Material', in_out='INPUT', socket_type='NodeSocketMaterial')
    N, Lk = nt.nodes, nt.links
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')

    def m(op, a, b):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: Lk.new(v, n.inputs[i])
        return n.outputs[0]

    length = N.new('GeometryNodeCurveLength'); Lk.new(gi.outputs['Geometry'], length.inputs['Curve'])
    L = length.outputs['Length']
    period = m('ADD', gi.outputs['Dash'], gi.outputs['Gap'])
    count = m('CEIL', m('DIVIDE', m('SUBTRACT', L, gi.outputs['Phase']), period), 0)
    dup = N.new('GeometryNodeDuplicateElements'); dup.domain = 'SPLINE'
    Lk.new(gi.outputs['Geometry'], dup.inputs['Geometry'])
    Lk.new(count, dup.inputs['Amount'])
    k = dup.outputs['Duplicate Index']
    start = m('ADD', gi.outputs['Phase'], m('MULTIPLY', k, period))
    end = m('MINIMUM', m('MINIMUM', m('ADD', start, gi.outputs['Dash']), L),
            m('MULTIPLY', gi.outputs['Reveal'], L))
    # Trim Curve reads fields per spline: Duplicate Index is stored as a spline attribute
    store_s = N.new('GeometryNodeStoreNamedAttribute'); store_s.domain = 'CURVE'; store_s.data_type = 'FLOAT'
    store_s.inputs['Name'].default_value = 'dash_s'
    Lk.new(dup.outputs['Geometry'], store_s.inputs['Geometry']); Lk.new(start, store_s.inputs['Value'])
    store_e = N.new('GeometryNodeStoreNamedAttribute'); store_e.domain = 'CURVE'; store_e.data_type = 'FLOAT'
    store_e.inputs['Name'].default_value = 'dash_e'
    Lk.new(store_s.outputs['Geometry'], store_e.inputs['Geometry']); Lk.new(end, store_e.inputs['Value'])
    rs = N.new('GeometryNodeInputNamedAttribute'); rs.data_type = 'FLOAT'; rs.inputs['Name'].default_value = 'dash_s'
    re_ = N.new('GeometryNodeInputNamedAttribute'); re_.data_type = 'FLOAT'; re_.inputs['Name'].default_value = 'dash_e'
    drop = N.new('GeometryNodeDeleteGeometry'); drop.domain = 'CURVE'
    Lk.new(store_e.outputs['Geometry'], drop.inputs['Geometry'])
    Lk.new(m('LESS_THAN', m('SUBTRACT', re_.outputs['Attribute'], rs.outputs['Attribute']), EPS),
           drop.inputs['Selection'])
    trim = N.new('GeometryNodeTrimCurve'); trim.mode = 'LENGTH'
    Lk.new(drop.outputs['Geometry'], trim.inputs['Curve'])
    se = [s for s in trim.inputs if s.name in ('Start', 'End')]
    assert len(se) == 4, [s.name for s in trim.inputs]  # factor Start/End, then length Start/End
    Lk.new(rs.outputs['Attribute'], se[2]); Lk.new(re_.outputs['Attribute'], se[3])
    circ = N.new('GeometryNodeCurvePrimitiveCircle')
    Lk.new(gi.outputs['Radius'], circ.inputs['Radius']); Lk.new(gi.outputs['Profile resolution'], circ.inputs['Resolution'])
    c2m = N.new('GeometryNodeCurveToMesh'); c2m.inputs['Fill Caps'].default_value = True
    Lk.new(trim.outputs['Curve'], c2m.inputs['Curve']); Lk.new(circ.outputs['Curve'], c2m.inputs['Profile Curve'])
    smooth = N.new('GeometryNodeSetShadeSmooth'); Lk.new(c2m.outputs['Mesh'], smooth.inputs['Geometry'])
    smat = N.new('GeometryNodeSetMaterial'); Lk.new(smooth.outputs['Geometry'], smat.inputs['Geometry'])
    Lk.new(gi.outputs['Material'], smat.inputs['Material'])
    Lk.new(smat.outputs['Geometry'], go.inputs['Geometry'])
    return nt


def make_stroke(name, points, parent, material, dash, gap, phase, radius, collection,
                reveal_keys=((0, 0.0), (1, 1.0))):
    """One POLY stroke curve (points in parent space) + SZ Ink Dash modifier + 2 linear Reveal keys."""
    import bpy
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); sp.points.add(len(points) - 1)
    for p, c in zip(sp.points, points): p.co = (*c, 1)
    ob = bpy.data.objects.new(name, cu); collection.objects.link(ob)
    ob.parent = parent
    mod = ob.modifiers.new('Ink dash', 'NODES'); mod.node_group = build_group()
    ids = {s.name: s.identifier for s in mod.node_group.interface.items_tree if getattr(s, 'in_out', '') == 'INPUT'}
    for nm, v in (('Dash', dash), ('Gap', gap), ('Phase', phase), ('Radius', radius), ('Material', material)):
        mod[ids[nm]] = v
    rid = ids['Reveal']
    for f, v in reveal_keys:
        mod[rid] = v; ob.keyframe_insert('modifiers["Ink dash"]["%s"]' % rid, frame=f)
    for fc in ob.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    return ob
