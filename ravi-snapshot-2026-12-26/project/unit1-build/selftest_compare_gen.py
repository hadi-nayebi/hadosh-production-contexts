"""Plain-Python selftest for compare_gen_fix1.py on dumps synthesised from the existing FIX1 evaluated dump
(unit1-fix2/proof/dump-fix1.json, 6 evaluated frames, held as steps over 1-1356). No Blender.
Intended changes must PASS; every negative control must FAIL with the expected kind.
Usage: python3 unit1-build/selftest_compare_gen.py [/tmp/u1-cmp-selftest]
"""
import json, os, sys, copy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import compare_gen_fix1 as C

ROOT = C.ROOT
DD = sys.argv[1] if len(sys.argv) > 1 else '/tmp/u1-cmp-selftest'
os.makedirs(DD, exist_ok=True)
# CI-COMPARE-741 (Dec 25 2026): two runs sharing one scratch dir overwrite each other's 'gen'/'fix1' files and fail
# with a misleading reshape error (ci 02:34 + run3). One run per dir, enforced: exclusive non-blocking lock, held
# for the life of the process; a second run on the same dir stops at once with a clear message (exit 2).
import fcntl
_LOCK = open(os.path.join(DD, '.selftest.lock'), 'w')
try:
    fcntl.flock(_LOCK, fcntl.LOCK_EX | fcntl.LOCK_NB)
except BlockingIOError:
    print('SCRATCH DIR IN USE by another selftest_compare_gen run: %s (use a per-run dir)' % DD); sys.exit(2)
src = json.load(open(C.P('unit1-fix2', 'proof', 'dump-fix1.json')))
pf = {int(k): v for k, v in src['per_frame'].items()}
F = 1356
held = {f: max(k for k in pf if k <= f) for f in range(1, F + 1)}
# the 6 dumped frames have no pencil on screen at f531-623 (held f300): hold the f700 state there so the pencil
# renders through its drawing span and the U1-PENCIL-PATH cases are exercised (same in reference and GEN)
_d0, _d1 = json.load(open(C.P('unit1-build', 'proof', 'pencil-ref.json')))['asserts']['drawing_frames']
held.update({f: 700 for f in range(_d0, _d1 + 1)})
KEYS = sorted(next(iter(pf.values()))['objects'])
TYPES = {k: src['objects'][k]['type'] for k in KEYS}
CAM = [k for k in KEYS if TYPES[k] == 'CAMERA'][0]
LOOK = ['look|' + p['prop'] for p in json.load(open(C.P('unit1-build', 'spec', 'look.json')))['params']]


def base():
    N = len(KEYS)
    mw = np.zeros((F, N, 12), np.float32); col = np.zeros((F, N, 4), np.float32); pres = np.zeros((F, N), np.uint8)
    per = {}
    for k0, v in pf.items():
        o = v['objects']
        per[k0] = (np.array([np.array(o[k]['mw'])[:3].ravel() for k in KEYS], np.float32),
                   np.array([o[k]['color'] for k in KEYS], np.float32),
                   np.array([0 if o[k]['hide'] else 1 for k in KEYS], np.uint8))
    for f in range(1, F + 1):
        a_, b_, c_ = per[held[f]]; mw[f - 1] = a_; col[f - 1] = b_; pres[f - 1] = c_
    chn = ['camera|lens', 'camera|sensor_width', 'camera|shift_x', 'camera|shift_y'] + LOOK
    ch = np.zeros((F, len(chn)), np.float32); ch[:, 0] = 35.0; ch[:, 1] = 36.0
    ch[:, 4:] = np.linspace(0, 1, F)[:, None]
    return dict(keys=list(KEYS), types=dict(TYPES), mw=mw, col=col, pres=pres, ch=ch, chn=chn,
                head=dict(eval_mode='depsgraph', not_evaluated=[], late_keys={}, unreadable={}, sha256_before='x', sha256_after='x'))


