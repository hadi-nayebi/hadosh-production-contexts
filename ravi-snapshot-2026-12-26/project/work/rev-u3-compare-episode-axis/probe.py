#!/usr/bin/env python3
"""REV-U3-COMPARE-EPISODE-AXIS own plants, on throwaway C5 dump copies (real copies,
never hardlinks; live dumps untouched, kb/ removed at end).

Cases f3300-3309, speedboat shaft/head drawn:
  gen-axis-nan        GEN shaft basis X NaN            FAIL by name
  ref-axis-nan        v6 shaft basis Z NaN             FAIL by name
  gen-axis-zero       GEN shaft basis X zeroed         FAIL shaft_axis inf
  partial-turn        ref turned +23.4422, GEN +10     FAIL shaft_axis/head_axis
  both-wrong-together ref honest, GEN shaft+head +23.4422, base at turned end
                                                       FAIL shaft_axis/head_axis (base passes:
                                                       base_at_shaft_end vs GEN end opens no hole)
  base-at-story-end   ref+GEN turned, head base left at story-angle end
                                                       FAIL base_at_shaft_end
  axis-reversed       GEN shaft basis X negated        FAIL shaft_axis
  ref-shaft-missing   v6 header key renamed            FAIL by name, no crash-pass
"""
import json, math, os, shutil, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, 'unit3-build', 'dump-gen-c05')
KB = os.path.join(HERE, 'kb')
F0, F1 = 3300, 3309
DELTA = math.radians(-37.5577947095813 - (-61.0))


def load(label):
    h = json.load(open(os.path.join(SRC, label + '.json')))
    NF, NO = h['n_frames'], len(h['keys'])
    mw = np.fromfile(os.path.join(SRC, label + '.mw.f32'), dtype='<f4').reshape(NF, NO, 3, 4).copy()
    return h, mw


def setup():
    shutil.rmtree(KB, ignore_errors=True)
    os.makedirs(KB)
    gh, gmw = load('gen')
    rh, rmw = load('v6')
    lo, hi = gh['frames'][0] - rh['frames'][0], gh['frames'][1] - rh['frames'][0] + 1
    rh = dict(rh, frames=list(gh['frames']), n_frames=gh['n_frames'])
    rmw = rmw[lo:hi].copy()
    for label, h in (('gen', gh), ('v6', rh)):
        json.dump(h, open(os.path.join(KB, label + '.json'), 'w'))
        for ext in ('col.f32', 'pres.u8'):
            src = os.path.join(SRC, label + '.' + ext)
            if not os.path.exists(src):
                continue
            if label == 'v6':
                NO = len(h['keys'])
                dt = '<f4' if ext.endswith('f32') else 'u1'
                per = os.path.getsize(src) // (4084 * NO * np.dtype(dt).itemsize)
                np.fromfile(src, dtype=dt).reshape(4084, NO, per)[lo:hi].tofile(
                    os.path.join(KB, label + '.' + ext))
            else:
                shutil.copyfile(src, os.path.join(KB, label + '.' + ext))
    # prove copies are not hardlinks to live files
    for ext in ('col.f32', 'pres.u8'):
        a, b = os.path.join(KB, 'gen.' + ext), os.path.join(SRC, 'gen.' + ext)
        if os.path.exists(a):
            assert os.stat(a).st_ino != os.stat(b).st_ino, ext
    return gh, gmw, rh, rmw


