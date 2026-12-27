"""Unit 3 v3 -> v4 (Dec 23 2026): boat names to 20 px, c. 1600 ticket to 24-25 px digits, item 19 pulse on "both".
blender -b -t 1 Picture-03-Ravi-v3.blend -P edit_v4.py -- <out.blend> <logdir> K_BOAT
Key times are never moved: only existing key VALUES change (signature checked before/after)."""
import bpy, sys, json, math, hashlib, os
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view as w2c
A = sys.argv[sys.argv.index('--')+1:]
OUT, LOGD, K = A[0], A[1], float(A[2])
sc = bpy.context.scene; cam = sc.camera
LOG = dict(k_boat=K)

def proj(p):
    v = w2c(sc, cam, p); return Vector((v.x*1280, (1-v.y)*720))
def ppu_up(o):
    p = o.matrix_world.translation
    up = (o.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
    return (proj(p+up*0.01)-proj(p)).length*100
def em_px(o): return ppu_up(o)*o.matrix_world.to_scale().y*o.data.size
def upd(f): sc.frame_set(f); bpy.context.view_layer.update()
def ext_local(m):
    xs = [v.co.x for v in m.data.vertices]; ys = [v.co.y for v in m.data.vertices]
    return max(xs)-min(xs), max(ys)-min(ys)
def set_extent_local(m, W, H):
    me = m.data; xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
    dw = W/2-(max(xs)-min(xs))/2; dh = H/2-(max(ys)-min(ys))/2
    for v in me.vertices:
        v.co.x += dw if v.co.x > 1e-6 else (-dw if v.co.x < -1e-6 else 0)
        v.co.y += dh if v.co.y > 1e-6 else (-dh if v.co.y < -1e-6 else 0)
    me.update()
def scale_mesh(m, k):
    if m.data.users > 1: m.data = m.data.copy()
    for v in m.data.vertices: v.co.x *= k; v.co.y *= k
    m.data.update()

def signature():
    rows = []
    def act(owner, a):
        for c in a.fcurves:
            rows.append('%s|%s|%s|%d|%s' % (owner, a.name, c.data_path, c.array_index,
                        ','.join('%.3f' % k.co.x for k in c.keyframe_points)))
    for coll in (bpy.data.objects, bpy.data.materials, bpy.data.shape_keys, bpy.data.cameras, bpy.data.lights, bpy.data.worlds):
        for idb in coll:
            ad = getattr(idb, 'animation_data', None)
            if ad and ad.action: act(idb.name, ad.action)
            nt = getattr(idb, 'node_tree', None)
            if nt and nt.animation_data and nt.animation_data.action: act(idb.name+'#nt', nt.animation_data.action)
    rows.sort()
    nk = sum(len(r.rsplit('|', 1)[1].split(',')) for r in rows)
    return hashlib.sha256('\n'.join(rows).encode()).hexdigest(), len(rows), nk
SIG0 = signature(); LOG['sig_before'] = SIG0

# ------------------------------------------------------------ 1. boat names + cards -> 20 px ascender
boats = sorted(o.name[7:] for o in bpy.data.objects if o.name.startswith('Word | '))
F_TRAY = 2680
upd(F_TRAY)
rep = {}
for b in boats:
    w = bpy.data.objects['Word | '+b]
    ink = [c for c in w.children if c.type == 'FONT'][0]
    gl = bpy.data.objects.get('Glaze | '+b); rim = bpy.data.objects.get('Rim | '+b)
    em0 = em_px(ink)
    ink.scale = [s*K for s in ink.scale]
    ink.location.x *= K; ink.location.y *= K
    if gl: scale_mesh(gl, K)
    bpy.context.view_layer.update()
    if gl and rim:
        if rim.data.users > 1: rim.data = rim.data.copy()
        bw = 3/ppu_up(ink)/gl.matrix_world.to_scale().x
        W, H = ext_local(gl); set_extent_local(rim, W+2*bw, H+2*bw)
    rep[b] = dict(em_before=round(em0, 2), em_after=round(em_px(ink), 2))
LOG['boat_cards'] = rep
# caption pills (same em as the cards; frames ~205-2485)
upd(2000); prep = {}
for t in [o for o in bpy.data.objects if o.name.startswith('Tag | ') and o.name[6:] not in ('SIZE', 'EARLIER', 'RECENT')]:
    up = t.name[6:]; b = up.lower()
    ink = bpy.data.objects.get('Ink | '+up); en = bpy.data.objects.get(up+' | enamel'); pr = bpy.data.objects.get('PillRim | '+b)
    if not (ink and en and pr): continue
    em0 = em_px(ink)
    ink.scale = [s*K for s in ink.scale]; ink.location.x *= K
    scale_mesh(en, K); bpy.context.view_layer.update()
    W, H = ext_local(en)
    if pr.data.users > 1: pr.data = pr.data.copy()
    bw = 3/ppu_up(en)/en.matrix_world.to_scale().x
    set_extent_local(pr, W+2*bw, H+2*bw)
    prep[b] = dict(em_before=round(em0, 2), em_after=round(em_px(ink), 2))
LOG['pills'] = prep

# ------------------------------------------------------------ 2. c. 1600 wide ticket: digits constant ~24.4 px
TARGET_EM = float(os.environ.get('TICKET_EM', '50.0'))     # 49.4 em measured 24 px on pixels at f400
t = bpy.data.objects['B017 | Era ticket.001']
tink = [c for c in t.children_recursive if c.type == 'FONT' and '1600' in c.data.body][0]
fcs = [c for c in t.animation_data.action.fcurves if c.data_path == 'scale']
kf = sorted({int(round(k.co.x)) for c in fcs for k in c.keyframe_points})
LOG['ticket_keys_before'] = {f: [round(c.evaluate(f), 4) for c in fcs] for f in kf}
W0, W1 = 366, 581                    # fully grown hold .. exit start (probe: em 49.4 hold, 40.3 settled)
ratios = {}
for f in kf:
    if W0 <= f <= W1:
        upd(f); e = em_px(tink)
        if e > 1: ratios[f] = TARGET_EM/e
last = max(ratios) if ratios else None
for c in fcs:
    for k in c.keyframe_points:
        f = int(round(k.co.x))
        r = ratios.get(f, ratios[last] if (last and f > W1) else None)
        if r is None: continue
        v = k.co.y*r; d = v-k.co.y; k.co.y = v; k.handle_left.y += d; k.handle_right.y += d
    c.update()
LOG['ticket_ratios'] = {f: round(r, 4) for f, r in ratios.items()}
LOG['ticket_keys_after'] = {f: [round(c.evaluate(f), 4) for c in fcs] for f in kf}
def box(o):
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg)
    pts = [proj(oe.matrix_world @ Vector(c)) for c in oe.bound_box]
    return [min(p.x for p in pts), min(p.y for p in pts), max(p.x for p in pts), max(p.y for p in pts)]