def write(d, label):
    F_, N = d['mw'].shape[:2]
    for ext, arr in (('mw.f32', d['mw']), ('col.f32', d['col']), ('pres.u8', d['pres']), ('ch.f32', d['ch'])):
        np.ascontiguousarray(arr).tofile(os.path.join(DD, '%s.%s' % (label, ext)))
    h = dict(d['head'], label=label, source=label, frames=[1, F_], n_frames=F_, keys=d['keys'], types=d['types'],
             channels=d['chn'], camera_key=CAM, res=[1280.0, 720.0],
             shapes={'mw.f32': [F_, N, 12], 'col.f32': [F_, N, 4], 'pres.u8': [F_, N], 'ch.f32': [F_, len(d['chn'])]})
    json.dump(h, open(os.path.join(DD, label + '.json'), 'w'))


def drop(d, names):
    keep = [i for i, k in enumerate(d['keys']) if k not in names]
    for a in ('mw', 'col', 'pres'):
        d[a] = d[a][:, keep]
    d['keys'] = [d['keys'][i] for i in keep]


def add(d, name, typ, present=True):
    F_ = d['mw'].shape[0]
    m = np.tile(np.array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0], np.float32), (F_, 1))[:, None]
    d['mw'] = np.concatenate([d['mw'], m], 1); d['col'] = np.concatenate([d['col'], np.ones((F_, 1, 4), np.float32)], 1)
    d['pres'] = np.concatenate([d['pres'], np.full((F_, 1), 1 if present else 0, np.uint8)], 1)
    d['keys'].append(name); d['types'][name] = typ


def ix(d, k):
    return d['keys'].index(k)


sets = C.intended_sets()
PREF = sets['pencil_ref']
DRAW = slice(PREF['asserts']['drawing_frames'][0] - 1, PREF['asserts']['drawing_frames'][1])   # f531-623
PENCIL = sorted(k for k in sets['pencil'] if k in KEYS)


def shift_pencil(g, sl, dx, keys=None):
    for k in (keys or PENCIL):
        g['mw'][sl, ix(g, k), 3] += dx


def write_wd(cam_mw, label='gen'):
    """Gate world dump stand-in: scene.camera matrix per frame (what render_camera_key reads)."""
    F_ = cam_mw.shape[0]
    cam = {str(f + 1): np.vstack([cam_mw[f].reshape(3, 4), [0, 0, 0, 1]]).tolist() for f in range(F_)}
    json.dump(dict(camera=cam), open(os.path.join(DD, 'wd-%s.json' % label), 'w'))


def clear_wd():
    for lab in ('gen', 'fix1'):
        q = os.path.join(DD, 'wd-%s.json' % lab)
        if os.path.exists(q):
            os.remove(q)


def decoy_camera(g, scene_is='real'):
    """GEN as built: the linked set's static camera keeps the bare name, the shot camera becomes '#2'."""
    real = g['mw'][:, ix(g, CAM)].copy()
    g['keys'][ix(g, CAM)] = CAM + '#2'; g['types'][CAM + '#2'] = 'CAMERA'
    add(g, CAM, 'CAMERA'); g['mw'][:, ix(g, CAM)] = real[0]   # static at the opening pose
    write_wd(real if scene_is == 'real' else g['mw'][:, ix(g, CAM)])


ref = base(); write(ref, 'fix1'); clear_wd()


def gen_intended():
    g = base()
    for k in sets['sign']:   # sign holds its f1100 state from f1123 (FIX1 dump: shrunk/absent at 1356)
        if k in g['keys']:
            i = ix(g, k); g['mw'][1122:, i] = g['mw'][1099, i]; g['pres'][1122:, i] = g['pres'][1099, i]
    drop(g, sets['dash_old'])
    for k in sets['dash_new']:
        add(g, k, 'MESH')
    sc = np.linalg.norm(g['mw'].reshape(F, -1, 3, 4)[:, :, :, :3], axis=2).max(2)
    tiny = sc < C.ABSENT_SCALE           # 1e-4 scale in FIX1 -> hide_render at full scale in GEN
    g['pres'][tiny] = 0
    m = g['mw'].reshape(F, -1, 3, 4); m[:, :, :, :3][tiny] = np.eye(3, dtype=np.float32)
    g['mw'] = m.reshape(F, -1, 12)
    shift_pencil(g, DRAW, 2e-4)               # pencil rig residual: whole rigid pencil, inside the drawing span only
    g['mw'][:, ix(g, CAM), 3] += 2e-5        # camera rig residual
    add(g, 'DICT | controls', 'EMPTY'); add(g, 'Instance | B007 | On the back bench', 'EMPTY')
    return g


