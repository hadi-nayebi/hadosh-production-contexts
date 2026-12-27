"""REV-U5-ARROW-3D reviewer Blender check: build 3 tip arrows from the live Unit 5 spec plan in real Blender,
evaluate EVERY frame in windows around every span edge, judge tail on span hub, built tip vs declared tip,
hide_render vs drawn, and the frame-to-frame step of tail and length while drawn (visible jump)."""
import json, math, os, sys
import bpy
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import arrow_layer as AL
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, 3380
plan = AL.plan_layer(os.path.join(ROOT, 'unit5-build', 'spec'))
pick = ['cutter', 'longship', 'houseboat']   # widest, thickest-ish, thinnest shaft_d
ps = [x for x in plan['arrows'] if x['id'] in pick]
assert len(ps) == 3, [x['id'] for x in plan['arrows']]
for p in ps:
    for r in ('shaft', 'head'):
        n = p['material'][r][0] if isinstance(p['material'][r], (list, tuple)) else p['material'][r]
        if n not in bpy.data.materials: bpy.data.materials.new(n)
coll = bpy.data.collections.new(AL.COLL_NAME); sc.collection.children.link(coll)
AL.build_hubs(bpy, plan, coll)
made = AL.build_arrows(bpy, dict(plan, arrows=ps), coll)
frames = sorted(set(list(range(920, 941)) + list(range(1808, 1822)) + list(range(2150, 2162)) +
                    list(range(2288, 2305)) + list(range(3108, 3125)) + [300, 1500, 2700, 3380]))
bad = []; prev = {}
for f in frames:
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for p in ps:
        m = made[p['id']]
        root = tuple(m['root'].evaluated_get(dg).matrix_world.translation)
        head = m['head'].evaluated_get(dg)
        apex = tuple(head.matrix_world @ head.data.vertices[AL.SEGMENTS].co)
        hn, hub, _q, length, tip = AL._tip_state(p, f)
        drawn = any(a <= f <= b for a, b in p['drawn_runs'])
        hide = m['shaft'].evaluated_get(dg).hide_render
        hideh = m['head'].evaluated_get(dg).hide_render
        te, pe = math.dist(root, hub), math.dist(apex, tip)
        blen = math.dist(root, apex)
        step = lenstep = None
        if p['id'] in prev and prev[p['id']][0] == f - 1:
            _, pr, pl, pd = prev[p['id']]
            step = math.dist(root, pr); lenstep = blen / pl if pl > 0 else float('inf')
            if drawn and pd and step > 0.02:
                bad.append('%s f%d VISIBLE TAIL JUMP %.3f u (len %.4f -> %.4f)' % (p['id'], f, step, pl, blen))
        prev[p['id']] = (f, root, blen, drawn)
        if te > 1e-4: bad.append('%s f%d tail off %s %.3g' % (p['id'], f, hn, te))
        if drawn and pe > 1e-3: bad.append('%s f%d tip off %.3g' % (p['id'], f, pe))
        if hide == drawn or hideh == drawn: bad.append('%s f%d hide %s/%s drawn %s' % (p['id'], f, hide, hideh, drawn))
        if f in (300, 929, 930, 1500, 2295, 2296, 3115, 3116, 3380) or (step and step > 0.02):
            print('%s f%d %s drawn=%s tail_err=%.2g tip_err=%.2g built_len=%.4f step=%s' % (p['id'], f, hn, drawn, te, pe, blen, 'n/a' if step is None else '%.4f' % step))
print('JUMPS/FAULTS (%d):' % len(bad)); [print(' ', b) for b in bad]
print('REVIEW BLENDER', 'PASS' if not bad else 'FAIL')
