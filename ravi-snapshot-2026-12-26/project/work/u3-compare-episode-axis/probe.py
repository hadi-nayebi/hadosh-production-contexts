#!/usr/bin/env python3
"""U3-COMPARE-EPISODE-AXIS known-bads, end to end on throwaway dump copies.

No GEN dump covers the speedboat heading episode yet (v6 f3706-3847, axis -61.0 -> -37.6 deg,
deviation max 0.3079), so the episode shape is planted into copies of the C5 GEN dump
(frames 2919-3491, speedboat shaft/head drawn every frame) and a sliced copy of the v6 dump:
rotate ref Shaft|speedboat, GEN Shaft|speedboat and GEN Arrowhead|speedboat bases about world Z
by the episode's peak turn (+23.4422 deg, story -61.0 to v6 f3800 -37.5578) on f3300-3309, head
origin moved to tail + turned axis * drawn. Norms/presence/colour untouched, so only the axis
judgments can change verdict.

  honest            no plant                                   PASS both
  episode-correct   ref+GEN turned together                    before FAIL (story-angle judge),
                                                                 after PASS
  frozen            ref turned, GEN left at story angle        before PASS (the defect),
                                                                 after FAIL shaft_axis/head_axis by
                                                                 name (base sits on its own frozen
                                                                 shaft end, so base passes there)
  detached-head     GEN head origin +0.05 along axis           FAIL base_at_shaft_end both
  ref-axis-zero     ref shaft basis Z zeroed f3300-3309        after FAIL by name, never crash/PASS

Usage: python3 work/u3-compare-episode-axis/probe.py before|after   (from PROJ, under cpulock)
Live dumps untouched; kb/ copies are this job's own and removed at the end.
"""
import json, math, os, shutil, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, 'unit3-build', 'dump-gen-c05')
KB = os.path.join(HERE, 'kb')
F0, F1 = 3300, 3309                      # planted episode frames (settled, drawn)
DELTA = math.radians(-37.5577947095813 - (-61.0))   # v6 f3800 axis minus story angle
MODE = sys.argv[1] if len(sys.argv) > 1 else 'after'
assert MODE in ('before', 'after'), MODE


def load(label, src):
    h = json.load(open(os.path.join(src, label + '.json')))
    NF, NO = h['n_frames'], len(h['keys'])
    mw = np.fromfile(os.path.join(src, label + '.mw.f32'), dtype='<f4').reshape(NF, NO, 3, 4).copy()
    return h, mw


def setup():
    shutil.rmtree(KB, ignore_errors=True)
    os.makedirs(KB)
    gh, gmw = load('gen', SRC)
    rh, rmw = load('v6', SRC)
    # slice the ref copy to the GEN range so the throwaway stays small
    lo, hi = gh['frames'][0] - rh['frames'][0], gh['frames'][1] - rh['frames'][0] + 1
    rh = dict(rh, frames=list(gh['frames']), n_frames=gh['n_frames'])
    rmw = rmw[lo:hi].copy()
    for label, h in (('gen', gh), ('v6', rh)):
        json.dump(h, open(os.path.join(KB, label + '.json'), 'w'))
        for ext in ('col.f32', 'pres.u8'):   # compare reads mw/col/pres only
            src = os.path.join(SRC, label + '.' + ext)
            if not os.path.exists(src):
                continue
            if label == 'v6':
                NO = len(h['keys'])
                dt = '<f4' if ext.endswith('f32') else 'u1'
                per = os.path.getsize(src) // (4084 * NO * np.dtype(dt).itemsize)
                a = np.fromfile(src, dtype=dt).reshape(4084, NO, per)[lo:hi]
                a.tofile(os.path.join(KB, label + '.' + ext))
            else:
                shutil.copyfile(src, os.path.join(KB, label + '.' + ext))
    return gh, gmw, rh, rmw


def write(gmw, rmw):
    gmw.tofile(os.path.join(KB, 'gen.mw.f32'))
    rmw.tofile(os.path.join(KB, 'v6.mw.f32'))


