# REV-U2-COMPARE-3 reviewer probe: dissolve hold anchoring + fades.json refusal,
# on the REAL dump with the INSTALLED compare_gen_fix1.py.
import importlib.util, json, os, shutil, sys, copy, tempfile, numpy as np
U = os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-build')
D = os.path.join(U, 'dump')
here = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location('cmp', os.path.join(U, 'compare_gen_fix1.py'))
m = importlib.util.module_from_spec(s); s.loader.exec_module(m)

pd = os.path.join(here, 'probe-dump'); shutil.rmtree(pd, ignore_errors=True); os.makedirs(pd)
for f in os.listdir(D):
    if f.startswith(('fix1.', 'gen.')) and f != 'gen.ch.f32':
        os.symlink(os.path.join(D, f), os.path.join(pd, f))
h = json.load(open(os.path.join(D, 'gen.json'))); ch = h['channels']; F = h['n_frames']
base = np.fromfile(os.path.join(D, 'gen.ch.f32'), np.float32).reshape(F, len(ch))
fg = json.load(open(os.path.join(U, 'spec', 'fades.json')))['groups'][0]
col = lambda o: ch.index('look|obj-prop|%s|["sz_fade"]|0' % o)
cc = col(fg['control']); mc = [col(x) for x in fg['members']]
sets0 = m.intended_sets()
res = []

def run(tag, edit=None, sets=None, expect='FAIL'):
    a = base.copy()
    if edit: edit(a)
    a.astype(np.float32).tofile(os.path.join(pd, 'gen.ch.f32'))
    r = m.compare(pd, 'gen', 'fix1', sets=sets or sets0)
    sz = [x for x in r['fails'] if x.get('kind') in ('sz_fade', 'dissolve declaration')]
    ok = r['verdict'] == expect
    res.append(ok)
    print('%-4s %-48s verdict=%s n_fails=%d sz/decl=%d %s' % ('OK' if ok else 'HOLE', tag, r['verdict'], r['n_fails'], len(sz),
          (sz[0].get('detail') or sz[0].get('why'))[:110] if sz else ''), flush=True)

def setv(rows, val, cols):
    def e(a):
        for c in cols: a[rows, c] = val
    return e
allc = [cc] + mc
run('live', expect='PASS')
run('ctl+mem 0.999 f1452 (last before-hold frame)', setv(1451, 0.999, allc))
run('ctl+mem 0.001 f1469 (first after-hold frame)', setv(1468, 0.001, allc))
run('ctl+mem 0.5 f1 (first frame)', setv(0, 0.5, allc))
run('ctl+mem 0.5 f2748 (last frame)', setv(F - 1, 0.5, allc))
run('ctl+mem 0 f1-1452 (visible early)', setv(slice(0, 1452), 0.0, allc))
run('ctl+mem 1 f1469-end (never appears)', setv(slice(1468, F), 1.0, allc))
run('ctl+mem 1.00002 f1000 (within tol 1e-5? 2e-5)', setv(999, 1.00002, allc))
run('ctl+mem inf f2000', setv(1999, np.inf, allc))
run('ctl+mem 0.5 f1460 (in span)', setv(1459, 0.5, allc))
s_exit = dict(sets0); s_exit['fade_kind'] = 'exit'
run('sets fade_kind=exit on live', sets=s_exit)
s_none = dict(sets0); s_none.pop('fade_kind')
run('sets fade_kind missing', sets=s_none)
shutil.rmtree(pd)

# fades.json refusal through intended_sets on a copied spec dir
spec = os.path.join(U, 'spec')
fj = json.load(open(os.path.join(spec, 'fades.json')))
def refuse(tag, mutate, expect_raise=True):
    td = tempfile.mkdtemp(dir=here)
    for f in os.listdir(spec):
        p = os.path.join(spec, f)
        if os.path.isfile(p) and f != 'fades.json': os.symlink(p, os.path.join(td, f))
    d = copy.deepcopy(fj); d = mutate(d)
    if d is not None:
        with open(os.path.join(td, 'fades.json'), 'w') as fh:
            fh.write(d if isinstance(d, str) else json.dumps(d))
    try:
        st = m.intended_sets(td); out = 'ACCEPTED kind=%r frames=%r' % (st.get('fade_kind'), st.get('fade_frames'))
        raised = False
    except Exception as exc:
        out = '%s: %s' % (type(exc).__name__, str(exc)[:110]); raised = True
    ok = raised == expect_raise; res.append(ok)
    print('%-4s %-48s %s' % ('OK' if ok else 'HOLE', tag, out), flush=True)
    shutil.rmtree(td)
def g(fn):
    def mu(d): fn(d['groups'][0]); return d
    return mu
refuse('baseline copy', lambda d: d, expect_raise=False)
refuse('file missing', lambda d: None)
refuse('not json', lambda d: '{bad')
refuse('kind missing', g(lambda x: x.pop('kind')))
refuse('kind ENTER', g(lambda x: x.__setitem__('kind', 'ENTER')))
refuse('kind None', g(lambda x: x.__setitem__('kind', None)))
refuse('kind list', g(lambda x: x.__setitem__('kind', ['enter'])))
refuse('first float 1453.0', g(lambda x: x.__setitem__('first', 1453.0)))
refuse('first True', g(lambda x: x.__setitem__('first', True)))
refuse('last<first', g(lambda x: x.__setitem__('last', 1400)))
refuse('last past end 9999', g(lambda x: x.__setitem__('last', 9999)))
refuse('first missing', g(lambda x: x.pop('first')))
refuse('control missing', g(lambda x: x.pop('control')))
refuse('members empty', g(lambda x: x.__setitem__('members', [])))
refuse('members dup', g(lambda x: x['members'].append(x['members'][0])))
refuse('groups empty', lambda d: dict(d, groups=[]))
refuse('groups two', lambda d: dict(d, groups=d['groups'] * 2))
refuse('groups missing', lambda d: {k: v for k, v in d.items() if k != 'groups'})
refuse('top-level list', lambda d: [d])
print('ALL OK' if all(res) else 'HOLES FOUND', sum(res), '/', len(res))
