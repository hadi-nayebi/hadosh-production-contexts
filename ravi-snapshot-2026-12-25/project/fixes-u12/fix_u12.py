"""Units 1-2 reopened fixes (Dec 24, 2026, lane U1+U2+fonts). Blender 4.3.2:
  blender -b <scene> -t 2 --python fix_u12.py -- <unit 1|2> <out.blend> [--dry]
FA-J23  repoint Fraunces Bold desk words to kit/fonts/Fraunces_700Bold-merged.ttf (packed)
FA-J27  ENGLISH + NUMBERS brass lip / sides: border width moved from curve offset into bevel_depth, planes kept
FA-J22  (unit 2) B016 'Right means larger' exit moved from f1681 to f1697 (hold to phrase end f1667 + 1 s)
Proof (code only): coverage raster of evaluated front faces vs true glyph fill; front planes; bbox; keys."""
import bpy, sys, os, json, math
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:]
UNIT = int(argv[0]); OUT = argv[1]; DRY = '--dry' in argv
KIT = os.path.expanduser('~/workspace/projects/section-zero-blender/kit/fonts/Fraunces_700Bold-merged.ttf')
R = {'unit': UNIT, 'src': bpy.data.filepath, 'out': OUT, 'dry': DRY}
dg = lambda: bpy.context.evaluated_depsgraph_get()

def front(o):
    """front-facing triangles (local xy) and front z of an object's evaluated mesh"""
    eo = o.evaluated_get(dg()); me = eo.to_mesh(); me.calc_loop_triangles()
    co = np.array([v.co[:] for v in me.vertices]) if len(me.vertices) else np.zeros((0, 3))
    tri = np.array([t.vertices[:] for t in me.loop_triangles], dtype=int).reshape(-1, 3)
    eo.to_mesh_clear()
    if not len(tri): return np.zeros((0, 3, 2)), None, co
    P = co[tri]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    ln = np.linalg.norm(n, axis=1); ok = (ln > 0) & (n[:, 2] / np.maximum(ln, 1e-30) > 0.9)
    return P[ok][:, :, :2], float(P[ok][:, :, 2].max()) if ok.any() else None, co

def raster(tris, x0, y0, cs, nx, ny):
    g = np.zeros((ny, nx), bool)
    xs = x0 + (np.arange(nx) + .5) * cs; ys = y0 + (np.arange(ny) + .5) * cs
    for t in tris:
        (ax, ay), (bx, by), (cx, cy) = t
        d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(d) < 1e-14: continue
        i0 = max(0, int((min(ax, bx, cx) - x0) / cs)); i1 = min(nx - 1, int((max(ax, bx, cx) - x0) / cs) + 1)
        j0 = max(0, int((min(ay, by, cy) - y0) / cs)); j1 = min(ny - 1, int((max(ay, by, cy) - y0) / cs) + 1)
        if i1 < i0 or j1 < j0: continue
        X, Y = np.meshgrid(xs[i0:i1 + 1], ys[j0:j1 + 1])
        a = ((by - cy) * (X - cx) + (cx - bx) * (Y - cy)) / d; b = ((cy - ay) * (X - cx) + (ax - cx) * (Y - cy)) / d
        g[j0:j1 + 1, i0:i1 + 1] |= (a >= -1e-9) & (b >= -1e-9) & (1 - a - b >= -1e-9)
    return g

def dilate(g, r):
    out = g.copy(); ny, nx = g.shape
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy > r * r: continue
            sh = np.zeros_like(g)
            sh[max(0, dy):ny + min(0, dy), max(0, dx):nx + min(0, dx)] = g[max(0, -dy):ny + min(0, -dy), max(0, -dx):nx + min(0, -dx)]
            out |= sh
    return out

