"""REV-U3-COMPARE-NAN-FIX own probes: plant NaN/inf per judge path on a throwaway
hardlinked dump copy (mutated files first copied to fresh inodes; live dump untouched)."""
import json, os, shutil, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIVE = os.path.join(ROOT, 'unit3-build/dump-gen')
DUMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dump')
gh = json.load(open(os.path.join(LIVE, 'gen.json')))
rh = json.load(open(os.path.join(LIVE, 'v6.json')))
gk = {k: i for i, k in enumerate(gh['keys'])}
rk = {k: i for i, k in enumerate(rh['keys'])}
NAN, INF = float('nan'), float('inf')

def fresh(name):
    dst = os.path.join(DUMP, name)
    os.unlink(dst)                      # drop hardlink, never write through it
    shutil.copyfile(os.path.join(LIVE, name), dst)

def mutate_mw(frame, key, cell, val, side='gen'):
    name = side + '.mw.f32'; fresh(name)
    h = gh if side == 'gen' else rh
    keys = gk if side == 'gen' else rk
    a = np.memmap(os.path.join(DUMP, name), dtype='<f4', mode='r+',
                  shape=(h['n_frames'], len(h['keys']), 3, 4))
    a[frame - h['frames'][0], keys[key], cell[0], cell[1]] = val
    a.flush(); del a

def mutate_col(frame, key, val, side='gen'):
    name = side + '.col.f32'; fresh(name)
    h = gh if side == 'gen' else rh
    keys = gk if side == 'gen' else rk
    a = np.memmap(os.path.join(DUMP, name), dtype='<f4', mode='r+',
                  shape=(h['n_frames'], len(h['keys']), 4))
    a[frame - h['frames'][0], keys[key], 0] = val
    a.flush(); del a

def restore():
    for n in ('gen.mw.f32', 'gen.col.f32', 'v6.col.f32'):
        dst = os.path.join(DUMP, n)
        if os.stat(dst).st_ino != os.stat(os.path.join(LIVE, n)).st_ino:
            os.unlink(dst); os.link(os.path.join(LIVE, n), dst)

def run(tag):
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), tag + '.json')
    p = subprocess.run([os.path.join(ROOT, 'render-slot/cpulock'), '--job', 'REV-U3-COMPARE-NAN-FIX',
                        '--', 'nice', '-n', '15', 'python3',
                        os.path.join(ROOT, 'unit3-build/compare_gen_u3.py'), DUMP,
                        '--gen', 'gen', '--ref', 'v6', '--out', out],
                       capture_output=True, text=True, cwd=ROOT)
    proof = json.load(open(out)) if os.path.exists(out) else {}
    fails = proof.get('fails', [])
    print('%-22s rc=%d verdict=%s n_fails=%s first=%s' %
          (tag, p.returncode, proof.get('verdict'), proof.get('n_fails'), fails[:1]))
    return p.returncode, proof

cases = [
    ('honest', lambda: None, 0),
    ('colour-nan', lambda: mutate_col(400, 'Ink | GALLEON', NAN), 1),
    ('colour-inf', lambda: mutate_col(400, 'Ink | GALLEON', INF), 1),
    ('ref-colour-nan', lambda: mutate_col(400, 'Ink | GALLEON', NAN, 'v6'), 1),
    ('matrix-nan', lambda: mutate_mw(400, 'Ink | GALLEON', (0, 3), NAN), 1),
    ('basis-scale-nan', lambda: mutate_mw(400, 'Ink | GALLEON', (0, 0), NAN), 1),
    ('head-basis-nan', lambda: mutate_mw(460, 'Arrowhead | B023 EARLIER', (0, 0), NAN), 1),
    ('leader-origin-nan', lambda: mutate_mw(400, 'Leader | galleon', (0, 3), NAN), 1),
    ('leader-axis-nan', lambda: mutate_mw(400, 'Leader | galleon', (0, 1), NAN), 1),
    ('sign-y-nan', lambda: mutate_mw(400, 'Models | base', (1, 3), NAN), 1),
    ('camera-nan', lambda: mutate_mw(400, gh['camera_key_exact'], (0, 3), NAN), 1),
]
bad = 0
for tag, plant, want_rc in cases:
    restore(); plant()
    rc, proof = run(tag)
    ok = (rc == want_rc) and (proof.get('n_fails') == 0 if want_rc == 0 else proof.get('n_fails', 0) >= 1)
    if not ok:
        bad += 1; print('  MISMATCH want rc', want_rc)
restore()
print('PROBES', 'ALL AS EXPECTED' if not bad else '%d MISMATCH' % bad)
sys.exit(1 if bad else 0)