cases = []
# REFERENCE: FIX1 vs FIX1 must give 0 differences (fix checks off: the reference has none of the fixes)
write(ref, 'gen'); o = C.compare(DD, 'gen', 'fix1', sets, require_fixes=False)
cases.append(('REFERENCE fix1 vs fix1: 0 differences', o['verdict'] == 'PASS' and not o['mapped'] and o['n_unmapped'] == 0
              and o['camera']['worst_px'] == 0, dict(mapped=o['mapped'], unmapped=o['n_unmapped'], camera=o['camera'])))
o = C.compare(DD, 'gen', 'fix1', sets)
cases.append(('KNOWN-BAD fix1 posing as GEN (sign still shrinks at 1123, old dashes) FAILs', o['verdict'] == 'FAIL' and
              {f.get('fix') for f in o['fails'] if f['kind'] == 'required fix missing'} == {'U1-ARC-SIGN', 'U1-CARD-DASH'},
              [f for f in o['fails'] if f['kind'] == 'required fix missing']))
g = gen_intended(); write(g, 'gen'); out = C.compare(DD, 'gen', 'fix1', sets)
n_tiny = int((~(np.asarray(ref['pres']) == 0) & (np.linalg.norm(ref['mw'].reshape(F, -1, 3, 4)[:, :, :, :3], axis=2).max(2) < C.ABSENT_SCALE)).sum())
cases.append(('intended changes only', out['verdict'] == 'PASS', dict(mapped={k: v['count'] for k, v in out['mapped'].items()},
              fails=out['fails'][:5], camera=out['camera'], absence_object_frames=n_tiny)))
need = {'U1-ARC-SIGN', 'U1-CARD-DASH', 'U1-PENCIL-PATH', 'U1-CAM-RIG'}
cases.append(('every intended fix is exercised', need <= set(out['mapped']), sorted(out['mapped'])))


def neg(name, mutate, kind):
    g = gen_intended(); mutate(g); write(g, 'gen')
    o = C.compare(DD, 'gen', 'fix1', sets)
    hit = [f for f in o['fails'] if kind in json.dumps(f)]
    cases.append(('NEG ' + name, o['verdict'] == 'FAIL' and bool(hit), (hit or o['fails'])[:2]))


set_obj = [k for k in KEYS if TYPES[k] == 'MESH' and k not in sets['sign'] | sets['pencil'] | sets['dash_old']
           and (ref['pres'][:, ix(ref, k)] == 1).all() and np.abs(ref['mw'][:, ix(ref, k), [0, 5, 10]]).min() > 1e-2][0]
vis_obj = [k for k in KEYS if TYPES[k] == 'MESH' and k not in sets['sign'] | sets['pencil'] | sets['dash_old']
           and ref['pres'][500, ix(ref, k)] == 1 and np.abs(ref['mw'][500, ix(ref, k), [0, 5, 10]]).min() > 1e-2][0]
