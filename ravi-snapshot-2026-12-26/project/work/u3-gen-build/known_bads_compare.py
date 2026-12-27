#!/usr/bin/env python3
"""Known-bad plants for compare_gen_u3.py on a throwaway copy of the GEN dump.
Each plant must FAIL by name; the unplanted copy must PASS. Live dump untouched."""
import json, os, shutil, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'unit3-build', 'dump-gen')
DST = os.path.join(ROOT, 'work', 'u3-gen-build', 'cmp', 'kb-dump')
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
orig = np.fromfile(os.path.join(SRC, 'gen.mw.f32'), dtype='<f4').reshape(NF, NO, 3, 4)

def run(tag):
    out = os.path.join(DST, 'proof.json')
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'unit3-build', 'compare_gen_u3.py'),
                        DST, '--gen', 'gen', '--ref', 'v6', '--out', out],
                       capture_output=True, text=True)
    p = json.load(open(out))
    print(tag, 'rc', r.returncode, p['verdict'], 'fails', p['n_fails'],
          p['fails'][0] if p['fails'] else '')
    return r.returncode, p

def plant(tag, fn):
    mw = orig.copy()
    fn(mw)
    mw.tofile(os.path.join(DST, 'gen.mw.f32'))
    rc, p = run(tag)
    assert rc == 1 and p['verdict'] == 'FAIL' and p['n_fails'] > 0, tag
    return p

# honest copy passes
orig.tofile(os.path.join(DST, 'gen.mw.f32'))
rc, p = run('honest')
assert rc == 0 and p['verdict'] == 'PASS' and p['n_fails'] == 0

# 1 mm, one frame, on a visible matrix-judged object (sensitivity)
plant('visible-child-1mm-f400', lambda mw: mw.__setitem__((399, K['Ink | GALLEON'], 0, 3),
      mw[399, K['Ink | GALLEON'], 0, 3] + 0.001))
# head axial draw-on scale wrong on a grow frame
plant('head-q-x1.2-f460', lambda mw: mw.__setitem__((459, K['Arrowhead | B023 EARLIER'], slice(0, 3), 0),
      mw[459, K['Arrowhead | B023 EARLIER'], :3, 0] * 1.2))
# head cross-section pop wrong on a grow frame
def cross(mw):
    mw[459, K['Arrowhead | B023 EARLIER'], :3, 1] *= 1.2
    mw[459, K['Arrowhead | B023 EARLIER'], :3, 2] *= 1.2
plant('head-p-x1.2-f460', cross)
# whole history arrow (rod + head) shifted 1 cm: absolute placement must catch it
def shift(mw):
    for n in ('Rod | B023 EARLIER', 'Arrowhead | B023 EARLIER'):
        mw[499, K[n], 0, 3] += 0.01
plant('whole-arrow-shift-1cm-f500', shift)
# leader end moved 1 cm
plant('leader-shift-1cm-f400', lambda mw: mw.__setitem__((399, K['Leader | galleon'], 0, 3),
      mw[399, K['Leader | galleon'], 0, 3] + 0.01))
print('ALL KNOWN-BADS CAUGHT')
