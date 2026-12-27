"""W2 · Unit 3 · speedboat-arrow shimmer on "perpendicular" (original Unit 3 frame 3976).
Run: blender -b <scene>.blend -P apply.py   (edits that blend and saves in place)

Same band as Unit 1's B007 | Numeral glint: strength = MapRange(|pos - c|, 0..0.143 -> 1.48..0.36, clamped),
c Bezier -0.22 -> 1.22 over 20 frames (3966 -> 3986, so c = 0.5, mid-shaft, on 3976), emission in the
arrow's own keyed Bounce colour (speedboat highlight at that moment).

Why not the Unit 1 node graph: Unit 3 renders through opening/fast (CPU pass), which reads only each
material's flat Body/Bounce colour and Bounce strength; a Generated-coordinate node band is ignored
(proved: a render with the node band was pixel-identical to v1). So the shaft is cut into 24 slices
along its length (pos = Generated.Z, 0 at the origin end, 1 at the tip; Generated.X runs across the
0.018 thickness, not along it), each slice gets its own copy of the arrow material and its own
action, and the band formula is baked into keyed Bounce strength per slice (keys 3965..3987, linear).
The arrowhead gets one copy keyed at its geometric centre (pos 1.053; head spans 1.0..1.1065).
The pin (Porcelain pin.090) and B035 | Copper line keep the original material. Renders identically in
fast and Cycles (only flat Bounce strength changes).
"""
import bpy, bmesh

SRC = 'Map | speedboat | line'
SHAFT, HEAD = 'Shaft | speedboat', 'Arrowhead.013'
N = 24
F0, F1, C0, C1 = 3966, 3986, -0.22, 1.22
LO, HI = F0 - 1, F1 + 1
L_SHAFT, L_HEAD = 0.723, 0.077
TAG = 'w2_glint'


def band(pos, c):
    t = min(max(abs(pos - c) / 0.143, 0.0), 1.0)
    return 1.48 + (0.36 - 1.48) * t


def c_curve():
    a = bpy.data.actions.new('w2 tmp')
    fc = a.fcurves.new('tmp')
    for f, v in ((F0, C0), (F1, C1)):
        k = fc.keyframe_points.insert(f, v)
        k.interpolation = 'BEZIER'
    fc.update()
    vals = {f: fc.evaluate(f) for f in range(LO, HI + 1)}
    bpy.data.actions.remove(a)
    return vals


def material_copy(src, name):
    m = src.copy()
    m.name = name
    m[TAG] = True
    ad = m.node_tree.animation_data
    if ad and ad.action:
        ad.action = ad.action.copy()
        ad.action.name = name + ' | action'
    return m


def key_strength(m, pos, cvals):
    sock = m.node_tree.nodes['Bounce'].inputs[1]
    for f in range(LO, HI + 1):
        sock.default_value = band(pos, cvals[f])
        sock.keyframe_insert('default_value', frame=f)
    sock.default_value = 0.36
    for fc in m.node_tree.animation_data.action.fcurves:
        if fc.data_path == 'nodes["Bounce"].inputs[1].default_value':
            for k in fc.keyframe_points:
                k.interpolation = 'LINEAR'
            fc.extrapolation = 'CONSTANT'


def main():
    shaft, head = bpy.data.objects[SHAFT], bpy.data.objects[HEAD]
    if any(m.get(TAG) for m in bpy.data.materials):
        print('W2 already applied; nothing changed')
        return
    src = bpy.data.materials[SRC]
    assert shaft.material_slots[0].material == src and head.material_slots[0].material == src
    assert shaft.data.users == 1 and head.data.users == 1
    assert len(shaft.material_slots) == 1 and len(head.material_slots) == 1
    cvals = c_curve()

    # slice the shaft along local Z (-0.5 origin end .. +0.5 tip end)
    me = shaft.data
    zs = [v.co.z for v in me.vertices]
    z0, z1 = min(zs), max(zs)
    bm = bmesh.new()
    bm.from_mesh(me)
    for i in range(1, N):
        z = z0 + (z1 - z0) * i / N
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z), plane_no=(0, 0, 1))
    for f in bm.faces:
        pos = (f.calc_center_median().z - z0) / (z1 - z0)
        f.material_index = min(N - 1, int(pos * N))
    bm.to_mesh(me)
    bm.free()
    me.update()

    for i in range(N):
        m = material_copy(src, f'{SRC} | glint shaft {i + 1:02d}')
        key_strength(m, (i + 0.5) / N, cvals)
        if i == 0:
            shaft.material_slots[0].material = m
        else:
            me.materials.append(m)
    mh = material_copy(src, f'{SRC} | glint head')
    key_strength(mh, 1.0 + 0.5 * L_HEAD / L_SHAFT, cvals)
    head.material_slots[0].material = mh
    print('W2 applied: shaft slices', N, 'materials', N + 1)


main()
if bpy.data.filepath:
    bpy.ops.wm.save_mainfile()