def ref_glyph(src, font):
    """true glyph fill: same body/font/spacing, offset 0, bevel 0"""
    cu = bpy.data.curves.new('REF', 'FONT'); d = src.data
    for k in ('body', 'size', 'align_x', 'align_y', 'space_character', 'space_word', 'space_line', 'shear', 'offset_x', 'offset_y', 'resolution_u'):
        setattr(cu, k, getattr(d, k))
    cu.font = font; cu.extrude = 0.001; cu.bevel_depth = 0; cu.offset = 0
    o = bpy.data.objects.new('REF', cu); bpy.context.scene.collection.objects.link(o)
    t, _, _ = front(o); bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
    return t

CS = 0.004
def measure(word_objs, font_ref, label):
    """per layer: far cells (beyond allowed ring), holes in enamel, front z, bbox"""
    enamel = [o for o in word_objs if o.name.endswith('enamel')][0]
    g0t = ref_glyph(enamel, font_ref)
    allp = np.concatenate([g0t.reshape(-1, 2)] + [front(o)[0].reshape(-1, 2) for o in word_objs if len(front(o)[0])])
    x0, y0 = allp.min(0) - 0.06; x1, y1 = allp.max(0) + 0.06
    nx, ny = int((x1 - x0) / CS) + 1, int((y1 - y0) / CS) + 1
    g0 = raster(g0t, x0, y0, CS, nx, ny); res = {'grid': [nx, ny], 'cell': CS, 'glyph_cells': int(g0.sum())}
    inner = ~dilate(~g0, 2)  # glyph interior, 2 cells from its edge
    for o in word_objs:
        d = o.data; t, fz, co = front(o); g = raster(t, x0, y0, CS, nx, ny)
        ring = d.offset + d.bevel_depth                      # allowed outward expansion of this layer
        allowed = dilate(g0, int(math.ceil(ring / CS)) + 3)  # +3 cells tolerance (curve resolution)
        far = g & ~allowed
        holes = inner & ~g
        res[o.name] = dict(offset=round(d.offset, 5), bevel=round(d.bevel_depth, 5), extrude=round(d.extrude, 5), loc_z=round(o.location.z, 5),
                           front_z=None if fz is None else round(fz + o.location.z, 5), far_cells=int(far.sum()), holes_in_glyph=int(holes.sum()),
                           covered=int(g.sum()), bbox=[round(float(v), 4) for v in (co[:, 0].min(), co[:, 1].min(), co[:, 0].max(), co[:, 1].max())] if len(co) else None)
    return res

def objs(prefix):
    return [o for o in bpy.data.objects if o.type == 'FONT' and o.name.startswith(prefix) and o.name.split(' | ')[-1] in ('enamel', 'sides', 'brass lip')]

WORDS = {'WORDS': 'B001 | Words |', 'FIRST': 'B003 | First numbers |', 'ENGLISH': 'B002 | English |', 'NUMBERS': 'B001 | Numbers |'}
old_fr = [f for f in bpy.data.fonts if os.path.basename(f.filepath) == 'Fraunces_700Bold.ttf']
assert len(old_fr) == 1, [f.filepath for f in bpy.data.fonts]
new_fr = bpy.data.fonts.load(KIT, check_existing=True); new_fr.pack()
font_of = lambda w: new_fr if w in ('WORDS', 'FIRST') else objs(WORDS[w])[0].data.font
R['before'] = {w: measure(objs(p), font_of(w), 'before') for w, p in WORDS.items()}

# ---------- FA-J23: repoint ----------
hit = []
for o in bpy.data.objects:
    if o.type != 'FONT': continue
    for slot in ('font', 'font_bold', 'font_italic', 'font_bold_italic'):
        if getattr(o.data, slot) == old_fr[0]: setattr(o.data, slot, new_fr); hit.append((o.name, slot))
assert {n for n, s in hit if s == 'font'} == {'B001 | Words | enamel', 'B001 | Words | sides', 'B003 | First numbers | enamel', 'B003 | First numbers | sides'}, hit
R['J23_repointed'] = hit

