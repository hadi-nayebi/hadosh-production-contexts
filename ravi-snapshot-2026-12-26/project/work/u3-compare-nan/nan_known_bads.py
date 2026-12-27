#!/usr/bin/env python3
"""Planted-NaN known-bads for compare_gen_u3.py (REV-U3-GEN-BUILD must-fix).
One NaN per judge path on a throwaway copy of the GEN dump; each must FAIL by name,
the unplanted copy must PASS. Live dump untouched."""
import json, os, shutil, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'unit3-build', 'dump-gen')
DST = os.path.join(ROOT, 'work', 'u3-compare-nan', 'kb-dump')
os.makedirs(DST, exist_ok=True)
for fn in os.listdir(SRC):
    s, d = os.path.join(SRC, fn), os.path.join(DST, fn)
    if os.path.lexists(d):
        os.remove(d)
    if fn.startswith('gen.'):
        shutil.copyfile(s, d)
    else:
        os.symlink(s, d)

h = json.load(open(os.path.join(SRC, 'gen.json')))
NF, NO = h['n_frames'], len(h['keys'])
K = {k: i for i, k in enumerate(h['keys'])}
mw0 = np.fromfile(os.path.join(SRC, 'gen.mw.f32'), dtype='<f4').reshape(NF, NO, 3, 4)
col0 = np.fromfile(os.path.join(SRC, 'gen.col.f32'), dtype='<f4').reshape(NF, NO, 4)
NAN = np.float32('nan')

def run(tag):
    out = os.path.join(DST, 'proof.json')
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'unit3-build', 'compare_gen_u3.py'),
                        DST, '--gen', 'gen', '--ref', 'v6', '--out', out],
                       capture_output=True, text=True)
    p = json.load(open(out))
    print(tag, 'rc', r.returncode, p['verdict'], 'fails', p['n_fails'],
          p['fails'][0] if p['fails'] else '', flush=True)
    return r.returncode, p

def plant(tag, kind, mw_fn=None, col_fn=None):
    mw, col = mw0.copy(), col0.copy()
    if mw_fn: mw_fn(mw)
    if col_fn: col_fn(col)
    mw.tofile(os.path.join(DST, 'gen.mw.f32'))
    col.tofile(os.path.join(DST, 'gen.col.f32'))
    rc, p = run(tag)
    assert rc == 1 and p['verdict'] == 'FAIL', tag
    assert any(f[2] == kind for f in p['fails']), (tag, kind, p['fails'][:3])

mw0.tofile(os.path.join(DST, 'gen.mw.f32')); col0.tofile(os.path.join(DST, 'gen.col.f32'))
rc, p = run('honest')
assert rc == 0 and p['verdict'] == 'PASS' and p['n_fails'] == 0

# colour path: the reviewer's exact plant
plant('nan-colour-f400', 'colour',
      col_fn=lambda c: c.__setitem__((399, K['Ink | GALLEON'], 0), NAN))
# matrix path: NaN translation on a drawn matrix-judged object
plant('nan-matrix-f400', 'matrix',
      mw_fn=lambda m: m.__setitem__((399, K['Ink | GALLEON'], 0, 3), NAN))
# presence/drawn path: NaN basis scale must count as drawn and fail, not hide the object
plant('nan-scale-f400', 'matrix',
      mw_fn=lambda m: m.__setitem__((399, K['Ink | GALLEON'], 0, 0), NAN))
# head-geometry path: NaN head basis on a grow frame
plant('nan-head-f460', 'head-geometry',
      mw_fn=lambda m: m.__setitem__((459, K['Arrowhead | B023 EARLIER'], 0, 0), NAN))
# leader path: NaN leader origin
plant('nan-leader-f400', 'leader-ends',
      mw_fn=lambda m: m.__setitem__((399, K['Leader | galleon'], 0, 3), NAN))
# camera path: NaN camera position
cam = h.get('camera_key_exact') or h['camera_key']
plant('nan-camera-f400', 'camera-px',
      mw_fn=lambda m: m.__setitem__((399, K[cam], 0, 3), NAN))
print('ALL NAN KNOWN-BADS CAUGHT')
