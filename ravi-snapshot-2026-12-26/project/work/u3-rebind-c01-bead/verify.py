#!/usr/bin/env python3
"""Verify U3-REBIND-C01-BEAD: c01 provenance fresh on the bead fix, checks PASS,
bead undrawn in 1-842, delivered C5 frozen. Hostile: mutated pin/manifest copies
must read stale by name. Run from PROJ."""
import copy, hashlib, json, os, sys
import numpy as np

def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
fails = []
def chk(name, ok, detail=''):
    print(('PASS' if ok else 'FAIL'), name, detail)
    if not ok: fails.append(name)

man = json.load(open('draft/u3/c01/manifest.json'))
pin = json.load(open('draft/u3/c01/compare.json'))
fc = json.load(open('draft/u3/c01/film-checks.json'))['checks']

def pin_stale(p):
    out = []
    if sha(p['script']) != p['script_sha256']: out.append(p['script'])
    for path, h in p['inputs_sha256'].items():
        if sha(path) != h: out.append(path)
    return out
def man_stale(m):
    out = [i['path'] for i in m['inputs'] if sha(i['path']) != i['sha256']]
    if sha(m['blend']) != m['blend_sha256']: out.append(m['blend'])
    return out

frames = sorted(f for f in os.listdir('draft/u3/c01') if f.startswith('f_') and f.endswith('.png'))
chk('frames 281 step3 1-841', len(frames) == 281 and frames[0] == 'f_0001.png' and frames[-1] == 'f_0841.png', f'{len(frames)} {frames[0]}..{frames[-1]}')
chk('manifest fresh (incl. u3_props a81f68da)', man_stale(man) == [] and
    any(i['sha256'].startswith('a81f68da') for i in man['inputs']), str(man_stale(man)))
chk('pin fresh (script+5 inputs)', pin_stale(pin) == [], str(pin_stale(pin)))
chk('pin pinned_by this job', pin.get('pinned_by') == 'U3-REBIND-C01-BEAD', pin.get('pinned_by', ''))
msha = sha('draft/u3/c01/manifest.json')
for name in ('draft-frames', 'every-frame-compare', 'unit-gate'):
    c = fc.get(name, {})
    chk(f'film check {name} PASS bound to manifest+blend',
        c.get('verdict') == 'PASS' and c.get('manifest_sha256') == msha
        and c.get('blend_sha256') == man['blend_sha256'], c.get('verdict', 'missing'))
hdr = json.load(open('unit3-build/dump-gen/gen.json'))
chk('dump header binds rebuilt blend, frames 1-842, nothing unevaluated',
    hdr['sha256_before'] == hdr['sha256_after'] == man['blend_sha256']
    and hdr['frames'] == [1, 842] and hdr['not_evaluated'] == [],
    f"{hdr['sha256_before'][:12]} {hdr['frames']}")
keys = hdr['keys']; pres = np.fromfile('unit3-build/dump-gen/gen.pres.u8', dtype=np.uint8)
pres = pres.reshape(842, len(keys))
for bead in ('Shimmer bead | speedboat | rim', 'Shimmer bead | speedboat | core'):
    drawn = int((pres[:, keys.index(bead)] == 1).sum()) if bead in keys else -1
    chk(f'bead undrawn in c01: {bead}', drawn == 0, f'drawn frames {drawn}')
c5 = {'Unit-03-C5-draft.mp4': 'b31cc73c', 'Units-01-02-03C1C2C3C4C5-joined-draft.mp4': 'e3131006',
      'Unit-03-C5-still-f2968.png': 'bd0e7da9'}
for name, prefix in c5.items():
    p = os.path.expanduser('~/workspace/your_files/unit3-c5/' + name)
    chk(f'delivered C5 frozen {name}', sha(p).startswith(prefix), sha(p)[:12])
# hostile: mutated copies must read stale by name, never fresh
bad = copy.deepcopy(pin); bad['inputs_sha256']['unit3-build/spec/arrows.json'] = '0' * 64
chk('hostile mutated pin input refused by name', pin_stale(bad) == ['unit3-build/spec/arrows.json'], str(pin_stale(bad)))
badm = copy.deepcopy(man)
for i in badm['inputs']:
    if i['path'].endswith('u3_props.blend'): i['sha256'] = '22a5d50d' + '0' * 56
chk('hostile pre-fix library hash in manifest refused by name',
    len(man_stale(badm)) == 1 and man_stale(badm)[0].endswith('u3_props.blend'), str(man_stale(badm)))
print('ALL OK' if not fails else f'FAILS {fails}')
sys.exit(1 if fails else 0)