def gap(A, B): return max(B[0]-A[2], A[0]-B[2], B[1]-A[3], A[1]-B[3])
earl = bpy.data.objects['EARLIER | enamel'] if 'EARLIER | enamel' in bpy.data.objects else None
edges = [o for o in t.children_recursive if o.type == 'MESH']
def ticket_box():
    bs = [box(o) for o in edges if o.matrix_world.to_scale().length > 1e-3]
    return [min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)]
def ticket_scan():
    rows = {}
    for f in range(W0, W1+1, 5):
        upd(f); tb = ticket_box()
        rows[f] = dict(em=round(em_px(tink), 1), box=[round(x) for x in tb],
                       gap_earlier=round(gap(tb, box(earl))) if earl and earl.matrix_world.to_scale().length > 1e-3 else None)
    return rows
scan = ticket_scan()
g = [r['gap_earlier'] for r in scan.values() if r['gap_earlier'] is not None]
LOG['ticket_scan'] = scan
if g and min(g) < 6:
    worst = min((r['gap_earlier'], f) for f, r in scan.items() if r['gap_earlier'] is not None)
    dx = 6-worst[0]+2
    upd(worst[1]); p = t.matrix_world.translation; a = proj(p)
    px = (proj(p+Vector((0.01, 0, 0)))-a)*100; py = (proj(p+Vector((0, 0.01, 0)))-a)*100
    Mx = Matrix(((px.x, py.x), (px.y, py.y))); wv = Mx.inverted() @ Vector((dx, 0))
    P = (t.parent.matrix_world @ t.matrix_parent_inverse).inverted().to_3x3() if t.parent else Matrix.Identity(3)
    t.delta_location = Vector(t.delta_location)+P @ Vector((wv.x, wv.y, 0))
    LOG['ticket_nudge_px'] = dx
    LOG['ticket_scan_after_nudge'] = ticket_scan()

