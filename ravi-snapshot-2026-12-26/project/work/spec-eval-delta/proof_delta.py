"""KIT-SPEC-EVAL-DELTA proof (plain Python, no Blender).
1. The 408 composition rows REV-U3-C1-INPUTS logged (comp-bad.json): recompute expected with the old and new
   kit/spec_eval; compare against the v6 evaluated dump (= the built scene, reviewer: built == v6) and against the
   logged built translation. 353 delta rows must now pass COMP_TOL; the 55 B033/Flash rows must still fail.
2. Every frame 1-4084: the 86 delta-chain objects, new spec_eval world == v6 dump mw (where drawn and not inside a
   declared intended difference / anim-driven span we can't judge -> reported, not hidden).
3. Units 1 and 2: composition_expected for every layout object at every proof frame, old vs new, bytes identical.
4. Known-bad: drop the speedboat card's delta -> 0.0325 error must reappear; plant 0.03 delta mismatch -> fail.
"""
import importlib.util, json, os, sys
import numpy as np
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import spec_eval as NEW            # live, fixed
import check_expect as X
spec = importlib.util.spec_from_file_location('spec_eval_before', os.path.join(ROOT, 'work/spec-eval-delta/spec_eval.before.py'))
OLD = importlib.util.module_from_spec(spec); spec.loader.exec_module(OLD)
TOL = X.COMP_TOL
out = {'tol': TOL}

def load(d):
    return (json.load(open(os.path.join(d, 'layout.json'))), json.load(open(os.path.join(d, 'anim.json'))))

lay, anim = load(os.path.join(ROOT, 'unit3-build/spec'))
v = json.load(open(os.path.join(ROOT, 'unit3-build/dump/v6.json')))
NF, NO = v['n_frames'], len(v['keys'])
ix = {k: i for i, k in enumerate(v['keys'])}
mw = np.fromfile(os.path.join(ROOT, 'unit3-build/dump/v6.mw.f32'), dtype='<f4').reshape(NF, NO, 3, 4)
pres = np.fromfile(os.path.join(ROOT, 'unit3-build/dump/v6.pres.u8'), dtype='u1').reshape(NF, NO)
assert v['frames'] == [1, NF], v['frames']      # dump frames are a [first, last] range
frames = list(range(1, NF + 1))
fi = {f: i for i, f in enumerate(frames)}

def v6(n, f):
    return np.asarray(mw[fi[f], ix[n]], float)

rows = json.load(open(os.path.join(ROOT, 'work/rev-c1-inputs/comp-bad.json')))
objs = lay['objects']
def chain(n):
    c = []
    while n:
        c.append(n); n = objs[n]['parent']
    return c
CAM = {'B033', 'Flash'}
cam_rows = [r for r in rows if set(chain(r['n'])) & CAM]
delta_names = {n for n, o in objs.items() if o.get('delta')}
res = {'delta_rows': 0, 'delta_rows_pass_new': 0, 'delta_rows_fail_old': 0, 'cam_rows': len(cam_rows),
       'cam_rows_still_fail_new': 0, 'worst_new_vs_v6': 0.0, 'worst_new_vs_built_t': 0.0, 'fails': []}
names = sorted({r['n'] for r in rows})
for f in sorted({r['f'] for r in rows}):
    Wn = NEW.composition_expected(lay, anim, f, names)
    Wo = OLD.composition_expected(lay, anim, f, names)
    for r in [r for r in rows if r['f'] == f]:
        n = r['n']; cam = set(chain(n)) & CAM
        en = float(np.abs(Wn[n][:3, :4] - v6(n, f)).max())
        eo = float(np.abs(Wo[n][:3, :4] - v6(n, f)).max())
        eb = float(np.abs(Wn[n][:3, 3] - np.array(r['got_t'])).max())
        if cam:
            res['cam_rows_still_fail_new'] += eb > TOL
            continue
        res['delta_rows'] += 1
        res['delta_rows_fail_old'] += eo > TOL
        res['delta_rows_pass_new'] += (en <= TOL and eb <= TOL)
        res['worst_new_vs_v6'] = max(res['worst_new_vs_v6'], en)
        res['worst_new_vs_built_t'] = max(res['worst_new_vs_built_t'], eb)
        if not (set(chain(n)) & delta_names):
            res['fails'].append(('no delta in chain', f, n))
        if en > TOL or eb > TOL:
            res['fails'].append((f, n, en, eb))
out['comp_bad_rows'] = res

