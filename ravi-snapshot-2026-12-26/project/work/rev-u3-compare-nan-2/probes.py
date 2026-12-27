#!/usr/bin/env python3
"""REV-U3-COMPARE-NAN-FIX-2 reviewer's own plants. Real copies (never hardlinks) of the live
dumps; single-element writes through memmap, restored after each plant; live files never opened
for write."""
import json, os, shutil, subprocess, sys, math
import numpy as np
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, 'root', 'unit3-build', 'compare_gen_u3.py')  # pinned script + pinned inputs (live leaders.json edited 01:07 by U3-NO-ZAXIS-LEADER)
DECL = json.load(open(os.path.join(HERE, 'root', 'unit3-build/spec/intended-differences.json')))
REPL = {k: v for k, v in DECL['replaced_by'].items() if not k.startswith('_')}
BUILT = {k: v for k, v in DECL.get('built_names', {}).items() if not k.startswith('_')}
SIGN = next(e['objects'] for e in DECL['differences'] if e['id'] == 'workshop-sign-linked')
RENDERED = ('MESH', 'FONT', 'CURVE', 'LIGHT')

def setup(tag, src):
    dst = os.path.join(HERE, 'kb-' + tag)
    if os.path.exists(dst): shutil.rmtree(dst)
    os.makedirs(dst)
    for fn in os.listdir(src):
        shutil.copyfile(os.path.join(src, fn), os.path.join(dst, fn))   # real copies
        assert os.stat(os.path.join(dst, fn)).st_ino != os.stat(os.path.join(src, fn)).st_ino
    return dst

def mm(dst, label, kind):
    h = json.load(open(os.path.join(dst, label + '.json'))); NF, NO = h['n_frames'], len(h['keys'])
    shape = {'mw': (NF, NO, 3, 4), 'col': (NF, NO, 4)}[kind]
    return h, np.memmap(os.path.join(dst, '%s.%s.f32' % (label, kind)), dtype='<f4', mode='r+', shape=shape)

def drawn(dst, label):
    h = json.load(open(os.path.join(dst, label + '.json'))); NF, NO = h['n_frames'], len(h['keys'])
    mw = np.fromfile(os.path.join(dst, label + '.mw.f32'), dtype='<f4').reshape(NF, NO, 3, 4).astype(float)
    pres = np.fromfile(os.path.join(dst, label + '.pres.u8'), dtype='u1').reshape(NF, NO)
    sc = np.linalg.norm(mw[:, :, :3, :3], axis=2).max(2)
    return h, (pres == 1) & (sc > 1e-3)

def run(dst):
    out = os.path.join(dst, 'proof.json')
    r = subprocess.run([sys.executable, SCRIPT, dst, '--gen', 'gen', '--ref', 'v6', '--out', out], capture_output=True, text=True)
    return r.returncode, json.load(open(out))

results = []
def probe(dst, tag, label, kind, name, frame, idx, val, expect, kinds=None):
    h, a = mm(dst, label, kind); K = {k: i for i, k in enumerate(h['keys'])}
    fi = frame - h['frames'][0]
    old = a[(fi, K[name]) + idx].copy(); a[(fi, K[name]) + idx] = val; a.flush()
    try:
        rc, p = run(dst)
    finally:
        a[(fi, K[name]) + idx] = old; a.flush(); del a
    got = p['verdict']
    named = [f for f in p['fails'] if f[1] == name]
    ok = (got == expect) and (expect == 'PASS' or (named and (kinds is None or named[0][2] in kinds)))
    results.append((ok, tag))
    print('%s %-55s want %s got %s rc %d n_fails %d %s' % ('OK ' if ok else 'BAD', tag, expect, got, rc, p['n_fails'], named[:1] or p['fails'][:1]), flush=True)

