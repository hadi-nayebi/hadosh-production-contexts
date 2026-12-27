#!/usr/bin/env python3
"""U3-REBIND-C05-BEAD verify-final: manifest/pin/checks bound to live applied blend."""
import glob, hashlib, json, os, sys

PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
os.chdir(PROJ)
fails = []

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def check(name, ok, detail=''):
    print(('PASS' if ok else 'FAIL'), name, detail)
    if not ok:
        fails.append(name)

m = json.load(open('draft/u3/c05/manifest.json'))
live_blend = sha(m['blend'])
check('manifest blend == live blend', m['blend_sha256'] == live_blend, live_blend)
for i in m['inputs']:
    check('manifest input ' + i['path'].split('section-zero-blender/')[-1],
          sha(i['path']) == i['sha256'])
p = json.load(open('draft/u3/c05/compare.json'))
check('pin script == live compare', sha(p['script']) == p['script_sha256'])
for path, s in p.get('inputs_sha256', {}).items():
    check('pin input ' + path, sha(path) == s)
print('pin inputs', len(p.get('inputs_sha256', {})), 'pinned_by', p.get('pinned_by'))
fc = json.load(open('draft/u3/c05/film-checks.json'))['checks']
for name in ('draft-frames', 'every-frame-compare', 'unit-gate', 'photo-apply'):
    c = fc.get(name, {})
    check('check ' + name + ' PASS bound to applied blend',
          c.get('verdict') == 'PASS' and c.get('blend_sha256') == live_blend,
          str(c.get('verdict')) + ' ' + str(c.get('blend_sha256'))[:8])
pngs = sorted(glob.glob('draft/u3/c05/f_*.png'))
check('draft PNG count 172', len(pngs) == 172, str(len(pngs)))
for f in sorted(glob.glob(os.path.expanduser('~/workspace/your_files/unit3-c5/*'))):
    print('delivered C5', os.path.basename(f), sha(f))
print('VERIFY-FINAL', 'FAIL ' + str(fails) if fails else 'ALL PASS')
sys.exit(1 if fails else 0)
