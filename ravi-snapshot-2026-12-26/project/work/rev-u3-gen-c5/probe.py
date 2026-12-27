"""REV-U3-GEN-C5 own probe: story order census + photo-apply plants.
Read-only on live files; plants on copies under work/rev-u3-gen-c5/plant/.
Run from PROJ: python3 work/rev-u3-gen-c5/probe.py"""
import json, math, os, shutil, struct, subprocess, sys

P = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
h = json.load(open(P + '/unit3-build/dump-gen-c05/gen.json'))
keys = h['keys']; f0, f1 = h['frames']; nf = h['n_frames']; nk = len(keys)
pres = open(P + '/unit3-build/dump-gen-c05/gen.pres.u8', 'rb').read()
mw = open(P + '/unit3-build/dump-gen-c05/gen.mw.f32', 'rb').read()
idx = {k: i for i, k in enumerate(keys)}

def drawn_frames(name):
    i = idx[name]; out = []
    for r in range(nf):
        if not pres[r * nk + i]:
            continue
        m = struct.unpack_from('<12f', mw, (r * nk + i) * 48)
        sc = max(math.sqrt(m[c]**2 + m[c+3]**2 + m[c+6]**2) for c in range(3))
        if sc > 1e-3:
            out.append(f0 + r)
    return set(out)

drawn = {k: drawn_frames(k) for k in keys
         if k.startswith(('Word |', 'Fleet |', 'Model |', 'Leader thread |'))
         or 'Copper line' in k or 'GridZ' in k or 'spindle' in k.lower()
         or k in ('B033', 'Flash', 'Photo | Full frame', 'GridRing | ring')}
fails = []
def check(name, cond, detail=''):
    print(('PASS ' if cond else 'FAIL ') + name, detail)
    if not cond:
        fails.append(name)

check('no GridZ/spindle key', not [k for k in keys if 'GridZ' in k or 'spindle' in k.lower()])
leaders = sorted(k for k in drawn if k.startswith('Leader thread |') or k == 'B035 | Copper line')
check('kept leaders exactly carrack/houseboat/copper',
      leaders == ['B035 | Copper line', 'Leader thread | carrack', 'Leader thread | houseboat'], str(leaders))
for n in leaders:
    d = drawn[n]
    check(n + ' drawn whole dump range', min(d) == f0 and max(d) == f1, '%d-%d n=%d' % (min(d), max(d), len(d)))
for n, want in (('B033', (2951, 2970)), ('Flash', (2965, 2976)), ('Photo | Full frame', (2977, 3046))):
    d = drawn[n]
    check(n + ' span', (min(d), max(d)) == want, '%d-%d' % (min(d), max(d)))
words = [k for k in drawn if k.startswith('Word |')]
fleet = [k for k in drawn if k.startswith('Fleet |')]
for f in (2949, 3100, 3245, 3246, 3273, 3274, 3461):
    w = [k for k in words if f in drawn[k]]
    s = [k for k in fleet if f in drawn[k]]
    print('frame', f, 'word labels', len(w), 'fleet shapes', len(s), sorted(s))
    check('12 word labels f%d' % f, len(w) == 12)
check('fleet houseboat first f3246', min(drawn['Fleet | Houseboat']) == 3246)
check('fleet speedboat first f3274', min(drawn['Fleet | Speedboat']) == 3274)
check('no fleet shape before f3246', all(min(drawn[k]) >= 3246 for k in fleet if drawn[k]))

# photo-apply plants on copies (live blend/record untouched)
plant = os.path.join(P, 'work/rev-u3-gen-c5/plant')
shutil.rmtree(plant, ignore_errors=True); os.makedirs(plant)
blend = os.path.join(plant, 'Picture-03-GEN-c05.blend')
shutil.copyfile(os.path.join(P, 'unit3-build/Picture-03-GEN-c05.blend'), blend)
rec_src = os.path.join(P, 'unit3-build/Picture-03-GEN-c05.blend.photo-apply.json')
def run_check(kind='draft'):
    r = subprocess.run([sys.executable, 'kit/photo_apply.py', 'check', '--spec',
                        'unit3-build/spec/photo.json', '--kind', kind, '--blend', blend],
                       cwd=P, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else ''
shutil.copyfile(rec_src, blend + '.photo-apply.json')
rc, last = run_check(); check('plant honest copy check PASS', rc == 0, last)
os.remove(blend + '.photo-apply.json')
rc, last = run_check(); check('plant missing record FAILs by name', rc != 0 and 'old packed picture' in last, last)
rec = json.load(open(rec_src)); rec['capture_frame'] = 2972
json.dump(rec, open(blend + '.photo-apply.json', 'w'))
rc, last = run_check(); check('plant wrong capture frame FAILs by name', rc != 0, last)
rec = json.load(open(rec_src)); rec['image_sha256'] = '0' * 64
json.dump(rec, open(blend + '.photo-apply.json', 'w'))
rc, last = run_check(); check('plant wrong image sha FAILs by name', rc != 0, last)
shutil.copyfile(rec_src, blend + '.photo-apply.json')
rc, last = run_check('final'); check('plant draft record judged as final FAILs', rc != 0, last)
# non-editable refusal branch: fake object with library set (untested by builder suite?)
sys.path.insert(0, os.path.join(P, 'kit'))
print('FAILURES', fails if fails else 'none')
sys.exit(1 if fails else 0)
