# Unit 4 v3 step 2: make Unit 4 frames 1..T0 (hold before the camera move) match Unit 3's fixed last frame.
# Reference: U3 object listing at frame 4084 (list_labels.py run on the FIXED Unit 3 scene) — world matrices of
# 'Word | <boat>' roots, inks, cards; readout, SMALLER, axis tags, arrowheads where names match.
# Method (no new keys, no key times moved): for each matched object, solve the local loc/scale that gives Unit 3's
# world matrix at frame 1, and offset only the HOLD keys (frame <= T0 whose value equals the frame-1 value).
# Static ink/card size differences are absorbed by the root's keyed scale (uniform, from ink world scale), so the
# cards then tween to Unit 4's 3D layout on the existing transition keys. Residuals are reported, not hidden.
# blender -b U4.blend -P u4_join.py -- U3_LIST.json OUT.blend [apply|dry]
import bpy, sys, json, hashlib
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index('--') + 1:]
ref = json.load(open(A[0])); out = A[1]; mode = A[2] if len(A) > 2 else 'dry'
sc = bpy.context.scene
def sig():
    rows = sorted([a.name, c.data_path, c.array_index, [round(k.co.x, 3) for k in c.keyframe_points]]
                  for a in bpy.data.actions for c in a.fcurves)
    return [hashlib.sha256(json.dumps(rows).encode()).hexdigest(), len(rows), sum(len(r[3]) for r in rows)]
S0 = sig()
# T0 = first camera key after frame 1 where the camera starts to move
cam = sc.camera; T0 = None
if cam.animation_data and cam.animation_data.action:
    sc.frame_set(1); m1 = cam.matrix_world.copy()
    for f in range(2, 200):
        sc.frame_set(f)
        if any(abs(a - b) > 1e-6 for ra, rb in zip(cam.matrix_world, m1) for a, b in zip(ra, rb)):
            T0 = f - 1; break
T0 = T0 or 33
TWIN = 120   # transition window: offsets only where the next key lands by here (JOIN34: transition ~33-97)
rep = dict(T0=T0, sig_before=S0, objects={})
M = lambda rows: Matrix([list(r) for r in rows])
def world_scale(mw): return Vector(mw.to_scale())
def hold_offset(o, path, idx, target):
    """Offset keys <= T0 that hold the frame-1 value. Returns (n_keys, done)."""
    ad = o.animation_data
    if not (ad and ad.action): return 0, False
    fc = ad.action.fcurves.find(path, index=idx)
    if not fc: return 0, False
    v1 = fc.evaluate(1); d = target - v1
    ks = sorted(fc.keyframe_points, key=lambda k: k.co.x)
    nxt = next((k.co.x for k in ks if abs(k.co.y - v1) > 1e-6), None)
    if nxt is not None and nxt > TWIN: return 0, False
    n = 0
    for k in sorted(fc.keyframe_points, key=lambda k: k.co.x):   # the opening hold: leading keys at the frame-1 value
        if abs(k.co.y - v1) > 1e-6: break                       # first different key = transition target, kept
        k.co.y += d; k.handle_left.y += d; k.handle_right.y += d; n += 1
    fc.update()
    return n, n > 0 and abs(fc.evaluate(1) - target) < 1e-5
sc.frame_set(1); bpy.context.view_layer.update()
names = [n for n in ref if n.startswith('Word | ') and n in bpy.data.objects]
MATS = ref.get('__materials__', {})
def par(o): return o.parent.name if o.parent else None
extra = [n for n in ref if not n.startswith('__') and n in bpy.data.objects
         and not n.startswith(('Word |', 'Glaze |', 'Rim |', 'Clear plate', 'Ink | '))   # inks follow their roots
         and ref[n].get('parent') == par(bpy.data.objects[n])]
def chain(o):
    while o: yield o.name; o = o.parent
READOUT = 'B035 | Speedboat coordinates'      # the [6, 2] readout on screen at the cut (JOIN34 sec. 3)
ro = [n for n in ref if n in bpy.data.objects and READOUT in list(chain(bpy.data.objects[n]))
      and ref[n].get('parent') == par(bpy.data.objects[n])]
