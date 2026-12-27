"""Reviewer plants: copy of v5 dump with Word|Rim|Glaze speedboat translation mutated; runs the real check (subprocess)."""
import json, os, shutil, subprocess, sys, numpy as np
P = os.path.expanduser('~/workspace/projects/section-zero-blender'); os.chdir(P)
R = 'work/rev-u4-ref-v5-diff-2'
h = json.load(open('unit4-build/dump-v5/v5.json')); sh = tuple(h['shapes']['mw.f32'])
src = np.memmap('unit4-build/dump-v5/v5.mw.f32', np.float32, 'r', shape=sh)
keys = [h['keys'].index(k) for k in ['Word | speedboat', 'Rim | speedboat', 'Glaze | speedboat']]
base = np.array(src[:, keys][:, :, [3, 7, 11]], float)   # (F,3keys,3)
w = base[:, 0]
print('v5 path length f13-60: %.4f u, chord %.4f u' % (np.linalg.norm(np.diff(w[12:60], axis=0), axis=1).sum(), np.linalg.norm(w[59] - w[12])))
d = np.zeros(sh[0]); fr = np.arange(sh[0]) + 1
dirn = (w[59] - w[12]) / np.linalg.norm(w[59] - w[12])
def offs(o):  # o: per-frame scalar offset along travel direction
    return o[:, None] * dirn[None, :]
plants = {}
o = np.zeros(sh[0]); o[fr >= 31] += 0.015; o[fr >= 32] += 0.015; plants['snap2f_0.03u_f31'] = (offs(o), 'fail?')
o = np.zeros(sh[0]); o[fr >= 31] += 0.03; o[fr >= 32] += 0.03; plants['snap2f_0.06u_f31'] = (offs(o), 'fail')
o = np.clip(fr - 13, 0, None) * 0.0005; o += np.clip(fr - 40, 0, None) * 0.018; plants['drift0.0005+jerk0.018_f40'] = (offs(o), 'fail?')
o = np.zeros(sh[0]); o[fr == 35] = 0.011; plants['1frame_pop_0.011u_f35'] = (offs(o), 'fail')
o = np.zeros(sh[0]); s = np.where((fr >= 14) & (fr <= 17), 0.019, 0.0); o = np.cumsum(s); plants['v3shape_third_amp_0.019x4'] = (offs(o), 'fail?')
o = np.zeros(sh[0]); o[fr >= 61] += 0.08; plants['snap_after_window_f61'] = (offs(o), 'outside window')
out = {}
for name, (off, want) in plants.items():
    dd = os.path.join(R, 'plant-' + name); os.makedirs(dd, exist_ok=True)
    shutil.copy('unit4-build/dump-v5/v5.json', dd + '/v5.json')
    m = np.array(src, np.float32)
    for k in keys:
        m[:, k, 3] += off[:, 0]; m[:, k, 7] += off[:, 1]; m[:, k, 11] += off[:, 2]
    m.tofile(dd + '/v5.mw.f32'); del m
    r = subprocess.run([sys.executable, 'work/u4-ref-v5-diff-2/refv5_2_check.py', '--dump', dd, '--label', 'v5'], capture_output=True, text=True)
    last = [l for l in r.stdout.splitlines() if l.startswith('Word |') or l.startswith('REFV5')]
    print('PLANT %-30s rc=%d want=%s | %s' % (name, r.returncode, want, ' | '.join(last)))
    os.remove(dd + '/v5.mw.f32')   # keep scratch small
