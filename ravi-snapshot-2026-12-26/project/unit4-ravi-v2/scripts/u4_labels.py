# Unit 4 v2 labels: Hadi's label standard, option B (axis CAPS 16 px, boat names lowercase 20 px).
# Sizes passed explicitly (kit/labels.py defaults are being changed by another worker).
# Pattern: arrows-and-gaps/work/labels/apply_label_standard.py (Unit 3), adapted to Unit 4's keyed states.
# blender -b IN.blend -P u4_labels.py -- OUT.blend '{"nudges":{...}}'
import bpy, sys, json, os, mathutils
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
import style
A = sys.argv[sys.argv.index('--') + 1:]
out = A[0]; OPT = json.loads(A[1]) if len(A) > 1 else {}
BOAT_PX, AXIS_PX = 20, 16
SPEED_COLOUR = '#5B2A86'   # reserved SPEED axis colour, deep violet (kit/style.py SPEED, set Dec 23 17:24 review)
# Measured glyph heights (Unit 5 trap: kit GLYPH_FRACTION/CAP_RATIO under-size in this renderer):
LORA_ASCENDER, OSWALD_CAP = 0.70, 0.59   # fraction of font size
RENDER_GLYPH = 0.82  # measured on pixels: without it boat ascender renders 16 px, axis cap 13 px
sc = bpy.context.scene; cam = sc.camera; F = 1095          # full 3D map, static camera (97-1788)
R = style.LABEL_ROLES
def lin(h):
    a = [int(h.strip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [v / 12.92 if v < 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in a]
def lum(c): return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def proj(p): v = w2c(sc, cam, p); return Vector((v.x * 1280, (1 - v.y) * 720))
def ppu_up(o):
    p = o.matrix_world.translation; up = (o.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
    return (proj(p + up * 0.1) - proj(p)).length * 10
def set_extent(m, W, H):
    s = m.matrix_world.to_scale(); me = m.data
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
    dw = (W / s.x) / 2 - (max(xs) - min(xs)) / 2; dh = (H / s.y) / 2 - (max(ys) - min(ys)) / 2
    for v in me.vertices:
        v.co.x += dw if v.co.x > 1e-6 else (-dw if v.co.x < -1e-6 else 0)
        v.co.y += dh if v.co.y > 1e-6 else (-dh if v.co.y < -1e-6 else 0)
    me.update()
def extent(m):
    s = m.matrix_world.to_scale(); xs = [v.co.x for v in m.data.vertices]; ys = [v.co.y for v in m.data.vertices]
    return (max(xs) - min(xs)) * abs(s.x), (max(ys) - min(ys)) * abs(s.y)
def setcol(mat, h):
    c = lin(h) + [1.0]; mat.diffuse_color = c
    for n in mat.node_tree.nodes:
        if n.name in ('Body', 'Bounce', 'Glow') and 'Color' in n.inputs: n.inputs['Color'].default_value = c
lora = bpy.data.fonts['Lora Bold']; osw = bpy.data.fonts['Oswald Bold']
CREAM_OLD = (1.0, 0.871, 0.617); CREAM_L = lum(CREAM_OLD)
log = []
boats = sorted(o.name.split('| ')[1] for o in bpy.data.objects if o.name.startswith('Word | '))
# --- colour states, keyed per boat. Focus = the boat whose old card was a dark highlight pill at that key
#     (houseboat+speedboat on "speedboat ... houseboat" 15-521, houseboat+cutter on "Look at the houseboat
#     and the cutter" 932+). Everything else context grey. Key times are kept, so focus follows the narration.
def states(b, part):
    m = bpy.data.materials['Map | %s | %s' % (b, part)]
    ad = m.node_tree.animation_data; by = {}
    for c in ad.action.fcurves:
        if c.data_path == 'nodes["Body"].inputs[0].default_value' and c.array_index < 3:
            for k in c.keyframe_points: by.setdefault(int(round(k.co.x)), [0, 0, 0])[c.array_index] = k.co.y
    return by
def tablet_at(tab, f):
    ks = sorted(tab); prev = ks[0]
    for k in ks:
        if k <= f: prev = k
    return tab[prev]
mapping = []
for b in boats:
    tab = states(b, 'tablet')
    def focus_at(f): return lum(tablet_at(tab, f)) < 0.2
    def dim_at(f):
        t = tablet_at(tab, f); return 1.0 if lum(t) < 0.2 else min(1.0, lum(t) / CREAM_L)
    for part in ('ink', 'tablet', 'edge', 'line', 'line | glow C6'):
        m = bpy.data.materials.get('Map | %s | %s' % (b, part))
        if not m: continue
        ad = m.node_tree.animation_data
        curves = [c for c in ad.action.fcurves if c.array_index < 3]
        base_old = {}
        for c in curves:
            if 'Body' in c.data_path:
                for k in c.keyframe_points: base_old.setdefault(int(round(k.co.x)), [0, 0, 0])[c.array_index] = k.co.y
        def target(f):
            if part == 'ink': return lin(style.LABEL_INK)
            if part == 'tablet': return [v * dim_at(f) for v in lin(style.LABEL_CARD)]
            return lin(style.FOCUS if focus_at(f) else style.CONTEXT)
        bt = sorted(base_old)
        def old_base(f, i):   # old Body value (linear interp between base keys) for glow-offset keys
            lo = max([k for k in bt if k <= f] or [bt[0]]); hi = min([k for k in bt if k >= f] or [bt[-1]])
            if hi == lo: return base_old[lo][i]
            t = (f - lo) / (hi - lo); return base_old[lo][i] * (1 - t) + base_old[hi][i] * t
        for c in curves:
            for k in c.keyframe_points:
                f = int(round(k.co.x)); i = c.array_index
                if f in base_old:
                    v = target(f)[i]
                else:                      # glow bump key (only on 'Bounce' of glow C6): keep the added light
                    v = target(f)[i] + (k.co.y - old_base(f, i))
                d = v - k.co.y
                k.co.y += d; k.handle_left.y += d; k.handle_right.y += d
            c.update()
        mapping.append((b, part, len(curves)))
# --- sizes and text
sc.frame_set(F); bpy.context.view_layer.update()
for b in boats:
    focus = b in ('houseboat', 'cutter')        # border width role at the full-map moment it is read
    root = bpy.data.objects['Word | ' + b]
    inks = [c for c in root.children if c.type == 'FONT']
    main = [c for c in inks if not c.name.startswith('Clear plate')][0]
    gl = bpy.data.objects['Glaze | ' + b]; rim = bpy.data.objects['Rim | ' + b]
    ppu = ppu_up(main); capw = BOAT_PX / ppu
    W0, H0 = extent(gl)
    old_s = main.scale.x
    ps = main.parent.matrix_world.to_scale().x
    s = capw / (LORA_ASCENDER * RENDER_GLYPH * main.data.size) / ps
    for ink in inks:
        k = ink.scale.x / old_s
        ink.data.font = lora; ink.data.body = b.lower(); ink.data.space_character = 1.0
        ink.scale = (s * k, s * k, s * k)
    bpy.context.view_layer.update()
    ev = main.evaluated_get(bpy.context.evaluated_depsgraph_get())
    right = (main.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
    iw = max((main.matrix_world @ Vector(c)).dot(right) for c in ev.bound_box) - min((main.matrix_world @ Vector(c)).dot(right) for c in ev.bound_box)
    pad = 0.228 * capw / 0.086; H = 0.168 * capw / 0.086; W = iw + pad
    bw = (3 if focus else 2) / ppu
    for g in [gl] + [o for o in root.children if o.name == 'Clear plate | Glaze | ' + b]: set_extent(g, W, H)
    for r in [rim] + [o for o in root.children if o.name == 'Clear plate | Rim | ' + b]: set_extent(r, W + 2 * bw, H + 2 * bw)
    log.append(dict(boat=b, ppu=round(ppu, 1), cap_px=BOAT_PX, card_w=round(W, 3), old_card_w=round(W0, 3)))
# --- axis titles (16 px caps). SIZE/EARLIER/RECENT/SMALLER show frames 1-33 (carried over from Unit 3);
#     SPEED 85-513. Measured at a frame where each is fully grown.
ax = R['axis']
for t, col, f in (('SIZE', ax['colours']['size'], 1), ('EARLIER', ax['colours']['time'], 1),
                  ('RECENT', ax['colours']['time'], 1), ('SPEED', SPEED_COLOUR, 300)):
    tag = bpy.data.objects['Tag | ' + t]; ink = bpy.data.objects['Ink | ' + t]
    sc.frame_set(f); bpy.context.view_layer.update()
    cur = ink.matrix_world.to_scale().y * OSWALD_CAP * RENDER_GLYPH * ink.data.size * ppu_up(ink)
    k = AXIS_PX / cur
    tag.delta_scale = tuple(v * k for v in tag.delta_scale)
    if col: setcol(bpy.data.objects[t + ' | enamel'].material_slots[0].material, col)
    log.append(dict(axis=t, frame=f, old_cap_px=round(cur, 1), k=round(k, 3), colour=col))
sm = bpy.data.objects['Ink | smaller']; sc.frame_set(1); bpy.context.view_layer.update()
cur = sm.matrix_world.to_scale().y * LORA_ASCENDER * RENDER_GLYPH * sm.data.size * ppu_up(sm)   # was Lora lowercase
sm.data.font = osw; sm.data.body = 'SMALLER'; sm.data.space_character = 1.035; sm.data.shear = -0.20
bpy.context.view_layer.update()
cur2 = sm.matrix_world.to_scale().y * OSWALD_CAP * RENDER_GLYPH * sm.data.size * ppu_up(sm)
k = AXIS_PX / cur2; sm.delta_scale = tuple(v * k for v in sm.delta_scale)
setcol(sm.material_slots[0].material, ax['colours']['size'])
log.append(dict(axis='SMALLER', k=round(k, 3)))
for name, (dx, dy) in OPT.get('nudges', {}).items():
    o = bpy.data.objects[name]; sc.frame_set(F); p = o.matrix_world.translation; a = proj(p)
    px = (proj(p + Vector((0.1, 0, 0))) - a) * 10; py = (proj(p + Vector((0, 0.1, 0))) - a) * 10
    Mx = mathutils.Matrix(((px.x, py.x), (px.y, py.y))); w = Mx.inverted() @ Vector((dx, dy))
    P = (o.parent.matrix_world @ o.matrix_parent_inverse).inverted().to_3x3() if o.parent else mathutils.Matrix.Identity(3)
    o.delta_location = Vector(o.delta_location) + P @ Vector((w.x, w.y, 0)); log.append(dict(nudge=name, px=(dx, dy)))
def boxes_at(f):
    sc.frame_set(f); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); bx = {}
    for o in sc.objects:
        if o.type == 'MESH' and (o.name.startswith('Rim |') or o.name.endswith('| enamel')):
            oe = o.evaluated_get(dg)
            if oe.hide_render or oe.matrix_world.to_scale().length < 1e-3: continue
            pts = [proj(oe.matrix_world @ Vector(c)) for c in oe.bound_box]
            b4 = (min(p.x for p in pts), min(p.y for p in pts), max(p.x for p in pts), max(p.y for p in pts))
            if b4[2] - b4[0] > 3: bx[o.name] = [round(v) for v in b4]
    ks = sorted(bx); tight = []
    for i, a in enumerate(ks):
        for c in ks[i + 1:]:
            P, Q = bx[a], bx[c]; g = max(Q[0] - P[2], P[0] - Q[2], Q[1] - P[3], P[1] - Q[3])
            if g < 6: tight.append((a, c, g))
    return bx, tight
chk = {f: boxes_at(f) for f in (300, 528, 700, 1095, 1216, 1530)}
json.dump(dict(log=log, mapping=mapping, checks={f: dict(boxes=v[0], tight=v[1]) for f, v in chk.items()}),
          open(out + '.labels.json', 'w'), indent=1)
for f, v in chk.items(): print('TIGHT', f, v[1])
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True, compress=False)
print('LABELS DONE', json.dumps(log)[:1500])
