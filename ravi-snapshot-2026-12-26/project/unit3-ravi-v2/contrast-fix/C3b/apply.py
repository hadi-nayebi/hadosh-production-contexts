"""C3b · Unit 3 v2 · make the speedboat-arrow shimmer on "perpendicular" visible (scene frames 3969..3983, word 3976).
Run: blender -b <copy of opening/Picture-03-Ravi-v2c.blend> -P apply.py -- [rim r g b] [core r g b] [widthx]
Why: the existing C3 sweep tints ~19 of 24 shaft rings at once (band sum w = 18.9 at the peak), so it reads as the whole
arrow getting slightly hotter, not a travelling glint; a light glint cannot stand out on cream either.
Fix: keep that sweep untouched, and add a compact travelling BEAD riding on the shaft: a dark-rimmed sleeve ~2x the shaft
width with a bright hot core poking out of its top, centred on the sweep's own centroid each frame (tail -> tip,
mid-arrow on the word, gone at the tip as the existing arrowhead light peaks). Grows from a 3% dot / shrinks back.
Only NEW objects/materials are added; every existing key/material stays identical (dump-compared).
"""
import bpy, json, os, sys, bmesh

OUT = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
RIM = tuple(int(a) for a in args[0:3]) if len(args) >= 6 else (120, 28, 12)
CORE = tuple(int(a) for a in args[3:6]) if len(args) >= 6 else (255, 196, 92)
WX = float(args[6]) if len(args) >= 7 else 2.0
SHAFT_W, SHAFT_LEN = 0.018, 0.7234
LO, HI = 3969, 3983
PARENT = 'Vector | speedboat'
TEMPLATE = 'Map | speedboat | line | sheen shaft 01'


def lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def dump():
    d = {}
    for m in bpy.data.materials:
        if m.name.startswith('Shimmer bead'):
            continue
        nt = m.node_tree
        if nt:
            for n in nt.nodes:
                for i, s in enumerate(n.inputs):
                    if hasattr(s, 'default_value'):
                        try: v = list(s.default_value)
                        except TypeError: v = s.default_value
                        d[f'M|{m.name}|{n.name}|{i}'] = v
    for a in bpy.data.actions:
        if a.name.startswith('Shimmer bead'):
            continue
        for fc in a.fcurves:
            d[f'A|{a.name}|{fc.data_path}|{fc.array_index}'] = [[round(k.co[0], 3), round(k.co[1], 6)] for k in fc.keyframe_points]
    for o in bpy.data.objects:
        if o.name.startswith('Shimmer bead'):
            continue
        d[f'O|{o.name}'] = [[round(x, 6) for x in o.location], [round(x, 6) for x in o.scale]]
    return d


def ellipsoid(name, sx, sy, sz):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=0.5)
    for v in bm.verts:
        v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me


def material(name, srgb, strength):
    m = bpy.data.materials[TEMPLATE].copy(); m.name = name
    if m.node_tree.animation_data: m.node_tree.animation_data_clear()
    for k in list(m.keys()): del m[k]
    c = [lin(v) for v in srgb] + [1.0]
    m.node_tree.nodes['Body'].inputs[0].default_value = c
    m.node_tree.nodes['Bounce'].inputs[0].default_value = c
    m.node_tree.nodes['Bounce'].inputs[1].default_value = strength
    return m


def centroids():
    w = {i: json.loads(bpy.data.materials[f'Map | speedboat | line | sheen shaft {i:02d}']['c3_w']) for i in range(1, 25)}
    out = {}
    for f in range(LO, HI + 1):
        ws = [w[i][str(f)] for i in range(1, 25)]; s = sum(ws)
        out[f] = (sum(i * x for i, x in zip(range(1, 25), ws)) / s) if s > 1e-6 else None
    return out


def main():
    for o in [o for o in bpy.data.objects if o.name.startswith('Shimmer bead')]:
        bpy.data.objects.remove(o)
    before = dump()
    par = bpy.data.objects[PARENT]
    col = bpy.data.objects['Shaft | speedboat'].users_collection[0]
    W = SHAFT_W * WX
    rim = bpy.data.objects.new('Shimmer bead | speedboat | rim', ellipsoid('Shimmer bead rim', 0.15, W, W * 0.8))
    core = bpy.data.objects.new('Shimmer bead | speedboat | core', ellipsoid('Shimmer bead core', 0.11, W * 0.42, W * 0.5))
    rim.data.materials.append(material('Shimmer bead | rim', RIM, 0.25))
    core.data.materials.append(material('Shimmer bead | core', CORE, 1.0))
    core.location = (0, 0, W * 0.32)          # core pokes out of the rim's top -> bright stripe seen from the camera
    shaft = bpy.data.objects['Shaft | speedboat']
    for o in (rim, core):
        col.objects.link(o)
        for k in shaft.keys():          # fast renderer picks actors by custom props ('lesson' etc.)
            if k not in ('_RNA_UI',): o[k] = shaft[k]
    rim.parent = par; core.parent = rim
    cen = centroids()
    known = {f: c for f, c in cen.items() if c is not None}
    first, last = min(known), max(known)
    for f in range(LO, HI + 1):
        c = cen[f] if cen[f] is not None else (cen[first] if f < first else cen[last])
        if f < first: c = 1.0
        if f > last: c = 24.0
        x = (c - 0.5) / 24.0 * SHAFT_LEN
        # envelope: 3% dot at first-1 -> full 3 frames later; full until 3 frames before last; back to dot after last
        if f < first or f > last: s = 1e-5
        else:
            up = min(1.0, (f - first + 1) / 3.0); dn = min(1.0, (last - f + 1) / 3.0)
            s = max(0.03, min(up, dn))
        rim.location = (x, 0, 0); rim.scale = (s, s, s)
        rim.keyframe_insert('location', frame=f); rim.keyframe_insert('scale', frame=f)
    for fc in rim.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    rim.animation_data.action.name = 'Shimmer bead | speedboat | rim | action'
    after = dump()
    changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    rep = {'rim': RIM, 'core': CORE, 'width_x': WX, 'frames': [LO, HI], 'centroid': cen,
           'n_changed_existing': len(changed), 'changed': changed[:20]}
    json.dump(rep, open(os.path.join(OUT, 'apply-check.json'), 'w'), indent=1)
    print('C3b applied; existing changed:', len(changed))
    assert not changed, changed[:10]


main()
if bpy.data.filepath:
    bpy.ops.wm.save_mainfile()