def main():
    gh, gmw0, rh, rmw0 = setup()
    gK = {k: i for i, k in enumerate(gh['keys'])}
    rK = {k: i for i, k in enumerate(rh['keys'])}
    g0 = gh['frames'][0]
    sl = slice(F0 - g0, F1 - g0 + 1)
    results = {}

    def Rz(deg):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])

    def turn(mw, idxs, R):
        for i in idxs:
            mw[sl, i, :, :3] = np.einsum('ij,fjk->fik', R, mw[sl, i, :, :3].astype(float)).astype('<f4')

    def seat_head(gmw):
        si, hi_ = gK['Shaft | speedboat'], gK['Arrowhead | speedboat']
        gmw[sl, hi_, :, 3] = (gmw[sl, si, :, 3].astype(float)
                               + gmw[sl, si, :, 0].astype(float)).astype('<f4')

    def run(tag):
        out = os.path.join(KB, 'proof.json')
        if os.path.exists(out):
            os.remove(out)
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'unit3-build', 'compare_gen_u3.py'),
                            KB, '--gen', 'gen', '--ref', 'v6', '--out', out],
                           capture_output=True, text=True)
        if os.path.exists(out):
            p = json.load(open(out))
            print(tag, 'rc', r.returncode, p['verdict'], 'fails', p['n_fails'],
                  p['fails'][0] if p['fails'] else '', flush=True)
            return r.returncode, p, r.stderr
        print(tag, 'rc', r.returncode, 'NO PROOF', r.stderr.strip().splitlines()[-1:] , flush=True)
        return r.returncode, None, r.stderr

    def case(tag, plant, header=None):
        gmw, rmw = gmw0.copy(), rmw0.copy()
        plant(gmw, rmw)
        gmw.tofile(os.path.join(KB, 'gen.mw.f32'))
        rmw.tofile(os.path.join(KB, 'v6.mw.f32'))
        if header:
            json.dump(header, open(os.path.join(KB, 'v6.json'), 'w'))
        results[tag] = run(tag)
        if header:
            json.dump(rh, open(os.path.join(KB, 'v6.json'), 'w'))

    si, hi_, ri = gK['Shaft | speedboat'], gK['Arrowhead | speedboat'], rK['Shaft | speedboat']
    case('gen-axis-nan', lambda g, r: g.__setitem__((sl, si, slice(None), 0), np.nan))
    case('ref-axis-nan', lambda g, r: r.__setitem__((sl, ri, slice(None), 2), np.nan))
    case('gen-axis-zero', lambda g, r: g.__setitem__((sl, si, slice(None), 0), 0.0))

    def partial(g, r):
        turn(r, [ri], Rz(math.degrees(DELTA)))
        turn(g, [si, hi_], Rz(10.0)); seat_head(g)
    case('partial-turn', partial)

    def both_wrong(g, r):
        turn(g, [si, hi_], Rz(math.degrees(DELTA))); seat_head(g)
    case('both-wrong-together', both_wrong)

    def base_story(g, r):
        turn(r, [ri], Rz(math.degrees(DELTA)))
        turn(g, [si, hi_], Rz(math.degrees(DELTA)))   # head origin not re-seated
    case('base-at-story-end', base_story)

    case('axis-reversed', lambda g, r: g.__setitem__((sl, si, slice(None), 0),
                                                      -g[sl, si, :, 0]))
    rh2 = json.loads(json.dumps(rh))
    rh2['keys'] = ['Shaft | speedboatX' if k == 'Shaft | speedboat' else k for k in rh['keys']]
    if 'types' in rh2 and 'Shaft | speedboat' in rh2['types']:
        rh2['types']['Shaft | speedboatX'] = rh2['types'].pop('Shaft | speedboat')
    case('ref-shaft-missing', lambda g, r: None, header=rh2)

    def text(tag):
        p = results[tag][1]
        return ' '.join(str(x) for x in p['fails']) if p else ''

    ok = True
    for tag, (rc, p, err) in results.items():
        good = p is not None and p['verdict'] == 'FAIL' and rc != 0
        print(tag, 'FAIL-by-name' if good else 'PROBLEM rc=%s proof=%s' % (rc, bool(p)))
        ok = ok and good
    for tag, name in (('gen-axis-zero', 'shaft_axis'), ('partial-turn', 'shaft_axis'),
                      ('partial-turn', 'head_axis'), ('both-wrong-together', 'shaft_axis'),
                      ('both-wrong-together', 'head_axis'),
                      ('base-at-story-end', 'base_at_shaft_end'),
                      ('axis-reversed', 'shaft_axis')):
        good = name in text(tag)
        print(tag, 'names', name, good)
        ok = ok and good
    print('ref-shaft-missing text:', text('ref-shaft-missing')[:300])
    shutil.rmtree(KB)
    print('own probe', 'ALL PASS' if ok else 'FAILURES ABOVE')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
