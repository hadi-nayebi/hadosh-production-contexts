"""Unit 3 v3 rollout: labels (B sizes + roles), caption pills, readouts. Run on the arrows-upgraded a1 file.
blender -b -t 2 Picture-03-Ravi-v3-a1.blend -P apply_labels_v3.py -- <out.blend> <choice-B.json> [step]
step: 'labels' (C2 transplant + roles), 'pills' (C5), 'readouts' (C3), or 'all'.
Key times are never moved. Arrow tips never move. Only labels are nudged."""
import bpy, sys, json, math, mathutils
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
A = sys.argv[sys.argv.index('--')+1:]
OUT, CHOICE = A[0], A[1]
STEP = A[2] if len(A) > 2 else 'all'
sc = bpy.context.scene; cam = sc.camera
F_TRAY = 2680          # = original 2700, the proven label frame
F_PILL = 2000          # all five caption pills on, full size
LOG = dict(step=STEP)

def srgb2lin(c):
    return c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4
def hexlin(h):
    h = h.strip('#'); return [srgb2lin(int(h[i:i+2], 16)/255) for i in (0, 2, 4)]
LABEL_INK, LABEL_CARD = hexlin('#231A12'), hexlin('#F5E7C9')
FOCUS, CONTEXT = hexlin('#B16D19'), hexlin('#857D70')
HONEY_OLD = (0.44, 0.153, 0.01)
DARK_LINE = (0.065, 0.036, 0.015)
def lum(c): return 0.2126*c[0]+0.7152*c[1]+0.0722*c[2]
def lerp(a, b, t): return [x+(y-x)*t for x, y in zip(a, b)]
def dist(a, b): return math.sqrt(sum((x-y)**2 for x, y in zip(a, b)))

def proj(p):
    v = w2c(sc, cam, p); return Vector((v.x*1280, (1-v.y)*720))
