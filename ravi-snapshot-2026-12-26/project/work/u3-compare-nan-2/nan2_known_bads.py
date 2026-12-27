#!/usr/bin/env python3
"""U3-COMPARE-NAN-FIX-2 known-bads (REV-U3-COMPARE-NAN-FIX must-fix).
Objects no error is computed for (presence-declared sign drawn in GEN, replaced_by replacements
judged by existence, the replaced v6 key) must still FAIL on NaN. Throwaway dump copies only;
live dumps untouched. Honest C1 and C2 copies must PASS 0 fails."""
import json, os, shutil, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
NAN = np.float32('nan')
DECL = json.load(open(os.path.join(ROOT, 'unit3-build', 'spec', 'intended-differences.json')))
REPLACED = {k: v for k, v in DECL['replaced_by'].items() if not k.startswith('_')}


def setup(chunk, src):
    dst = os.path.join(HERE, 'kb-' + chunk)
    os.makedirs(dst, exist_ok=True)
    for fn in os.listdir(src):
        s, d = os.path.join(src, fn), os.path.join(dst, fn)
        if os.path.lexists(d):
            os.remove(d)
        if fn.startswith('gen.') or fn == 'v6.col.f32':
            shutil.copyfile(s, d)
        else:
            os.symlink(s, d)
    return dst


def arrays(dst, label):
    h = json.load(open(os.path.join(dst, label + '.json')))
    NF, NO = h['n_frames'], len(h['keys'])
    mw = np.fromfile(os.path.join(dst, label + '.mw.f32'), dtype='<f4').reshape(NF, NO, 3, 4)
    col = np.fromfile(os.path.join(dst, label + '.col.f32'), dtype='<f4').reshape(NF, NO, 4)
    pres = np.fromfile(os.path.join(dst, label + '.pres.u8'), dtype='u1').reshape(NF, NO)
    return h, mw, col, pres


def drawn(mw, pres):
    sc = np.linalg.norm(mw[:, :, :3, :3].astype(float), axis=2).max(2)
    return (pres == 1) & (sc > 1e-3)


def run(dst, tag):
    out = os.path.join(dst, 'proof.json')
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'unit3-build', 'compare_gen_u3.py'),
                        dst, '--gen', 'gen', '--ref', 'v6', '--out', out], capture_output=True, text=True)
    p = json.load(open(out))
    print(tag, 'rc', r.returncode, p['verdict'], 'fails', p['n_fails'],
          p['fails'][0] if p['fails'] else '', flush=True)
    return r.returncode, p


def chunk_probes(chunk, src, plants):
    dst = setup(chunk, src)
    gh, gmw, gcol, gpres = arrays(dst, 'gen')
    rh, rmw, rcol, rpres = arrays(src, 'v6')
    gK = {k: i for i, k in enumerate(gh['keys'])}; rK = {k: i for i, k in enumerate(rh['keys'])}
    g0 = gh['frames'][0]; r0 = rh['frames'][0]; g1 = gh['frames'][1]
    gd, rd = drawn(gmw, gpres), drawn(rmw, rpres)
    rcol_live = np.fromfile(os.path.join(src, 'v6.col.f32'), dtype='<f4')

    def restore():
        gmw.tofile(os.path.join(dst, 'gen.mw.f32')); gcol.tofile(os.path.join(dst, 'gen.col.f32'))
        rcol_live.tofile(os.path.join(dst, 'v6.col.f32'))

    restore()
    rc, p = run(dst, chunk + ' honest')
    assert rc == 0 and p['verdict'] == 'PASS' and p['n_fails'] == 0, p['fails'][:3]
    assert p['judged'].get('finite', 0) > 0
    for tag, side, name, frame, where, expect in plants(gK, rK, gd, rd, g0, r0, g1):
        restore()
        if side == 'gen':
            fi = frame - g0
            if where == 'col':
                c = gcol.copy(); c[fi, gK[name], 0] = NAN; c.tofile(os.path.join(dst, 'gen.col.f32'))
            else:
                m = gmw.copy(); m[fi, gK[name], 1, 3] = NAN; m.tofile(os.path.join(dst, 'gen.mw.f32'))
        else:
            fi = frame - r0
            c = rcol.copy(); c[fi, rK[name], 0] = NAN; c.tofile(os.path.join(dst, 'v6.col.f32'))
        rc, p = run(dst, '%s %s' % (chunk, tag))
        if expect == 'PASS':
            assert rc == 0 and p['verdict'] == 'PASS', (tag, p['fails'][:3])
        else:
            assert rc == 1 and p['verdict'] == 'FAIL', tag
            hit = [f for f in p['fails'] if f[2] == expect and f[1] == name and f[0] == frame]
            assert hit, (tag, expect, p['fails'][:5])
    restore()


