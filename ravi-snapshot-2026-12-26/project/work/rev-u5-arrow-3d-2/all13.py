"""REV-U5-ARROW-3D-2: all 13 boats from the kit planner (the same functions the Blender build keys from;
Blender matched them within 5e-5 on 4 boats in blender_continuity_NEW.log) vs the v7 dump, GEN 1-3380."""
import json, math, sys, numpy as np
sys.path.insert(0, 'kit'); import arrow_layer as AL, timing
plan = AL.plan_layer('unit5-build/spec')
DD = 'unit5-build/dump/'
ev = json.load(open(DD + 'v7.json')); K = ev['keys']; NK = len(K); kidx = {n: i for i, n in enumerate(K)}; F1 = 3236
mw = np.memmap(DD + 'v7.mw.f32', np.float32, 'r', shape=(F1, NK, 3, 4))
col = np.memmap(DD + 'v7.col.f32', np.float32, 'r', shape=(F1, NK, 4)); pres = np.memmap(DD + 'v7.pres.u8', np.uint8, 'r', shape=(F1, NK))
rt = json.load(open('work/u5-gen-inputs/retime.json')); W = timing.remap_fn([tuple(e) for e in rt['edits']])
G2V = np.zeros(3381, int)
for f in range(1, F1 + 1): G2V[W(f)] = f
for g in range(1, 3381):
    if G2V[g] == 0: G2V[g] = G2V[g - 1]
GV = G2V[1:] - 1
worst = dict(step=0, ratio=0, vratio=0, timing=0)
for p in plan['arrows']:
    b = p['id']; drawn = lambda f: any(a <= f <= c for a, c in p['drawn_runs'])
    T = np.array([AL.tail_at(p, f) if hasattr(AL, 'tail_at') else AL.hub_at(p, f)[1] for f in range(1, 3381)], float)
    H = [AL.hub_at(p, f)[0] for f in range(1, 3381)]
    P = np.array([AL.tip_at(p, f) for f in range(1, 3381)], float)
    L = np.linalg.norm(P - T, axis=1); D = np.array([drawn(f) for f in range(1, 3381)])
    ok = D[1:] & D[:-1]
    st = np.linalg.norm(np.diff(T, axis=0), axis=1); st[~ok] = 0
    r = np.abs(L[1:] / np.maximum(L[:-1], 1e-9) - 1); r[~ok] = 0
    # hub after slide
    after_local = [f for f in range(1042, 3381) if 'local' in str(H[f - 1])]
    # v7 reference for this boat
    s, h = kidx['Shaft | ' + b], kidx['Head | ' + b]
    M = np.array(mw[GV, s], float); wsc = np.linalg.norm(M[:, :, :3], axis=1).max(axis=1)
    vis = (pres[GV, s] > 0) & (wsc > 1e-3) & (col[GV, s, 3] > 0.01)
    vt = M[:, :, 3]; vL = np.linalg.norm(np.array(mw[GV, h, :, 3], float) - vt, axis=1)
    vr = np.abs(vL[1:] / np.maximum(vL[:-1], 1e-9) - 1); vr[~(vis[1:] & vis[:-1])] = 0
    # timing: fraction travelled O->end, built vs v7, frames 895..1042
    fr = range(895, 1043)
    bt = np.linalg.norm(T[894:1042] - T[894], axis=1); bt /= bt[-1]
    va = np.r_[0, np.cumsum(np.linalg.norm(np.diff(vt[894:1042], axis=0), axis=1))]; va /= va[-1]
    tdiff = float(np.abs(bt - va).max())
    print(b, 'maxstep %.5f f%d' % (st.max(), st.argmax() + 2), 'ratio %.4f f%d' % (r.max(), r.argmax() + 2),
          'v7ratio %.4f f%d' % (vr.max(), vr.argmax() + 2), 'local_after_1042 %d' % len(after_local),
          'timing_vs_v7(path frac, straight-line built) %.4f' % tdiff, 'drawn_in_slide %s' % all(D[895:1041]))
    worst['step'] = max(worst['step'], st.max()); worst['ratio'] = max(worst['ratio'], r.max() - vr.max())
    worst['timing'] = max(worst['timing'], tdiff)
print('WORST step %.5f, built-minus-v7 ratio %.4f, timing %.4f' % (worst['step'], worst['ratio'], worst['timing']))