def ppu_up(o):
    p = o.matrix_world.translation
    up = (o.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
    return (proj(p+up*0.01)-proj(p)).length*100
def em_px(o):
    return ppu_up(o)*o.matrix_world.to_scale().y*o.data.size
def set_extent_local(m, W, H):
    me = m.data; xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
    dw = W/2-(max(xs)-min(xs))/2; dh = H/2-(max(ys)-min(ys))/2
    for v in me.vertices:
        v.co.x += dw if v.co.x > 1e-6 else (-dw if v.co.x < -1e-6 else 0)
        v.co.y += dh if v.co.y > 1e-6 else (-dh if v.co.y < -1e-6 else 0)
    me.update()
def ext_local(m):
    xs = [v.co.x for v in m.data.vertices]; ys = [v.co.y for v in m.data.vertices]
    return max(xs)-min(xs), max(ys)-min(ys)
def upd(f):
    sc.frame_set(f); bpy.context.view_layer.update()

# ------------------------------------------------------------------ role colour remap
def cls(rgb):
    r, g, b = rgb
    if g > r+0.05: return 'teal'
    if r > 0.4 and g < 0.1: return 'red'
    if dist(rgb, HONEY_OLD) < 0.03: return 'honey'
    return 'context'
def colour_curves(mat):
    ad = mat.node_tree.animation_data if mat.node_tree else None
    if not (ad and ad.action): return {}
    groups = {}
    for c in ad.action.fcurves:
        # colour inputs only: inputs[0] of Body/Bounce/Glow, channels r,g,b. Strength (inputs[1]) untouched.
        if c.data_path.endswith('inputs[0].default_value') and c.array_index < 3:
            groups.setdefault(c.data_path, [None]*3)[c.array_index] = c
    return groups
def keyed_rgbs(cs):
    fr = sorted({int(round(k.co.x)) for c in cs for k in c.keyframe_points})
    return fr, {f: [c.evaluate(f) for c in cs] for f in fr}
def write(cs, newmap):
    for i, c in enumerate(cs):
        for k in c.keyframe_points:
            f = int(round(k.co.x)); v = newmap[f][i]
            d = v-k.co.y; k.co.y = v; k.handle_left.y += d; k.handle_right.y += d
        c.update()
def set_static(mat, rgb):
    mat.diffuse_color = list(rgb)+[1]
    for n in mat.node_tree.nodes:
        if n.name in ('Body', 'Bounce', 'Glow') and len(n.inputs) and hasattr(n.inputs[0].default_value, '__len__'):
            n.inputs[0].default_value = list(rgb)+[1]

def remap_material(mat, part):
    rep = dict(states={}, ramps=0)
    groups = colour_curves(mat)
    if not groups:
        tgt = LABEL_INK if part == 'ink' else LABEL_CARD if part == 'tablet' else None
        if tgt is None:
            nd = mat.node_tree.nodes.get('Body'); old = list(nd.inputs[0].default_value)[:3]
            tgt = FOCUS if cls(old) != 'context' else CONTEXT
        set_static(mat, tgt); rep['static'] = True; return rep
    name = mat.name
    for path, cs in groups.items():
        fr, old = keyed_rgbs(cs); new = {}
        for f in fr:
            o = old[f]
            if part == 'ink': n = LABEL_INK
            elif part == 'tablet': n = LABEL_CARD
            else:
                k = cls(o); n = CONTEXT if k == 'context' else FOCUS
                rep['states'][str(tuple(round(x, 3) for x in o))] = 'CONTEXT' if k == 'context' else 'FOCUS'
            new[f] = n
        # accents (items 19-21 kept): ramps re-anchored on the new base colours
        if 'head honey W4b' in name:
            # teal -> honey ramp (2894-2902) is focus->focus = honey holds; honey -> dark ramp (2904-2923) fades honey->grey
            for f in fr:
                if 2893 < f < 2924:
                    if f <= 2903: new[f] = FOCUS
                    else:
                        d = [b-a for a, b in zip(HONEY_OLD, DARK_LINE)]
                        t = sum((x-a)*dd for x, a, dd in zip(old[f], HONEY_OLD, d))/sum(dd*dd for dd in d)
                        new[f] = lerp(FOCUS, CONTEXT, max(0, min(1, t)))
                    rep['ramps'] += 1
        if 'glow W3' in name and 'Bounce' in path:
            peak = max((old[f] for f in fr if 1500 < f < 1520), key=lum)
            d = [b-a for a, b in zip(DARK_LINE, peak)]
            for f in fr:
                if 1504 < f < 1516:
                    t = sum((x-a)*dd for x, a, dd in zip(old[f], DARK_LINE, d))/sum(dd*dd for dd in d)
                    new[f] = lerp(CONTEXT, list(peak), max(0, min(1, t)))   # peak kept absolute (passed contrast review)
                    rep['ramps'] += 1
            rep['glow_peak'] = [round(x, 3) for x in peak]
        if 'sheen' in name and 'Bounce' in path:
            RED = (0.503, 0.063, 0.014)
            pk = max((old[f] for f in fr if f >= 3900), key=lum)
            kmax = lum(pk)/lum(RED)
            for f in fr:
                if f >= 3900 and dist(old[f], RED) > 0.005:
                    t = (lum(old[f])-lum(RED))/(lum(pk)-lum(RED))
                    new[f] = [x*(1+t*(kmax-1)) for x in FOCUS]   # brighter honey bead, same brightness ratio as the red bead
                    rep['ramps'] += 1
            rep['bead_ratio'] = round(kmax, 3)
        write(cs, new)
    # static defaults follow the first key
    return rep

def do_labels():
    D = json.load(open(CHOICE)); log = []
    for n, v in D.items():
        o = bpy.data.objects[n]
        if n.startswith('Word | '):
            o.delta_location = v['dloc']
            ink = [c for c in o.children if c.type == 'FONT'][0]
            i = v['ink']; ink.scale = i['scale']; ink.data.body = i['body']
            ink.data.font = bpy.data.fonts[i['font']]; ink.data.space_character = i['space']
        elif 'verts' in v:
            assert len(v['verts']) == len(o.data.vertices), n
            for vt, co in zip(o.data.vertices, v['verts']): vt.co = co
            o.data.update()
        elif n.startswith('Tag | '):
            o.delta_scale = v['dscale']
        elif n == 'Ink | smaller':
            o.delta_scale = v['dscale']; o.data.body = v['body']; o.data.font = bpy.data.fonts[v['font']]
            o.data.space_character = v['space']; o.data.shear = v['shear']
    log.append('transplanted %d objects from label-choice B' % len(D))
    # uniform 3 px border (focus moves between boats over time; colour carries the role, geometry is static)
    upd(F_TRAY)
    for gl in [o for o in bpy.data.objects if o.name.startswith('Glaze | ')]:
        b = gl.name.split('| ')[1]; rim = bpy.data.objects['Rim | '+b]
        ink = [c for c in bpy.data.objects['Word | '+b].children if c.type == 'FONT'][0]
        bw_world = 3/ppu_up(ink); bw = bw_world/gl.matrix_world.to_scale().x
        W, H = ext_local(gl); set_extent_local(rim, W+2*bw, H+2*bw)
    log.append('rims: uniform 3 px border at frame %d' % F_TRAY)
    # role colours
    maps = {}
    for m in bpy.data.materials:
        if not m.name.startswith('Map | ') or not m.node_tree: continue
        parts = m.name.split(' | ')
        if len(parts) < 3: continue
        part = parts[2]
        if part in ('ink', 'tablet', 'edge', 'line') or 'W4b' in part:
            maps[m.name] = remap_material(m, part if part in ('ink', 'tablet', 'edge') else 'line')
    LOG['labels'] = dict(log=log, materials=maps,
                         untouched_map_mats=sorted(m.name for m in bpy.data.materials if m.name.startswith('Map | ') and m.name not in maps))

def do_pills():
    # Caption pills (frames ~205-2485): CAPS Oswald on coloured enamel -> boat-name standard:
    # lowercase Lora in LABEL_INK on the cream card, same em size as the boat cards, 3 px role-coloured border
    upd(F_TRAY)
    ref = [c for c in bpy.data.objects['Word | canoe'].children if c.type == 'FONT'][0]
    target_em = em_px(ref)
    upd(F_PILL); rep = {}
    tags = [o for o in bpy.data.objects if o.name.startswith('Tag | ') and o.name[6:] not in ('SIZE', 'EARLIER', 'RECENT')
            and ('Map | %s | ink' % o.name[6:].lower()) in bpy.data.materials and (o.name[6:]+' | enamel') in bpy.data.objects]
    dg = bpy.context.evaluated_depsgraph_get()
    for t in tags:
        up = t.name[6:]; b = up.lower()
        ink = bpy.data.objects['Ink | '+up]; en = bpy.data.objects[up+' | enamel']
        oe = ink.evaluated_get(dg); bb = [Vector(c) for c in oe.bound_box]
        old_tw = (max(p.x for p in bb)-min(p.x for p in bb))*ink.scale.x
        old_th = (max(p.y for p in bb)-min(p.y for p in bb))*ink.scale.y
        W0, H0 = ext_local(en); padx = W0-old_tw; pady = H0-old_th
        old_em = em_px(ink)
        ink.data.body = b; ink.data.font = bpy.data.fonts['Lora Bold']; ink.data.space_character = 1.0
        k = target_em/old_em; ink.scale = [s*k for s in ink.scale]
        ink.material_slots[0].material = bpy.data.materials['Map | %s | ink' % b]
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        oe = ink.evaluated_get(dg); bb = [Vector(c) for c in oe.bound_box]
        tw = (max(p.x for p in bb)-min(p.x for p in bb))*ink.scale.x
        # height from a cap-height reference box (Lora lowercase has ascenders and descenders)
        cx = (max(p.x for p in bb)+min(p.x for p in bb))/2*ink.scale.x
        ink.location.x -= cx   # centre the visible word on the card
        ratio = k*old_em/old_em
        W = tw+padx*k*0.75; H = H0*k*0.92
        set_extent_local(en, W, H)
        en.material_slots[0].material = bpy.data.materials['Map | %s | tablet' % b]
        # border: copy of the card mesh, 3 px larger, just behind it, in the boat's role colour (edge material)
        rim = bpy.data.objects.get('PillRim | '+b)
        if not rim:
            rim = bpy.data.objects.new('PillRim | '+b, en.data.copy())
            for col in en.users_collection: col.objects.link(rim)
            rim.parent = t; rim.matrix_parent_inverse = en.matrix_parent_inverse.copy()
        rim.location = (en.location.x, en.location.y, en.location.z-0.004)
        rim.data = en.data.copy()
        bw = 3/ppu_up(en)/en.matrix_world.to_scale().x
        set_extent_local(rim, W+2*bw, H+2*bw)
        rim.material_slots[0].material = bpy.data.materials['Map | %s | edge' % b]
        rim.hide_render = en.hide_render; rim.hide_viewport = en.hide_viewport
        bpy.context.view_layer.update()
        rep[b] = dict(em_px_old=round(old_em, 1), em_px_new=round(em_px(ink), 1), card=[round(W, 3), round(H, 3)])
    LOG['pills'] = rep

def do_readouts():
    rep = {}
    # [7, 4] readout group (B035): digits measured 22.0 px (Ink | 7 / 4 box height) -> >= 24 px
    g = bpy.data.objects['B035 | Speedboat coordinates']; k = 25.0/22.0
    g.delta_scale = [k]*3; rep['B035'] = round(k, 3)
    # "c. 1600" wide-shot ticket (B017 .001): digits 19.0 px -> scale the whole ticket so text, paper and pins stay one object
    t = bpy.data.objects['B017 | Era ticket.001']; k2 = 24.7/19.0
    t.delta_scale = [k2]*3; rep['B017.001'] = round(k2, 3)
    LOG['readouts'] = rep

def box_check(frames):
    res = {}
    for f in frames:
        upd(f); dg = bpy.context.evaluated_depsgraph_get(); boxes = {}
        for o in bpy.data.objects:
            if o.type != 'MESH' or o.hide_render: continue
            if not (o.name.startswith(('Rim |', 'PillRim |')) or o.name.endswith('| enamel') or o.name in ('Coordinates | ink',) or o.name.startswith('Era | deckled edge')): continue
            if o.matrix_world.to_scale().length < 0.05: continue
            oe = o.evaluated_get(dg); pts = [proj(oe.matrix_world @ Vector(c)) for c in oe.bound_box]
            bx = (min(p.x for p in pts), min(p.y for p in pts), max(p.x for p in pts), max(p.y for p in pts))
            if bx[2]-bx[0] > 3 and bx[2] > 0 and bx[0] < 1280 and bx[3] > 0 and bx[1] < 720: boxes[o.name] = [round(v) for v in bx]
        ks = sorted(boxes); tight = []
        for i, a in enumerate(ks):
            for c in ks[i+1:]:
                Aa, Bb = boxes[a], boxes[c]
                inside = lambda P, Q: P[0] <= Q[0] and P[1] <= Q[1] and P[2] >= Q[2] and P[3] >= Q[3]
                if inside(Aa, Bb) or inside(Bb, Aa): continue          # card inside its own border
                if a.startswith('Era | deckled') and c.startswith('Era | deckled'): continue   # one ticket
                gap = max(Bb[0]-Aa[2], Aa[0]-Bb[2], Bb[1]-Aa[3], Aa[1]-Bb[3])
                if gap < 6: tight.append((a, c, gap))
        res[f] = dict(boxes=boxes, tight=tight)
    return res

if STEP in ('labels', 'all', 'allsweep'): do_labels()
if STEP in ('pills', 'all', 'allsweep'): do_pills()
if STEP in ('readouts', 'all', 'allsweep'): do_readouts()

def nudge(name, dx, dy, f):
    # same screen-pixel nudge as apply_label_standard.py / apply_label_choice.py (labels only)
    upd(f); o = bpy.data.objects[name]; p = o.matrix_world.translation; a = proj(p)
    px = (proj(p+Vector((0.01, 0, 0)))-a)*100; py = (proj(p+Vector((0, 0.01, 0)))-a)*100
    Mx = mathutils.Matrix(((px.x, py.x), (px.y, py.y))); w = Mx.inverted() @ Vector((dx, dy))
    P = (o.parent.matrix_world @ o.matrix_parent_inverse).inverted().to_3x3() if o.parent else mathutils.Matrix.Identity(3)
    o.delta_location = Vector(o.delta_location)+P @ Vector((w.x, w.y, 0))
    LOG.setdefault('nudges', []).append(dict(obj=name, px=[dx, dy], frame=f))

if STEP in ('pills', 'all', 'allsweep'):
    # EARLIER grew to B size (x1.186); the kayak pill now touches it at 1720-2467 -> move the canoe/kayak pills left
    nudge('Tag | KAYAK', -15, 0, F_PILL); nudge('Tag | CANOE', -19, 0, F_PILL)
    # galleon pill touched EARLIER already in v2 (0 px at 1249); B-size EARLIER makes it -6 -> move the pill right
    nudge('Tag | GALLEON', 20, 0, 1249)
if STEP in ('readouts', 'all', 'allsweep'):
    # bigger [7, 4] readout touches the speedboat card (-1 px) and sits 5 px from hovercraft -> move readout only
    nudge('B035 | Speedboat coordinates', -3, 8, 3800)
    # bigger c. 1600 ticket would cover EARLIER at 469-589 -> slide the whole ticket right of the axis word
    import os
    nudge('B017 | Era ticket.001', int(os.environ.get('TDX', '56')), int(os.environ.get('TDY', '0')), 517)
LOG['boxes'] = box_check((list(range(*map(int, __import__('os').environ['SWEEP'].split(',')))) if __import__('os').environ.get('SWEEP') else list(range(1, 4085, 12))) if STEP in ('sweep', 'allsweep') else [F_TRAY, F_PILL, 1720, 2440, 450, 3800, 3331])
json.dump(LOG, open(OUT+'.json', 'w'), indent=1)
for f, r in LOG['boxes'].items():
    if r['tight'] or STEP not in ('sweep', 'allsweep'): print('TIGHT', f, r['tight'])
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True)
print('SAVED', OUT)
