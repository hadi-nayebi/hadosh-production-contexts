"""U3-BEAD-ON-ARROW proof: bead rides the built speedboat shaft.

Reads a GEN dump dir (gen.* + v6.*) and prints, every frame of the
heading episode 3704-3849 and the sweep 3926-3938:
  - bead rim/core drawn (presence + world scale > 1e-3, compare rule)
  - perpendicular distance of bead rim centre from the GEN shaft axis
    (Shaft | speedboat origin + basis-X axis), and its distance along
  - the same along-distance in v6 (fraction of arrow length 0.709)
  - bead world basis norms GEN vs v6
Exit 0 only if: sweep frames bead drawn both sides, rim centre within
1e-3 of the GEN shaft axis on every episode+sweep frame, along-distance
matches v6 within 1e-3, basis norms match v6 within 1e-3 on sweep frames.
Usage: python3 work/u3-bead-on-arrow/bead_proof.py <dumpdir>
"""
import json, math, os, sys
import numpy as np

RIM = 'Shimmer bead | speedboat | rim'
CORE = 'Shimmer bead | speedboat | core'
SHAFT = 'Shaft | speedboat'
LEN = 0.709000003


def load(dd, label):
    h = json.load(open(os.path.join(dd, label + '.json')))
    nf, no = h['n_frames'], len(h['keys'])
    mw = np.fromfile(os.path.join(dd, label + '.mw.f32'), dtype='<f4').reshape(nf, no, 3, 4).astype(float)
    pres = np.fromfile(os.path.join(dd, label + '.pres.u8'), dtype='u1').reshape(nf, no)
    return h, {k: i for i, k in enumerate(h['keys'])}, mw, pres


def drawn(h, keys, mw, pres, f, name):
    i = keys[name]; fi = f - h['frames'][0]
    sc = np.linalg.norm(mw[fi, i, :, :3], axis=0).max()
    return bool(pres[fi, i] == 1 and sc > 1e-3)


def main():
    dd = sys.argv[1]
    gh, gk, gmw, gpres = load(dd, 'gen')
    rh, rk, rmw, rpres = load(dd, 'v6')
    fails = []
    worst = {'axis_dist': 0.0, 'along_err': 0.0, 'basis_err': 0.0}
    for f in list(range(3704, 3850)) + list(range(3926, 3939)):
        gi, ri = f - gh['frames'][0], f - rh['frames'][0]
        S = gmw[gi, gk[SHAFT]]; tail = S[:, 3]; axis = S[:, 0] / np.linalg.norm(S[:, 0])
        B = gmw[gi, gk[RIM]]; pos = B[:, 3]
        along = float(np.dot(pos - tail, axis))
        dist = float(np.linalg.norm((pos - tail) - axis * along))
        # v6 along-distance from its hub (Vector origin) along its shaft axis (basis Z)
        VS = rmw[ri, rk[SHAFT]]; vaxis = VS[:, 2] / np.linalg.norm(VS[:, 2])
        hub = np.array([0.1, -0.58, 0.124])
        valong = float(np.dot(rmw[ri, rk[RIM]][:, 3] - hub, vaxis))
        worst['axis_dist'] = max(worst['axis_dist'], dist)
        worst['along_err'] = max(worst['along_err'], abs(along - valong))
        if dist > 1e-3:
            fails.append((f, 'rim off GEN shaft axis by %.6f' % dist))
        if abs(along - valong) > 1e-3:
            fails.append((f, 'along %.6f != v6 %.6f (fraction %.4f vs %.4f)'
                          % (along, valong, along / LEN, valong / LEN)))
        if 3926 <= f <= 3938:
            for name in (RIM, CORE):
                if not drawn(gh, gk, gmw, gpres, f, name):
                    fails.append((f, name + ' not drawn in GEN'))
                if not drawn(rh, rk, rmw, rpres, f, name):
                    fails.append((f, name + ' not drawn in v6 (proof premise broken)'))
                gb = np.linalg.norm(gmw[gi, gk[name], :, :3], axis=0)
                rb = np.linalg.norm(rmw[ri, rk[name], :, :3], axis=0)
                worst['basis_err'] = max(worst['basis_err'], float(np.abs(gb - rb).max()))
                if np.abs(gb - rb).max() > 1e-3:
                    fails.append((f, '%s basis norms GEN %s != v6 %s' % (name, gb, rb)))
    print('bead proof dump=%s frames episode 3704-3849 + sweep 3926-3938 worst %s'
          % (dd, {k: round(v, 6) for k, v in worst.items()}))
    for f, why in fails[:20]:
        print(' FAIL', f, why)
    print('BEAD', 'PASS' if not fails else 'FAIL %d' % len(fails))
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
