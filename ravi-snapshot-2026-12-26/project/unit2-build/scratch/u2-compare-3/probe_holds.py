# U2-COMPARE-3 self-probe on the REAL dump: reviewer shape (control+members
# sz_fade=0.5 at f1000/f2000) and control-only, old code vs new code.
import importlib.util, json, os, shutil, sys, numpy as np
D = os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-build/dump')
here = os.path.dirname(os.path.abspath(__file__))
def load(name, path):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
old = load('old', os.path.join(here, 'compare_gen_fix1.orig.py'))
new = load('new', os.path.join(here, 'work.py'))
pd = os.path.join(here, 'probe-dump'); shutil.rmtree(pd, ignore_errors=True); os.makedirs(pd)
for f in os.listdir(D):
    if f.startswith(('fix1.', 'gen.')) and f != 'gen.ch.f32':
        os.symlink(os.path.join(D, f), os.path.join(pd, f))
h = json.load(open(os.path.join(D, 'gen.json'))); ch = h['channels']; F = h['n_frames']
base = np.fromfile(os.path.join(D, 'gen.ch.f32'), np.float32).reshape(F, len(ch))
fg = json.load(open(os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-build/spec/fades.json')))['groups'][0]
col = lambda o: ch.index('look|obj-prop|%s|["sz_fade"]|0' % o)
cc = col(fg['control']); mc = [col(m) for m in fg['members']]
print('live control sz_fade f1..1452 unique', np.unique(base[:1452, cc]), 'f1469.. unique', np.unique(base[1468:, cc]))
out = {}
for tag, cols, fr in (('control+members 0.5 f1000', [cc] + mc, 999), ('control+members 0.5 f2000', [cc] + mc, 1999),
                      ('control-only 0.5 f2000', [cc], 1999), ('none (live)', [], None)):
    a = base.copy()
    for k in cols: a[fr, k] = 0.5
    a.astype(np.float32).tofile(os.path.join(pd, 'gen.ch.f32'))
    for lab, m in (('old', old), ('new', new)):
        r = m.compare(pd, 'gen', 'fix1')
        out[(tag, lab)] = (r['verdict'], r['n_fails'], [x['why'] for x in r['fails'] if x.get('kind') == 'sz_fade'][:1])
        print(tag, lab, out[(tag, lab)])
shutil.rmtree(pd)