def chunk(tag, src):
    dst = setup(tag, src)
    rc, p = run(dst)
    ok = rc == 0 and p['verdict'] == 'PASS' and p['n_fails'] == 0 and p['judged'].get('finite', 0) > 0
    results.append((ok, tag + ' honest')); print(('OK ' if ok else 'BAD'), tag, 'honest', p['verdict'], p['n_fails'], p['judged'], flush=True)
    gh, gd = drawn(dst, 'gen'); rh, rd = drawn(dst, 'v6')
    gK = {k: i for i, k in enumerate(gh['keys'])}; rK = {k: i for i, k in enumerate(rh['keys'])}
    g0, g1 = gh['frames']; r0 = rh['frames'][0]
    def gfr(name):
        f = np.nonzero(gd[:, gK[name]])[0]; return int(f[len(f)//2]) + g0 if len(f) else None
    def rfr(name):
        f = [x for x in np.nonzero(rd[:, rK[name]])[0] + r0 if g0 <= x <= g1]; return int(f[len(f)//2]) if f else None
    def ghid(name):
        f = np.nonzero(~gd[:, gK[name]])[0]; return int(f[0]) + g0 if len(f) else None
    signs = [s for s in SIGN if s in gK and gfr(s)]
    s = 'Models | base' if 'Models | base' in signs else signs[0]
    fs = gfr(s)
    probe(dst, tag + ' sign %s gen y NaN f%d' % (s, fs), 'gen', 'mw', s, fs, (1, 3), np.nan, 'FAIL', ('non-finite',))
    probe(dst, tag + ' sign %s gen alpha NaN f%d' % (s, fs), 'gen', 'col', s, fs, (3,), np.nan, 'FAIL', ('non-finite',))
    probe(dst, tag + ' sign %s gen scale +inf f%d' % (s, fs), 'gen', 'mw', s, fs, (0, 0), np.inf, 'FAIL')
    # replacement GEN objects (replaced_by values), drawn in range
    reps = [(k, gn) for k, v in REPL.items() for gn in v if gn in gK and gfr(gn)]
    for v6k, gn in reps[:3]:
        f = gfr(gn)
        probe(dst, tag + ' replacement %s gen z NaN f%d' % (gn, f), 'gen', 'mw', gn, f, (2, 3), np.nan, 'FAIL', ('non-finite',))
    # replaced v6 keys drawn in range: matrix NaN on ref side
    rks = [k for k in REPL if k in rK and rh['types'][k] in RENDERED and rfr(k)]
    for k in rks[:2]:
        f = rfr(k)
        probe(dst, tag + ' replaced v6 %s ref x NaN f%d' % (k, f), 'v6', 'mw', k, f, (0, 3), np.nan, 'FAIL', ('non-finite',))
    # GEN-only declared objects (in declared set, not in v6)
    decl_gen = set(BUILT.values()) | {g for v in REPL.values() for g in v}
    gonly = [n for n in decl_gen if n in gK and n not in rK and gh['types'][n] in RENDERED and gfr(n)]
    for n in gonly[:2]:
        f = gfr(n)
        probe(dst, tag + ' gen-only %s colour NaN f%d' % (n, f), 'gen', 'col', n, f, (1,), np.nan, 'FAIL', ('non-finite',))
    # presence-declared object generic: any object in a differences entry with presence differing
    # hidden-frame controls (not drawn = not seen): must PASS
    hf = ghid(s)
    if hf is not None:
        probe(dst, tag + ' control sign NaN on hidden frame f%d' % hf, 'gen', 'mw', s, hf, (1, 3), np.nan, 'PASS')
    else:
        print('   (sign drawn on every frame of %s: no hidden-frame control)' % tag)
    if rh['frames'][0] < g0:
        name = rks[0] if rks else s
        nm = next(k for k in rK if rh['types'][k] in RENDERED and rd[g0 - 1 - r0, rK[k]])
        probe(dst, tag + ' control ref NaN outside chunk f%d (%s)' % (g0 - 1, nm), 'v6', 'mw', nm, g0 - 1, (1, 3), np.nan, 'PASS')
    shutil.rmtree(dst)

if __name__ == '__main__':
    chunk('c01', os.path.join(ROOT, 'unit3-build/dump-gen'))
    chunk('c02', os.path.join(ROOT, 'unit3-build/dump-gen-c02'))
    bad = [t for ok, t in results if not ok]
    print('SUMMARY %d/%d as expected' % (len(results) - len(bad), len(results)), 'BAD:', bad)
