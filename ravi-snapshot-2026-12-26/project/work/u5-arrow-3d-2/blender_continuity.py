"""U5-ARROW-3D-2 Blender proof: frame-by-frame continuity of tip-arrow tails while drawn.

Builds 4 boats (canoe, cutter, longship, houseboat) in real Blender from a plan, evaluates EVERY frame
1-3380 and judges from Blender-evaluated matrices:
  * tail (root translation) on the declared track (hub on a span, slide track inside a slide) <= 1e-4
  * built tip (head apex) on the declared tip track <= 1e-4 while drawn
  * hide_render == not drawn
  * largest single-frame tail step while drawn on both frames <= v7 max step (0.0108 u, REV-U5-ARROW-3D
    v7_slides.log) + 10% = 0.01188 u
  * largest single-frame arrow-length ratio change while drawn <= v7's own max (11.6%, v7_length_ratio.py) +10%
Mode NEW: live kit + live spec. Mode OLD (known-bad): the U5-ARROW-3D kit + its arrows.json (CONSTANT switch
at 930) built from copies -- must FAIL on the step/ratio lines.
Run: flock render-slot/blender.lock blender -b --factory-startup --python THIS -- NEW|OLD
"""
import json, math, os, shutil, sys, tempfile
import bpy
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
HERE = os.path.dirname(os.path.abspath(__file__))
mode = sys.argv[sys.argv.index('--') + 1]
spec = os.path.join(ROOT, 'unit5-build', 'spec')
if mode == 'OLD':
    kd = tempfile.mkdtemp(prefix='u5a3d2-oldkit-')
    shutil.copytree(os.path.join(ROOT, 'kit'), os.path.join(kd, 'kit'), ignore=shutil.ignore_patterns('__pycache__', 'assets'))
    os.symlink(os.path.join(ROOT, 'kit', 'assets'), os.path.join(kd, 'kit', 'assets'))
    shutil.copy(os.path.join(HERE, 'before', 'arrow_layer.py'), os.path.join(kd, 'kit', 'arrow_layer.py'))
    sd = tempfile.mkdtemp(prefix='u5a3d2-oldspec-')
    shutil.copytree(spec, os.path.join(sd, 'spec'))
    shutil.copy(os.path.join(ROOT, 'unit5-build', 'spec-hub-fill.json'), sd)
    shutil.copy(os.path.join(HERE, 'before', 'arrows.json'), os.path.join(sd, 'spec', 'arrows.json'))
    spec = os.path.join(sd, 'spec')
    sys.path.insert(0, os.path.join(kd, 'kit'))
else:
    sys.path.insert(0, os.path.join(ROOT, 'kit'))
import arrow_layer as AL
print('MODE', mode, 'kit', AL.__file__, 'spec', spec)

BOUND_STEP = 0.0108 * 1.10
BOUND_RATIO = 0.11582 * 1.10   # v7's own largest one-frame length change while drawn (v7_length_ratio.log, canoe GEN 915) +10%
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 3380
plan = AL.plan_layer(spec)
ids = ['canoe', 'cutter', 'longship', 'houseboat']
ps = [x for x in plan['arrows'] if x['id'] in ids]
assert len(ps) == 4, [x['id'] for x in ps]
for nm in {n for p in ps for n in p['material']['shaft'] + [p['material']['head']]}:
    bpy.data.materials.new(nm)
coll = bpy.data.collections.new(AL.COLL_NAME)
sc.collection.children.link(coll)
AL.build_hubs(bpy, plan, coll)
made = AL.build_arrows(bpy, dict(plan, arrows=ps), coll)


def declared_tail(p, f):
    return AL.hub_at(p, f)[1] if hasattr(AL, 'tail_at') else AL._tip_state(p, f)[1]


bad, stats = [], {}
for p in ps:
    m = made[p['id']]
    prev = None
    st = dict(max_tail_err=0.0, max_tip_err=0.0, hide_faults=0, max_step=0.0, max_step_f=None,
              max_ratio=0.0, max_ratio_f=None)
    for f in range(1, 3381):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        tail = tuple(m['root'].evaluated_get(dg).matrix_world.translation)
        head = m['head'].evaluated_get(dg)
        apex = tuple(head.matrix_world @ head.data.vertices[AL.SEGMENTS].co)
        drawn = any(a <= f <= b for a, b in p['drawn_runs'])
        hide = m['shaft'].evaluated_get(dg).hide_render
        st['max_tail_err'] = max(st['max_tail_err'], math.dist(tail, declared_tail(p, f)))
        length = math.dist(apex, tail)
        if drawn:
            st['max_tip_err'] = max(st['max_tip_err'], math.dist(apex, AL.tip_at(p, f)))
        if hide == drawn:
            st['hide_faults'] += 1
        if drawn and prev is not None and prev[0]:
            step = math.dist(tail, prev[1])
            ratio = abs(length / prev[2] - 1.0) if prev[2] > 0 else 0.0
            if step > st['max_step']:
                st['max_step'], st['max_step_f'] = step, f
            if ratio > st['max_ratio']:
                st['max_ratio'], st['max_ratio_f'] = ratio, f
        prev = (drawn, tail, length)
    stats[p['id']] = st
    print(p['id'], json.dumps({k: (round(v, 7) if isinstance(v, float) else v) for k, v in st.items()}))
    if st['max_tail_err'] > 1e-4: bad.append('%s tail off declared track by %.3g' % (p['id'], st['max_tail_err']))
    if st['max_tip_err'] > 1e-4: bad.append('%s tip off declared track by %.3g' % (p['id'], st['max_tip_err']))
    if st['hide_faults']: bad.append('%s %d hide faults' % (p['id'], st['hide_faults']))
    if st['max_step'] > BOUND_STEP:
        bad.append('%s tail jumps %.4f u in one frame at f%d (bound %.5f)' % (p['id'], st['max_step'], st['max_step_f'], BOUND_STEP))
    if st['max_ratio'] > BOUND_RATIO:
        bad.append('%s length changes x%.2f in one frame at f%d' % (p['id'], 1 + st['max_ratio'], st['max_ratio_f']))
print('CONTINUITY', mode, 'PASS' if not bad else 'FAIL %s' % bad)
sys.exit(1 if bad else 0)