TDY = float(os.environ.get('TICKET_DY', '0'))
if TDY:
    upd(540); p = t.matrix_world.translation; a = proj(p)
    px = (proj(p+Vector((0.01, 0, 0)))-a)*100; py = (proj(p+Vector((0, 0.01, 0)))-a)*100
    Mx = Matrix(((px.x, py.x), (px.y, py.y))); wv = Mx.inverted() @ Vector((0, TDY))
    P = (t.parent.matrix_world @ t.matrix_parent_inverse).inverted().to_3x3() if t.parent else Matrix.Identity(3)
    t.delta_location = Vector(t.delta_location)+P @ Vector((wv.x, wv.y, 0))
    LOG['ticket_dy_px'] = TDY
    LOG['ticket_scan_after_dy'] = ticket_scan()
# ------------------------------------------------------------ 3. item 19 pulse on "both" (canoe + hovercraft heads)
PEAK = (1.287, 0.286, 0.015)        # galleon "direction" glow peak (glow W3), same family
PROFILE = {2898: 0.0, 2899: 0.15, 2900: 0.5, 2901: 0.85, 2902: 1.0, 2903: 1.0, 2904: 1.0,
           2905: 0.93, 2906: 0.77, 2907: 0.55, 2908: 0.33, 2909: 0.15, 2910: 0.05, 2911: 0.0}
pulse = {}
for mn in ('Map | canoe | head honey W4b', 'Map | hovercraft | head honey W4b'):
    m = bpy.data.materials[mn]; act = m.node_tree.animation_data.action
    cs = [None]*3
    for c in act.fcurves:
        if c.data_path == 'nodes["Bounce"].inputs[0].default_value' and c.array_index < 3: cs[c.array_index] = c
    base = {f: [c.evaluate(f) for c in cs] for f in PROFILE}
    hit, miss = [], []
    for i, c in enumerate(cs):
        have = {int(round(k.co.x)): k for k in c.keyframe_points}
        for f, tt in PROFILE.items():
            if f not in have: miss.append((i, f)); continue
            k = have[f]; v = base[f][i]+tt*(PEAK[i]-base[f][i])
            d = v-k.co.y; k.co.y = v; k.handle_left.y += d; k.handle_right.y += d
            hit.append(f)
        c.update()
    pulse[mn] = dict(keys_set=len(hit), missing=miss, base2903=[round(x, 3) for x in base[2903]],
                     peak=[round(cs[i].evaluate(2903), 3) for i in range(3)])
LOG['pulse'] = pulse

SIG1 = signature(); LOG['sig_after'] = SIG1
LOG['times_identical'] = SIG0 == SIG1

# ------------------------------------------------------------ layout check (>=6 px) at read frames
def card_boxes(f):
    upd(f); out = {}
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.hide_render: continue
        if not (o.name.startswith(('Rim |', 'PillRim |')) or o.name.endswith('| enamel') or o.name.startswith('Era | deckled edge')): continue
        if o.matrix_world.to_scale().length < 0.05: continue
        bx = box(o)
        if bx[2]-bx[0] > 3 and bx[2] > 0 and bx[0] < 1280 and bx[3] > 0 and bx[1] < 720: out[o.name] = [round(v) for v in bx]
    tight = []; ks = sorted(out)
    inside = lambda P, Q: P[0] <= Q[0] and P[1] <= Q[1] and P[2] >= Q[2] and P[3] >= Q[3]
    for i, a in enumerate(ks):
        for c in ks[i+1:]:
            if inside(out[a], out[c]) or inside(out[c], out[a]): continue
            if a.startswith('Era | deckled') and c.startswith('Era | deckled'): continue
            gg = gap(out[a], out[c])
            if gg < 6: tight.append((a, c, gg))
    safe = [n for n, b in out.items() if b[0] < 64 or b[2] > 1216 or b[1] < 36 or b[3] > 684]
    return dict(tight=tight, outside_title_safe=safe)
LOG['layout'] = {f: card_boxes(f) for f in (450, 540, 1249, 2000, 2680, 2903, 3331, 3800, 4084)}

# ------------------------------------------------------------ handoff for Unit 4: frame 4084 state
upd(4084)
def mat_rgb(o):
    if not o.material_slots or not o.material_slots[0].material: return None
    m = o.material_slots[0].material; nt = m.node_tree
    if not nt: return [round(x, 4) for x in m.diffuse_color]
    d = {}
    for nn in ('Body', 'Bounce', 'Glow'):
        n = nt.nodes.get(nn)
        if n and hasattr(n.inputs[0].default_value, '__len__'): d[nn] = [round(x, 4) for x in n.inputs[0].default_value]
    return dict(material=m.name, **d)