# readout group may differ only statically: allowed when not visible after the opening (checked below)
STATIC_OK = set(ro)
extra += [n for n in ro if n not in extra]
extra += [n for n in ('Ink | smaller',) if n in ref and n in bpy.data.objects and n not in extra]
for name in names + extra:
    o = bpy.data.objects[name]; r = ref[name]
    sc.frame_set(1); bpy.context.view_layer.update()
    M3 = M(r['mw'])
    if name.startswith('Word | '):
        b = name[7:]
        ink3 = next((k for k in ref if k.startswith('Ink |') and ref[k]['parent'] == name), None)
        ink4 = next((c for c in o.children if c.type == 'FONT' and not c.name.startswith('Clear plate')), None)
        if ink3 and ink4:
            k_ink = world_scale(M(ref[ink3]['mw'])).x / ink4.matrix_world.to_scale().x
        else:
            k_ink = 1.0
        # desired root world = U3 root world location/rotation, scale = current U4 root scale * k_ink
        loc3, rot3, _ = M3.decompose()
        cur = o.matrix_world.to_scale() * k_ink
        Mw = Matrix.LocRotScale(loc3, rot3, cur)
        rep['objects'][name] = dict(k_ink=round(k_ink, 4))
    else:
        Mw = M3
    P = (o.parent.matrix_world @ o.matrix_parent_inverse) if o.parent else Matrix.Identity(4)
    L = P.inverted() @ Mw
    loc, rot, sca = L.decompose()
    tl = [loc[i] - o.delta_location[i] for i in range(3)]
    ts = [sca[i] / o.delta_scale[i] if o.delta_scale[i] else sca[i] for i in range(3)]
    res = {}
    for path, tgt in (('location', tl), ('scale', ts)):
        for i in range(3):
            cur = getattr(o, path)[i]
            if abs(cur - tgt[i]) < 1e-6: continue
            if mode == 'apply':
                n, ok = hold_offset(o, path, i, tgt[i])
                ad = o.animation_data
                keyed = ad and ad.action and ad.action.fcurves.find(path, index=i)
                if not ok and name in STATIC_OK and not keyed:
                    vec = list(getattr(o, path)); vec[i] = tgt[i]; setattr(o, path, vec)
                    res['%s[%d]' % (path, i)] = 'static set (readout)'; continue
                if not ok:
                    res['%s[%d]' % (path, i)] = 'NOT KEYED IN HOLD: need %.5f have %.5f' % (tgt[i], cur)
                else: res['%s[%d]' % (path, i)] = 'offset %d keys' % n
            else: res['%s[%d]' % (path, i)] = '%.5f -> %.5f' % (cur, tgt[i])
    rd = (rot.to_euler() if True else None)
    rep['objects'].setdefault(name, {}).update(res)
# card/ink/edge colours at the cut = Unit 3's last-frame values (hold keys only)
rep['materials'] = {}
for mn, nodes in MATS.items():
    m = bpy.data.materials.get(mn)
    if not m or not m.node_tree: continue
    ad = m.node_tree.animation_data; r = {}
    for nn, col in nodes.items():
        path = 'nodes["%s"].inputs[0].default_value' % nn
        fcs = {c.array_index: c for c in (ad.action.fcurves if ad and ad.action else []) if c.data_path == path}
        for i in range(3):
            fc = fcs.get(i)
            v1 = fc.evaluate(1) if fc else m.node_tree.nodes[nn].inputs[0].default_value[i]
            if abs(v1 - col[i]) < 1e-4: continue
            if not fc: r['%s[%d]' % (nn, i)] = 'NOT KEYED: need %.4f have %.4f' % (col[i], v1); continue
            ks = sorted(fc.keyframe_points, key=lambda k: k.co.x)
            nxt = next((k.co.x for k in ks if abs(k.co.y - v1) > 1e-6), None)
            if nxt is not None and nxt > TWIN:
                r['%s[%d]' % (nn, i)] = 'NEXT KEY AT %d (> %d): would drift; need %.4f have %.4f' % (nxt, TWIN, col[i], v1); continue
            if mode == 'apply':
                d = col[i] - v1; n = 0
                for k in ks:
                    if abs(k.co.y - v1) > 1e-6: break
                    k.co.y += d; k.handle_left.y += d; k.handle_right.y += d; n += 1
                fc.update(); r['%s[%d]' % (nn, i)] = 'offset %d keys %.4f->%.4f' % (n, v1, col[i])
            else: r['%s[%d]' % (nn, i)] = '%.4f -> %.4f' % (v1, col[i])
    if r: rep['materials'][mn] = r