def first_drawn(K, d, name, f0, lo, hi, want=True):
    col = d[:, K[name]]
    for f in range(lo, hi + 1):
        if bool(col[f - f0]) == want:
            return f
    raise SystemExit('no %s frame for %r in %d-%d' % ('drawn' if want else 'hidden', name, lo, hi))


def replaced_pair(rK, rd, r0, lo, hi):
    for v6name, gens in REPLACED.items():
        if v6name in rK and rd[lo - r0:hi - r0 + 1, rK[v6name]].any():
            return v6name, gens
    raise SystemExit('no replaced v6 key drawn in range')


def c1_plants(gK, rK, gd, rd, g0, r0, g1):
    sign = 'Models | base'
    # the reviewer's exact plant: sign drawn in GEN, hidden in v6 (presence declared) at f400
    assert gd[400 - g0, gK[sign]] and not rd[400 - r0, rK[sign]], 'sign presence shape changed'
    yield 'sign-y-nan-f400', 'gen', sign, 400, 'mw', 'non-finite'
    yield 'sign-colour-nan-f400', 'gen', sign, 400, 'col', 'non-finite'
    rep = 'GridZ | spindle'
    f = first_drawn(gK, gd, rep, g0, 400, g1)
    yield 'replacement-y-nan', 'gen', rep, f, 'mw', 'non-finite'
    yield 'replacement-colour-nan', 'gen', rep, f, 'col', 'non-finite'
    v6name, _ = replaced_pair(rK, rd, r0, g0, g1)
    fr = first_drawn(rK, rd, v6name, r0, g0, g1)
    yield 'ref-replaced-key-colour-nan', 'ref', v6name, fr, 'col', 'non-finite'
    # earlier paths still fail by their own kind
    yield 'matrix-path-nan-f400', 'gen', 'Ink | GALLEON', 400, 'mw', 'matrix'
    yield 'colour-path-nan-f400', 'gen', 'Ink | GALLEON', 400, 'col', 'colour'
    # control: NaN colour on a frame where the object is not drawn is not in the picture
    fh = first_drawn(gK, gd, 'Ink | GALLEON', g0, g0, g1, want=False)
    yield 'hidden-frame-colour-nan (control)', 'gen', 'Ink | GALLEON', fh, 'col', 'PASS'


def c2_plants(gK, rK, gd, rd, g0, r0, g1):
    sign = 'Models | base'
    f = first_drawn(gK, gd, sign, g0, 843, 1300)
    yield 'sign-y-nan', 'gen', sign, f, 'mw', 'non-finite'
    rep = 'GridZ | spindle'
    f = first_drawn(gK, gd, rep, g0, 843, 1300)
    yield 'replacement-y-nan', 'gen', rep, f, 'mw', 'non-finite'


if __name__ == '__main__':
    chunk_probes('c01', os.path.join(ROOT, 'unit3-build', 'dump-gen'), c1_plants)
    chunk_probes('c02', os.path.join(ROOT, 'unit3-build', 'dump-gen-c02'), c2_plants)
    print('ALL KNOWN-BADS OK')
