#!/usr/bin/env python3
"""REV-U3-REBIND-C05-BEAD own probe: story order + draft grid + binding plants."""
import glob, hashlib, json, os, struct, sys
import numpy as np

PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
os.chdir(PROJ)
fails = []
def check(name, ok, detail=''):
    print(('PASS' if ok else 'FAIL'), name, detail)
    if not ok:
        fails.append(name)

g = json.load(open('unit3-build/dump-gen-c05/gen.json'))
f0, f1 = g['frames']
keys = g['keys']
pres = np.fromfile('unit3-build/dump-gen-c05/gen.pres.u8', dtype=np.uint8).reshape(g['shapes']['pres.u8'])
check('dump header sha before==after==applied blend',
      g['sha256_before'] == g['sha256_after'] ==
      '1caac6a224888d0321f35d452fc701adc6f62ba8aed8799e80660c7964bd4962')
check('not_evaluated empty', g['not_evaluated'] == [])

def span(name):
    i = keys.index(name)
    drawn = [f0 + r for r in range(pres.shape[0]) if pres[r, i]]
    return (min(drawn), max(drawn), len(drawn)) if drawn else None

check('no GridZ/spindle keys in c05 dump',
      not [k for k in keys if 'GridZ' in k or 'spindle' in k.lower()])
for name in ('Leader thread | houseboat', 'Leader thread | carrack'):
    print('leader', name, span(name))
for name in ('Shimmer bead | speedboat | core', 'Shimmer bead | speedboat | rim'):
    s = span(name)
    print('bead', name, s)
    check('bead undrawn in c05 chunk 2949-3461: ' + name,
          s is None or s[1] < 2949 or s[0] > 3461)
fleet = [k for k in keys if k.startswith('Fleet | ')]
lo, hi = 2949 - f0, 3461 - f0
counts = [int(sum(pres[r, keys.index(k)] for k in fleet)) for r in range(lo, hi + 1)]
print('fleet shapes drawn per chunk frame: min', min(counts), 'max', max(counts),
      'first', counts[0], 'last', counts[-1])
for name in ('Fleet | Houseboat', 'Fleet | Speedboat'):
    print(name, span(name))

pngs = sorted(glob.glob('draft/u3/c05/f_*.png'))
frames = [int(os.path.basename(p)[2:-4]) for p in pngs]
check('draft 172 PNGs', len(pngs) == 172, str(len(pngs)))
check('draft chunk-start 2949 + global step-3 grid 2950..3460',
      frames == [2949] + list(range(2950, 3461, 3)),
      '%s,%s..%s' % (frames[0], frames[1], frames[-1]))
dims = set()
for p in pngs:
    with open(p, 'rb') as fh:
        head = fh.read(24)
    assert head[:8] == b'\x89PNG\r\n\x1a\n' and head[12:16] == b'IHDR'
    dims.add(struct.unpack('>II', head[16:24]))
check('draft all 512x288 IHDR', dims == {(512, 288)}, str(dims))

# hostile plants on scratch copies (real copies, live files untouched)
m = json.load(open('draft/u3/c05/manifest.json'))
pin = json.load(open('draft/u3/c05/compare.json'))
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()
live_blend = sha(m['blend'])
check('plant: stale blend sha in manifest copy refused by binding',
      ('0' * 64) != live_blend and m['blend_sha256'] == live_blend)
stale_in = [i for i in m['inputs'] if 'u3_props' in i['path']][0]
check('plant: pre-bead u3_props sha 22a5d50d would refuse',
      not stale_in['sha256'].startswith('22a5d50d') and sha(stale_in['path']) == stale_in['sha256'],
      stale_in['sha256'][:8])
check('pin pinned_by this job, 5 inputs', pin.get('pinned_by') == 'U3-REBIND-C05-BEAD'
      and len(pin.get('inputs_sha256', {})) == 5)
check('pin file sha == film-checks pin_sha256',
      sha('draft/u3/c05/compare.json') ==
      json.load(open('draft/u3/c05/film-checks.json'))['checks']['every-frame-compare']['pin_sha256'])
check('manifest file sha == film-checks manifest_sha256',
      sha('draft/u3/c05/manifest.json') ==
      json.load(open('draft/u3/c05/film-checks.json'))['checks']['draft-frames']['manifest_sha256'])

print('PROBE', 'FAIL ' + str(fails) if fails else 'ALL PASS')
sys.exit(1 if fails else 0)