def rec(o, extra=None):
    mw = o.matrix_world
    r = dict(name=o.name, type=o.type, parent=o.parent.name if o.parent else None,
             matrix_world=[[round(x, 6) for x in row] for row in mw],
             location=list(o.location), rotation_euler=list(o.rotation_euler), scale=list(o.scale),
             delta_location=list(o.delta_location), delta_scale=list(o.delta_scale),
             world_scale=[round(x, 6) for x in mw.to_scale()], hide_render=o.hide_render,
             screen_box_px=[round(v, 1) for v in box(o)] if o.type in ('MESH', 'FONT') else None, colour=mat_rgb(o))
    if o.type == 'MESH': r['local_extent'] = [round(x, 6) for x in ext_local(o)]
    if o.type == 'FONT':
        r.update(body=o.data.body, font=o.data.font.name, size=o.data.size, space_character=o.data.space_character,
                 shear=o.data.shear, em_px=round(em_px(o), 2))
    if extra: r.update(extra)
    return r
H = dict(frame=4084, scene=OUT, note='Unit 3 v4 final frame, state after the 20 px fix',
         camera=dict(name=cam.name, matrix_world=[[round(x, 6) for x in row] for row in cam.matrix_world],
                     lens=cam.data.lens, sensor_width=cam.data.sensor_width, sensor_fit=cam.data.sensor_fit,
                     shift=[cam.data.shift_x, cam.data.shift_y], clip=[cam.data.clip_start, cam.data.clip_end],
                     resolution=[sc.render.resolution_x, sc.render.resolution_y]))
cards = {}
for b in boats:
    w = bpy.data.objects['Word | '+b]; ink = [c for c in w.children if c.type == 'FONT'][0]
    gl = bpy.data.objects.get('Glaze | '+b); rim = bpy.data.objects.get('Rim | '+b)
    bw = None
    if gl and rim:
        Wg, Hg = ext_local(gl); Wr, Hr = ext_local(rim)
        bw = round((Wr-Wg)/2*gl.matrix_world.to_scale().x*ppu_up(ink), 2)
    cards[b] = dict(word=rec(w), ink=rec(ink), glaze=rec(gl) if gl else None, rim=rec(rim) if rim else None, border_px=bw)
H['boat_cards'] = cards
H['axis_pills'] = {}
for n in ('SIZE', 'EARLIER', 'RECENT'):
    tg = bpy.data.objects.get('Tag | '+n)
    if tg: H['axis_pills'][n] = dict(tag=rec(tg), parts=[rec(c) for c in tg.children_recursive])
sm = bpy.data.objects.get('Ink | smaller')
H['smaller'] = rec(sm) if sm else None
ro = [o for o in bpy.data.objects if o.type == 'FONT' and o.data.body.replace(' ', '') in ('[6,2]', '6', '2') and o.matrix_world.to_scale().length > 1e-3]
grp = set()
for o in ro:
    p = o
    while p.parent and not p.parent.name.startswith('03.'): p = p.parent
    grp.add(p.name)
H['readout_62'] = {g: dict(root=rec(bpy.data.objects[g]), parts=[rec(c) for c in bpy.data.objects[g].children_recursive
                   if c.type in ('MESH', 'FONT') and c.matrix_world.to_scale().length > 1e-3]) for g in grp}
heads = {}
for o in bpy.data.objects:
    if o.name.startswith('Arrowhead') or o.name.startswith('B016 | arrowhead'):
        heads[o.name] = rec(o)
try:
    aj = json.load(open(bpy.path.abspath('//Picture-03-Ravi-v3-a1.blend.arrows.json')))
    H['arrowhead_shrink'] = aj.get('separated', {}).get('factors', {})
except Exception as e:
    H['arrowhead_shrink'] = 'unavailable: %s' % e
H['arrowheads'] = heads
json.dump(H, open(os.path.join(LOGD, 'u3-f4084-cards.json'), 'w'), indent=1, default=str)
json.dump(LOG, open(os.path.join(LOGD, 'edit_v4.log.json'), 'w'), indent=1, default=str)
print('SIG', SIG0, SIG1, 'IDENT', SIG0 == SIG1)
print('PULSE', pulse)
print('TIGHT', {f: v['tight'] for f, v in LOG['layout'].items() if v['tight']})
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True, compress=True)
print('SAVED', OUT)
