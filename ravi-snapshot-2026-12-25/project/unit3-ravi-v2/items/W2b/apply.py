"""W2b · Unit 3 · speedboat-arrow sheen on "perpendicular" (original Unit 3 frame 3976) — consistency fix F1.
Run: blender -b <fresh copy of opening/Picture-03-Ravi-v1.blend> -P apply.py   (edits that blend, saves in place;
second run is a no-op).

Look = Unit 2's "Recognition | glint": CREAM #FFD694 sheen with a rise / fall shape, travelling tail -> head
like Unit 1's numeral sweep, arrowhead last.

Renderer (opening/fast) reads per material only flat Body colour, Bounce colour, Bounce strength:
    emission = strength * Bounce colour, diffuse from Body. Node bands are invisible; a 'Glow' node would drop
diffuse. So (as W2) the shaft is cut into 24 length rings, each with its own copy of 'Map | speedboat | line'
and its own action; the arrowhead gets one copy. Per ring a weight w(f) in 0..1 is baked per frame:
    strength = 0.36 + w * (1.48 - 0.36)            (so w = (strength - 0.36) / 1.12)
    Bounce colour = orig(f) + w * (CREAM_lin - orig(f))   for R, G, B (alpha untouched)
Envelope per ring: smoothstep rise over 4 f, smoothstep fall over 5 f; rise start goes 3969 (tail) -> 3974
(arrowhead centre), so the whole sheen lives inside 3969..3983 (15 f, ~0.5 s), mid-shaft peaks ~3975.4.
Outside the band w = 0, i.e. exactly the original keyed colour and 0.36. Keys 3965..3987, LINEAR.
Porcelain pin.090, B035 | Copper line keep the original material; Head | speedboat is not touched.
"""
import bpy, bmesh

SRC = 'Map | speedboat | line'
SHAFT, HEAD = 'Shaft | speedboat', 'Arrowhead.013'
N = 24
LO, HI = 3965, 3987            # keyed window (w = 0 at both ends)
RISE0, RISE1 = 3969.0, 3974.0  # rise start at pos 0 (tail) .. at pos POS_HEAD (arrowhead centre)
RISE, FALL = 4.0, 5.0
L_SHAFT, L_HEAD = 0.723, 0.077
POS_HEAD = 1.0 + 0.5 * L_HEAD / L_SHAFT   # 1.053
S_BASE, S_PEAK = 0.36, 1.48
TAG = 'w2b_sheen'


def srgb_to_linear(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


CREAM = tuple(srgb_to_linear(v) for v in (0xFF, 0xD6, 0x94))   # (1.0, 0.672, 0.296)


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def weight(pos, f):
    r = RISE0 + (RISE1 - RISE0) * pos / POS_HEAD
    if f <= r:
        return 0.0
    if f <= r + RISE:
        return smooth((f - r) / RISE)
    return 1.0 - smooth((f - r - RISE) / FALL)


def material_copy(src, name):
    m = src.copy()
    m.name = name
    m[TAG] = True
    ad = m.node_tree.animation_data
    ad.action = ad.action.copy()
    ad.action.name = name + ' | action'
    return m


def fcurve(action, path, idx):
    fc = action.fcurves.find(path, index=idx)
    return fc if fc else action.fcurves.new(path, index=idx)


def key_sheen(m, pos):
    act = m.node_tree.animation_data.action
    col_path = 'nodes["Bounce"].inputs[0].default_value'
    str_path = 'nodes["Bounce"].inputs[1].default_value'
    col = [fcurve(act, col_path, i) for i in range(3)]
    orig = {f: [c.evaluate(f) for c in col] for f in range(LO, HI + 1)}   # before any insert
    st = fcurve(act, str_path, 0)
    for f in range(LO, HI + 1):
        w = weight(pos, f)
        for i in range(3):
            col[i].keyframe_points.insert(f, orig[f][i] + w * (CREAM[i] - orig[f][i]), options={'FAST'})
        st.keyframe_points.insert(f, S_BASE + w * (S_PEAK - S_BASE), options={'FAST'})
    for fc in col + [st]:   # (keyframe refs go stale after inserts, so set interpolation afterwards)
        for k in fc.keyframe_points:
            if LO <= k.co[0] <= HI:
                k.interpolation = 'LINEAR'
        fc.extrapolation = 'CONSTANT'
        fc.update()
    m.node_tree.nodes['Bounce'].inputs[1].default_value = S_BASE


def main():
    if any(m.get(TAG) for m in bpy.data.materials):
        print('W2b already applied; nothing changed')
        return
    assert not any(m.get('w2_glint') for m in bpy.data.materials), 'W2 (orange) already applied: start from Ravi-v1'
    shaft, head = bpy.data.objects[SHAFT], bpy.data.objects[HEAD]
    src = bpy.data.materials[SRC]
    assert shaft.material_slots[0].material == src and head.material_slots[0].material == src
    assert shaft.data.users == 1 and head.data.users == 1
    assert len(shaft.material_slots) == 1 and len(head.material_slots) == 1

    # cut the shaft into N rings along local Z (origin end -> tip end); shape unchanged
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
        m = material_copy(src, f'{SRC} | sheen shaft {i + 1:02d}')
        key_sheen(m, (i + 0.5) / N)
        if i == 0:
            shaft.material_slots[0].material = m
        else:
            me.materials.append(m)
    mh = material_copy(src, f'{SRC} | sheen head')
    key_sheen(mh, POS_HEAD)
    head.material_slots[0].material = mh
    print('W2b applied: rings', N, 'materials', N + 1, 'cream linear', tuple(round(c, 4) for c in CREAM))


main()
if bpy.data.filepath:
    bpy.ops.wm.save_mainfile()