# 2. every frame, the 86 delta-chain objects
d86 = sorted({r['n'] for r in rows} - {r['n'] for r in cam_rows})
worst = (0.0, None, None); over = []
for f in frames:
    W = NEW.composition_expected(lay, anim, f, d86)
    for n in d86:
        e = float(np.abs(W[n][:3, :4] - v6(n, f)).max())
        if e > worst[0]:
            worst = (e, f, n)
        if e > TOL and pres[fi[f], ix[n]]:
            over.append((f, n, round(e, 7)))
out['every_frame_86'] = dict(objects=len(d86), frames=len(frames), worst=worst, drawn_over_tol=len(over),
                             first_over=over[:12])

# 3. Units 1 and 2 byte-identical
for u, frs in (('unit1-build', None), ('unit2-build', None)):
    d = os.path.join(ROOT, u, 'spec')
    L, A = load(d)
    pf = getattr(X, 'PROOF_FRAMES', (1,)) if u == 'unit1-build' else sorted({1, 500, 1000, 1500, 2000, 2061, 2500, 2748})
    same = True; nmat = 0
    for f in pf:
        a = NEW.composition_expected(L, A, f); b = OLD.composition_expected(L, A, f)
        for n in a:
            nmat += 1
            if a[n].tobytes() != b[n].tobytes():
                same = False
    out[u] = dict(frames=list(pf), matrices=nmat, byte_identical=same,
                  delta_objects=sum(1 for o in L['objects'].values() if o.get('delta')))

# 4. known-bads
import copy
n = 'B035 | Speedboat coordinates'
f0 = 1
L2 = copy.deepcopy(lay); L2['objects'][n]['delta'] = None
e_drop = float(np.abs(NEW.composition_expected(L2, anim, f0, [n])[n][:3, :4] - v6(n, f0)).max())
L3 = copy.deepcopy(lay); L3['objects'][n]['delta']['loc'][0] += 0.03
e_plant = float(np.abs(NEW.composition_expected(L3, anim, f0, [n])[n][:3, :4] - v6(n, f0)).max())
L4 = copy.deepcopy(lay); L4['objects']['Word | speedboat']['delta']['scale'] = [1.03] * 3
kid = [k for k, o in lay['objects'].items() if o['parent'] == 'Word | speedboat']
tgt = kid[0] if kid else 'Word | speedboat'
fd = 4084   # drawn at full size (at f1 the words/card sit at scale ~0, so a scale/rotation probe there is blind)
e_parent = float(np.abs(NEW.composition_expected(L4, anim, fd, [tgt])[tgt][:3, :4] - v6(tgt, fd)).max())
L5 = copy.deepcopy(lay); L5['objects'][n]['delta']['rot'] = [0.0, 0.0, 0.03]
e_rot = float(np.abs(NEW.composition_expected(L5, anim, fd, [n])[n][:3, :4] - v6(n, fd)).max())
out['known_bad_frame_note'] = 'scale/rotation probes at f%d; pres %s/%s; world scale at f1 card %.2e' % (fd, int(pres[fi[fd], ix[tgt]]), int(pres[fi[fd], ix[n]]), float(np.linalg.norm(v6(n, 1)[:3, 0])))
L6 = copy.deepcopy(lay); L6['objects'][n]['rot_mode'] = 'ZYX'; L6['objects'][n]['delta']['rot'] = [0.0, 0.0, 0.03]
try:
    NEW.composition_expected(L6, anim, f0, [n]); e_mode = 'NOT REFUSED'
except ValueError as ex:
    e_mode = 'refused: %s' % ex
out['known_bad'] = {'delta dropped (speedboat card)': [e_drop, e_drop > TOL],
                    'delta loc +0.03': [e_plant, e_plant > TOL],
                    'parent delta scale 1.03 -> child %s' % tgt: [e_parent, e_parent > TOL],
                    'delta rot z 0.03': [e_rot, e_rot > TOL],
                    'delta rot on ZYX mode': e_mode}
ok = (res['delta_rows'] == 353 and res['delta_rows_pass_new'] == 353 and res['delta_rows_fail_old'] == 353
      and res['cam_rows'] == 55 and res['cam_rows_still_fail_new'] == 55 and not res['fails']
      and not over and out['unit1-build']['byte_identical'] and out['unit2-build']['byte_identical']
      and all(v[1] for k, v in out['known_bad'].items() if isinstance(v, list)) and e_mode.startswith('refused'))
out['verdict'] = 'PASS' if ok else 'FAIL'
json.dump(out, open(os.path.join(ROOT, 'work/spec-eval-delta/proof.json'), 'w'), indent=1, default=str)
print(json.dumps(out, indent=1, default=str)[:4000])
sys.exit(0 if ok else 1)