neg('set object moved 1e-3 u', lambda g: g['mw'].__setitem__((slice(None), ix(g, set_obj), 3), g['mw'][:, ix(g, set_obj), 3] + 1e-3), 'matrix')
neg('visible object hidden f400-420', lambda g: g['pres'].__setitem__((slice(399, 420), ix(g, vis_obj)), 0), 'presence')
neg('sign moved outside its window (f1106, while shown)', lambda g: g['mw'].__setitem__((slice(1105, 1106), ix(g, 'B007 | LANGUAGE MODELS'), 7), 9.0), 'B007')
neg('pencil off beyond 0.15 px while drawing', lambda g: shift_pencil(g, DRAW, 0.05), 'Barrel')
neg('pencil part not rigid with the pencil (Barrel alone, 2e-4 u)', lambda g: shift_pencil(g, DRAW, 2e-4, ['Barrel']), 'Barrel')
neg('pencil residual outside the drawing span (f700, tol 0.001 px)', lambda g: shift_pencil(g, slice(699, 700), 2e-4), 'Barrel')
neg('camera off by > 0.05 px', lambda g: g['mw'].__setitem__((slice(None), ix(g, CAM), 3), g['mw'][:, ix(g, CAM), 3] + 0.01), 'camera')
neg('look value differs', lambda g: g['ch'].__setitem__((slice(700, 710), 5), 9.0), 'look|')
neg('colour differs', lambda g: g['col'].__setitem__((slice(10, 12), ix(g, vis_obj), 3), 0.5), 'colour')
neg('rendered FIX1 object missing in GEN', lambda g: drop(g, {vis_obj}), 'presence')
neg('extra rendered object in GEN', lambda g: add(g, 'Stray | duplicate', 'MESH'), 'Stray')
def shrink_sign(g):
    i = ix(g, 'B007 | LANGUAGE MODELS'); m = g['mw'][1122:, i].reshape(-1, 3, 4); m[:, :, :3] *= 1e-4
    g['mw'][1122:, i] = m.reshape(-1, 12)
neg('sign shrinks at f1123 (old behaviour) in GEN', shrink_sign, 'U1-ARC-SIGN')
neg('old dash object still rendered in GEN', lambda g: add(g, sorted(sets['dash_old'])[0], 'MESH'), 'U1-CARD-DASH')
neg('not_evaluated non-empty', lambda g: g['head'].__setitem__('not_evaluated', ['X']), 'not evaluated')
neg('eval_mode missing', lambda g: g['head'].pop('eval_mode'), 'provenance')
neg('late key', lambda g: g['head'].__setitem__('late_keys', {'Y': 5}), 'late key')
A1 = sorted(sets['dash_new'])[0]
neg('stroke mesh component late at the wrong frame', lambda g: g['head'].__setitem__('late_keys', {A1 + '#2': sets['dash_first'][A1] + 1}), 'late key')
neg('two same-name cameras and no world dump to tell scene.camera', lambda g: (decoy_camera(g), clear_wd()), 'render camera unresolved')
neg('the static set camera is scene.camera (camera did not move)', lambda g: decoy_camera(g, 'decoy'), 'camera')

# KNOWN-GOOD cases from the 01:30 session (U1-COMPARE-FAILS): must PASS
def good(name, mutate):
    g = gen_intended(); mutate(g); write(g, 'gen')
    o = C.compare(DD, 'gen', 'fix1', sets); clear_wd()
    cases.append(('GOOD ' + name, o['verdict'] == 'PASS', o['fails'][:3] or {k: v['count'] for k, v in o['mapped'].items()}))
good('GEN links the set camera under the same name; shot camera = scene.camera', lambda g: decoy_camera(g))
good('stroke mesh component first seen at the stroke first drawn frame', lambda g: g['head'].__setitem__(
    'late_keys', {k + '#2': sets['dash_first'][k] for k in sets['dash_new']}))
good('pencil residual 2e-4 u while drawing (rigid)', lambda g: None)
neg('unreadable channel', lambda g: g['head'].__setitem__('unreadable', {'look|x': 'KeyError'}), 'unreadable')
neg('source changed during session', lambda g: g['head'].__setitem__('sha256_after', 'y'), 'source changed')

ok = all(c[1] for c in cases)
rep = dict(job='U1-GEN-EVALDUMP selftest', result='PASS' if ok else 'FAIL', n=len(cases), passed=sum(c[1] for c in cases),
           cases=[dict(case=c[0], ok=c[1], detail=c[2]) for c in cases], set_obj=set_obj, vis_obj=vis_obj)
json.dump(rep, open(C.P('unit1-build', 'proof', 'compare-gen-selftest.json'), 'w'), indent=1, default=str)
for c in cases:
    print('PASS' if c[1] else 'FAIL', c[0], json.dumps(c[2], default=str)[:300])
print('SELFTEST', rep['result'], '%d/%d' % (rep['passed'], rep['n']))
sys.exit(0 if ok else 1)