def run(tag):
    out = os.path.join(KB, 'proof.json')
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'unit3-build', 'compare_gen_u3.py'),
                        KB, '--gen', 'gen', '--ref', 'v6', '--out', out],
                       capture_output=True, text=True)
    p = json.load(open(out))
    kinds = sorted({x[2] + ':' + x[3].split(' ')[0] for x in p['fails']})
    print(tag, 'rc', r.returncode, p['verdict'], 'fails', p['n_fails'], kinds[:6],
          p['fails'][0] if p['fails'] else '', flush=True)
    return r.returncode, p


def main():
    gh, gmw0, rh, rmw0 = setup()
    gK = {k: i for i, k in enumerate(gh['keys'])}
    rK = {k: i for i, k in enumerate(rh['keys'])}
    g0 = gh['frames'][0]
    sl = slice(F0 - g0, F1 - g0 + 1)
    c, s = math.cos(DELTA), math.sin(DELTA)
    Rz = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
    results = {}

    def case(tag, plant):
        gmw, rmw = gmw0.copy(), rmw0.copy()
        plant(gmw, rmw)
        write(gmw, rmw)
        results[tag] = run(tag)

    def turn_ref(rmw):
        i = rK['Shaft | speedboat']
        rmw[sl, i, :, :3] = np.einsum('ij,fjk->fik', Rz, rmw[sl, i, :, :3].astype(float)).astype('<f4')

    def turn_gen(gmw):
        si, hi_ = gK['Shaft | speedboat'], gK['Arrowhead | speedboat']
        for i in (si, hi_):
            gmw[sl, i, :, :3] = np.einsum('ij,fjk->fik', Rz, gmw[sl, i, :, :3].astype(float)).astype('<f4')
        drawn = np.linalg.norm(gmw[sl, si, :, 0].astype(float), axis=1)
        axis = gmw[sl, si, :, 0].astype(float) / drawn[:, None]
        gmw[sl, hi_, :, 3] = (gmw[sl, si, :, 3].astype(float) + axis * drawn[:, None]).astype('<f4')

    case('honest', lambda g, r: None)
    case('episode-correct', lambda g, r: (turn_ref(r), turn_gen(g)))
    case('frozen', lambda g, r: turn_ref(r))

    def detach(gmw, rmw):
        hi_ = gK['Arrowhead | speedboat']
        ax = gmw[sl, hi_, :, 0].astype(float)
        ax = ax / np.linalg.norm(ax, axis=1)[:, None]
        gmw[sl, hi_, :, 3] = (gmw[sl, hi_, :, 3].astype(float) + 0.05 * ax).astype('<f4')
    case('detached-head', detach)

    def zero_ref(rmw):
        rmw[sl, rK['Shaft | speedboat'], :, 2] = 0
    case('ref-axis-zero', lambda g, r: zero_ref(r))

    def fails_text(tag):
        return ' '.join(str(x) for x in results[tag][1]['fails'])

    assert results['honest'][1]['verdict'] == 'PASS', results['honest'][1]['fails'][:3]
    assert results['detached-head'][1]['verdict'] == 'FAIL'
    assert 'base_at_shaft_end' in fails_text('detached-head')
    if MODE == 'before':
        # the defect, both ways: correct episode FAILs, frozen heading PASSes
        assert results['episode-correct'][1]['verdict'] == 'FAIL'
        assert 'shaft_axis' in fails_text('episode-correct')
        assert results['frozen'][1]['verdict'] == 'PASS', results['frozen'][1]['fails'][:3]
    else:
        assert results['episode-correct'][1]['verdict'] == 'PASS', \
            results['episode-correct'][1]['fails'][:3]
        assert results['frozen'][1]['verdict'] == 'FAIL'
        for name in ('shaft_axis', 'head_axis'):
            assert name in fails_text('frozen'), name
        assert results['ref-axis-zero'][1]['verdict'] == 'FAIL'
        assert 'shaft_axis' in fails_text('ref-axis-zero')
    shutil.rmtree(KB)
    print('probe', MODE, 'ALL PASS')


if __name__ == '__main__':
    main()