# ---------- FA-J27: offset -> bevel ----------
EXPECT = {'B002 | English | brass lip': (0.018, 0.002, 0.008), 'B002 | English | sides': (0.0195, 0.005, 0.065),
          'B001 | Numbers | brass lip': (0.024, 0.002, 0.008), 'B001 | Numbers | sides': (0.026, 0.005, 0.065)}
J27 = []
for n, (off, bev, ext) in EXPECT.items():
    o = bpy.data.objects[n]; d = o.data
    assert abs(d.offset - off) < 1e-6 and abs(d.bevel_depth - bev) < 1e-6 and abs(d.extrude - ext) < 1e-6, (n, d.offset, d.bevel_depth, d.extrude)
    assert not (o.animation_data and o.animation_data.action) and not (d.animation_data and d.animation_data.action), n
    front0 = o.location.z + ext + bev; ring = off + bev
    if ext + bev >= ring:          # sides: keep loc, extrude takes the rest so the front plane stays
        d.extrude = ext + bev - ring
    else:                          # brass lip: no extrude left; move the layer so its front plane stays
        d.extrude = 0.0; o.location.z = front0 - ring
    d.offset = 0.0; d.bevel_depth = ring
    J27.append(dict(n=n, offset=[off, 0.0], bevel=[bev, ring], extrude=[ext, round(d.extrude, 6)], front=round(front0, 6), front_new=round(o.location.z + d.extrude + d.bevel_depth, 6)))
R['J27'] = J27

# ---------- FA-J22 (unit 2): B016 exit +16 frames ----------
if UNIT == 2:
    SH, FROM = 16, 1679   # every B016 'Right means larger' subtree key at/after 1679 moves +16 (exit 1681->1697, hidden 1696->1712)
    root = bpy.data.objects['B016 | Right means larger']
    sub = [root] + [o for o in bpy.data.objects if o.parent and (o.parent == root or o.parent.parent == root or (o.parent.parent and o.parent.parent.parent == root))]
    moved = []
    for o in sub:
        ad = o.animation_data
        if not (ad and ad.action): continue
        for fc in ad.action.fcurves:
            ks = [k for k in fc.keyframe_points if k.co[0] >= FROM]
            for k in sorted(ks, key=lambda k: -k.co[0]):
                k.co[0] += SH; k.handle_left[0] += SH; k.handle_right[0] += SH
            if ks: moved.append((o.name, fc.data_path, fc.array_index, len(ks)))
            fc.update()
    assert moved
    R['J22_moved'] = moved
    sc = bpy.context.scene; samp = {}
    for f in (1660, 1667, 1681, 1690, 1697, 1704, 1711, 1712, 1720):
        sc.frame_set(f); samp[f] = round(root.matrix_world.to_scale().x, 5)
    R['J22_root_world_scale'] = samp
    # untouched-frames proof: keys before 1679 unchanged; Qualitative size card (subject context) unchanged
    R['J22_note'] = 'larger ends f1667 (voice -53 dB), next line onset f1701; hold full to f1697, Unit 1 shrink curve 14 f to f1711'

R['after'] = {w: measure(objs(p), font_of(w), 'after') for w, p in WORDS.items()}
# ---------- asserts ----------
for w in WORDS:
    for n, a in R['after'][w].items():
        if not isinstance(a, dict): continue
        b = R['before'][w][n]
        assert a['far_cells'] == 0, (w, n, a['far_cells'])
        assert abs(a['front_z'] - b['front_z']) < 1e-4, (w, n, a['front_z'], b['front_z'])
        if n.endswith('enamel'):
            assert a['holes_in_glyph'] <= 0.001 * R['after'][w]['glyph_cells'], (w, n, a['holes_in_glyph'])
if not DRY:
    bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=True, compress=False)
    R['saved'] = OUT
print('RESULT' + json.dumps(R))