sc.frame_set(1); bpy.context.view_layer.update()
if mode == 'apply':
    done = set(); ratios = []
    for name in names:
        b = name[7:]
        for part in ('Glaze', 'Rim'):
            n3 = '%s | %s' % (part, b)
            if n3 not in ref or 'mesh_wh' not in ref[n3] or n3 not in bpy.data.objects: continue
            o = bpy.data.objects[n3]; me = o.data
            if me.name in done: continue
            done.add(me.name)
            s4 = o.matrix_world.to_scale(); s3 = M(ref[n3]['mw']).to_scale()
            tw = ref[n3]['mesh_wh'][0] * s3.x / s4.x; th = ref[n3]['mesh_wh'][1] * s3.y / s4.y
            xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
            dw = (tw - (max(xs) - min(xs))) / 2; dh = (th - (max(ys) - min(ys))) / 2
            for v in me.vertices:
                v.co.x += dw if v.co.x > 1e-6 else (-dw if v.co.x < -1e-6 else 0)
                v.co.y += dh if v.co.y > 1e-6 else (-dh if v.co.y < -1e-6 else 0)
            if part == 'Glaze': ratios.append(((tw) / (max(xs) - min(xs)), th / (max(ys) - min(ys))))
            me.update()
    # boats Unit 3 doesn't have (cutter): same card recipe, by the median padding ratio of the matched cards
    import statistics as st
    if ratios:
        rw = st.median(r[0] for r in ratios); rh = st.median(r[1] for r in ratios)
        for o in bpy.data.objects:
            if not o.name.startswith('Word | ') or o.name in names: continue
            b = o.name[7:]; g = bpy.data.objects.get('Glaze | ' + b); rm = bpy.data.objects.get('Rim | ' + b)
            if not g or not rm or g.data.name in done: continue
            def dims(me):
                xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; return max(xs) - min(xs), max(ys) - min(ys)
            gw, gh = dims(g.data); bw, bh = dims(rm.data)
            for me, tw, th in ((g.data, gw * rw, gh * rh), (rm.data, gw * rw + (bw - gw), gh * rh + (bh - gh))):
                if me.name in done: continue
                done.add(me.name); w, h = dims(me); dw, dh = (tw - w) / 2, (th - h) / 2
                for v in me.vertices:
                    v.co.x += dw if v.co.x > 1e-6 else (-dw if v.co.x < -1e-6 else 0)
                    v.co.y += dh if v.co.y > 1e-6 else (-dh if v.co.y < -1e-6 else 0)
                me.update()
            rep['objects'][o.name] = dict(card_recipe_ratio=[round(rw, 4), round(rh, 4)])
    bpy.context.view_layer.update()
# residuals: card world extents (glaze/rim) vs Unit 3, in world units ratio
for name in names:
    b = name[7:]
    for part in ('Glaze', 'Rim'):
        n3 = '%s | %s' % (part, b)
        if n3 in ref and 'mesh_wh' in ref[n3] and n3 in bpy.data.objects:
            o = bpy.data.objects[n3]; s = o.matrix_world.to_scale()
            xs = [v.co.x for v in o.data.vertices]; ys = [v.co.y for v in o.data.vertices]
            w4 = ((max(xs) - min(xs)) * s.x, (max(ys) - min(ys)) * s.y)
            s3 = M(ref[n3]['mw']).to_scale(); w3 = (ref[n3]['mesh_wh'][0] * s3.x, ref[n3]['mesh_wh'][1] * s3.y)
            rep['objects'][name]['%s_ratio_u4/u3' % part] = [round(w4[0] / w3[0], 4), round(w4[1] / w3[1], 4)]
# visibility of readout group after the opening hold (static edits must not show later)
vis = {}
dg = bpy.context.evaluated_depsgraph_get()
for f in range(1, sc.frame_end + 1, 6):
    sc.frame_set(f)
    for n in ro:
        oe = bpy.data.objects[n].evaluated_get(dg)
        if bpy.data.objects[n].type in ('FONT', 'MESH') and not oe.hide_render and oe.matrix_world.to_scale().length > 1e-3:
            vis.setdefault(n, []).append(f)
rep['readout_visible_frames'] = {n: [v[0], v[-1], len(v)] for n, v in vis.items()}
S1 = sig(); rep['sig_after'] = S1
json.dump(rep, open(out + '.join.json', 'w'), indent=1)
print('T0', T0, 'SIG', 'SAME' if S0 == S1 else 'DIFF')
if mode == 'apply':
    assert S0 == S1
    bpy.ops.wm.save_as_mainfile(filepath=out, copy=True, compress=True)
print('JOIN DONE', mode)
