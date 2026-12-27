import json, os, shutil, subprocess, sys
import numpy as np
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
D = os.path.join(ROOT, 'work/rev-u3-gen-build')
gh = json.load(open(os.path.join(D, 'gen.json')))
NF, NO = gh['n_frames'], len(gh['keys'])
gk = {k: i for i, k in enumerate(gh['keys'])}

def restore():
    for f in ('gen.mw.f32', 'gen.col.f32', 'gen.pres.u8'):
        shutil.copy(os.path.join(D, f + '.orig'), os.path.join(D, f))

def run(tag):
    out = os.path.join(D, 'proof-%s.json' % tag)
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'unit3-build/compare_gen_u3.py'),
                        D, '--gen', 'gen', '--ref', 'v6', '--out', out],
                       capture_output=True, text=True)
    try:
        p = json.load(open(out)); v, n, fails = p['verdict'], p['n_fails'], p['fails'][:3]
    except Exception:
        v, n, fails = 'NO-PROOF', -1, r.stdout[-300:] + r.stderr[-300:]
    print('%-28s rc=%d %s n_fails=%s %s' % (tag, r.returncode, v, n, fails))
    return r.returncode, v

def mw():
    return np.memmap(os.path.join(D, 'gen.mw.f32'), dtype='<f4', mode='r+').reshape(NF, NO, 3, 4)
def col():
    return np.memmap(os.path.join(D, 'gen.col.f32'), dtype='<f4', mode='r+').reshape(NF, NO, 4)

restore(); run('honest')
# 1mm move, one frame, a drawn visible object (find one drawn at f400, not head/leader/sign)
restore(); m = mw(); m[399, gk['Ink | GALLEON'], 0, 3] += 0.001; m.flush(); del m; run('move-1mm')
# head q x1.2 at f460 (grow frame)
restore(); m = mw(); m[459, gk['Arrowhead | B023 EARLIER'], :3, 0] *= 1.2; m.flush(); del m; run('head-q-x1.2')
# head p x1.2 at f460
restore(); m = mw(); i = gk['Arrowhead | B023 EARLIER']; m[459, i, :3, 1] *= 1.2; m[459, i, :3, 2] *= 1.2; m.flush(); del m; run('head-p-x1.2')
# whole arrow shift 1cm at f500: rod + head
restore(); m = mw()
for n in ('Rod | B023 EARLIER', 'Arrowhead | B023 EARLIER'): m[499, gk[n], 0, 3] += 0.01
m.flush(); del m; run('arrow-shift-1cm')
# leader shift 1cm at f400
restore(); m = mw(); m[399, gk['Leader | galleon'], 0, 3] += 0.01; m.flush(); del m; run('leader-shift-1cm')
# NaN colour on drawn object
restore(); c = col(); c[399, gk['Ink | GALLEON'], 0] = np.nan; c.flush(); del c; run('nan-colour')
# NaN matrix element on drawn object
restore(); m = mw(); m[399, gk['Ink | GALLEON'], 0, 0] = np.nan; m.flush(); del m; run('nan-matrix')
# head sunk: move head+rod down 5mm at settled drawn frame 540
restore(); m = mw()
for n in ('Rod | B023 EARLIER', 'Arrowhead | B023 EARLIER'): m[539, gk[n], 2, 3] -= 0.005
m.flush(); del m; run('arrow-sunk-5mm')
restore()
