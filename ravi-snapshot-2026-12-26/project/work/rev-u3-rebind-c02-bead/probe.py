#!/usr/bin/env python3
"""REV-U3-REBIND-C02-BEAD binding probe: manifest/pin/checks vs live files,
delivered C5 frozen, bead undrawn in c02, draft PNG census. Read-only.
Plants run on scratch copies of the JSONs (inode asserted different)."""
import hashlib, json, os, shutil, struct, sys

PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
SCRATCH = os.path.join(PROJ, 'work/rev-u3-rebind-c02-bead/scratch')
fails = []

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def check(name, cond, detail=''):
    print(('PASS' if cond else 'FAIL'), name, detail)
    if not cond:
        fails.append(name)

def binding_problems(manifest, pin, checks, blend_live):
    """Return named problems; empty = honestly bound."""
    probs = []
    if manifest.get('blend_sha256') != blend_live:
        probs.append('manifest blend_sha256 != live blend')
    for i in manifest.get('inputs', []):
        if not os.path.isfile(i['path']) or sha(i['path']) != i['sha256']:
            probs.append('manifest input stale: ' + os.path.basename(i['path']))
    if sha(os.path.join(PROJ, pin['script'])) != pin['script_sha256']:
        probs.append('pin script stale')
    for rel, s in pin.get('inputs_sha256', {}).items():
        if sha(os.path.join(PROJ, rel)) != s:
            probs.append('pin input stale: ' + rel)
    for rel, s in pin.get('ref_files_sha256', {}).items():
        if sha(os.path.join(PROJ, pin['dump_dir'], rel)) != s:
            probs.append('pin ref file stale: ' + rel)
    man_sha = sha(os.path.join(PROJ, 'draft/u3/c02/manifest.json'))
    for name in ('draft-frames', 'every-frame-compare', 'unit-gate'):
        c = checks['checks'].get(name)
        if not c:
            probs.append('check missing: ' + name); continue
        if c.get('verdict') != 'PASS':
            probs.append('check not PASS: ' + name)
        if c.get('blend_sha256') != blend_live:
            probs.append('check bound to other blend: ' + name)
        if c.get('manifest_sha256') != man_sha:
            probs.append('check bound to other manifest: ' + name)
    return probs

manifest = json.load(open(os.path.join(PROJ, 'draft/u3/c02/manifest.json')))
pin = json.load(open(os.path.join(PROJ, 'draft/u3/c02/compare.json')))
checks = json.load(open(os.path.join(PROJ, 'draft/u3/c02/film-checks.json')))
blend_live = sha(os.path.join(PROJ, 'unit3-build/Picture-03-GEN-c02.blend'))
print('live blend', blend_live)
check('blend is rebound 253767d9', blend_live.startswith('253767d9'))
check('manifest range/step/percent/samples',
      (manifest['start'], manifest['end'], manifest['step'],
       manifest['percent'], manifest['samples']) == (843, 1302, 3, 40, 1))
check('pin pinned_by builder', pin.get('pinned_by') == 'U3-REBIND-C02-BEAD')
probs = binding_problems(manifest, pin, checks, blend_live)
check('honest binding, no problems', probs == [], str(probs))

# dump header binds the same blend; bead undrawn in c02
gen = json.load(open(os.path.join(PROJ, 'unit3-build/dump-gen-c02/gen.json')))
hdr = gen.get('header', gen)
print('dump header keys', sorted(hdr)[:12])
sha_hdr = hdr.get('sha256') or hdr.get('sha256_before')
check('dump header sha == live blend', sha_hdr == blend_live, str(sha_hdr)[:16])
keys = gen.get('keys') or hdr.get('keys') or []
bead = [k for k in keys if 'bead' in str(k).lower()]
print('dump keys', len(keys), 'bead keys', bead)
import numpy as np
pres = np.memmap(os.path.join(PROJ, 'unit3-build/dump-gen-c02/gen.pres.u8'),
                 dtype=np.uint8, mode='r').reshape(gen['shapes']['pres.u8'])
for name in ('Shimmer bead | speedboat | core', 'Shimmer bead | speedboat | rim'):
    drawn = int(np.count_nonzero(np.asarray(pres[:, keys.index(name)])))
    check('bead undrawn in c02 dump: ' + name, drawn == 0, str(drawn))

# draft PNG census: count + IHDR dims on every frame
d = os.path.join(PROJ, 'draft/u3/c02')
pngs = sorted(f for f in os.listdir(d) if f.startswith('f_') and f.endswith('.png'))
# still_1275.png (1280x720, 02:20 EST) is the pre-existing full-res still, not a draft frame
check('154 draft PNGs', len(pngs) == 154, str(len(pngs)))
bad = []
for f in pngs:
    with open(os.path.join(d, f), 'rb') as fh:
        head = fh.read(24)
    if head[:8] != b'\x89PNG\r\n\x1a\n' or struct.unpack('>II', head[16:24]) != (512, 288):
        bad.append(f)
check('all PNGs 512x288 IHDR', bad == [], str(bad[:3]))

# delivered C5 frozen
c5 = os.path.expanduser('~/workspace/your_files/unit3-c5')
expect = {'b31cc73c', 'e3131006', 'bd0e7da9'}
got = {sha(os.path.join(c5, f))[:8] for f in sorted(os.listdir(c5))
       if os.path.isfile(os.path.join(c5, f))}
print('C5 file sha prefixes', sorted(got))
check('delivered C5 SHAs unchanged', expect <= got)

# plants on scratch copies
os.makedirs(SCRATCH, exist_ok=True)
for name in ('manifest.json', 'compare.json', 'film-checks.json'):
    src = os.path.join(PROJ, 'draft/u3/c02', name)
    dst = os.path.join(SCRATCH, name)
    shutil.copyfile(src, dst)
    assert os.stat(src).st_ino != os.stat(dst).st_ino, name
m2 = json.load(open(os.path.join(SCRATCH, 'manifest.json')))
m2['inputs'][-1]['sha256'] = '0' * 64  # u3_props hand-edited back
p = binding_problems(m2, pin, checks, blend_live)
check('plant hand-edited manifest input refused by name',
      any('u3_props' in x for x in p), str(p))
p2 = json.load(open(os.path.join(SCRATCH, 'compare.json')))
p2['inputs_sha256']['unit3-build/spec/arrows.json'] = '0' * 64
p = binding_problems(manifest, p2, checks, blend_live)
check('plant stale pin input refused by name',
      any('arrows.json' in x for x in p), str(p))
c2 = json.load(open(os.path.join(SCRATCH, 'film-checks.json')))
c2['checks']['every-frame-compare']['blend_sha256'] = '6d5caa57' + '0' * 56
p = binding_problems(manifest, pin, c2, blend_live)
check('plant stale-bound PASS refused by name',
      any('every-frame-compare' in x for x in p), str(p))
shutil.rmtree(SCRATCH)
print('PROBE', 'FAIL ' + str(fails) if fails else 'ALL PASS')
sys.exit(1 if fails else 0)
