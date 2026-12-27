"""Reviewer plant on a real GEN dump copy: Head|Shaft canoe axis column
halved + Pin|canoe scaled x3. Compare must FAIL those three by name
(magnitude), on top of the 2 houseboat colour FAILs. Copy deleted after."""
import json, os, shutil, subprocess, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, 'unit6-build'))
import compare_u6 as C

tmp = os.path.join(HERE, 'plant-dump')
if os.path.exists(tmp):
    shutil.rmtree(tmp)
os.makedirs(tmp)
for suf in ('json', 'mw.f32', 'col.f32', 'pres.u8', 'ch.f32'):
    shutil.copy(os.path.join(ROOT, 'unit6-build/dump-gen/gen.' + suf),
                os.path.join(tmp, 'gen.' + suf))
hdr, mw, col, pres = C.load_dump(os.path.join(tmp, 'gen'))
for name in ('Head | canoe', 'Shaft | canoe'):
    j = hdr['keys'].index(name)
    mw[:, j, :, 0] *= 0.5
    print('planted halved axis column', name)
j = hdr['keys'].index('Pin | canoe')
mw[:, j, :, :3] *= 3.0
print('planted Pin | canoe basis x3')
mw.astype(np.float32).tofile(os.path.join(tmp, 'gen.mw.f32'))
out = os.path.join(HERE, 'plant-proof.json')
rc = subprocess.run([sys.executable, 'unit6-build/compare_u6.py', tmp,
                     '--gen', 'gen', '--ref', 'unit6-build/dump/v5g',
                     '--out', out], cwd=ROOT).returncode
proof = json.load(open(out))
print('plant compare rc', rc, 'failures', len(proof['failures']),
      proof['failure_kinds'])
for f in proof['failures']:
    print(' FAIL', f['kind'], f['object'], 'frames', f['frames'],
          'worst', f['worst'])
shutil.rmtree(tmp)
want = {('kit-geometry-magnitude', 'Head | canoe'),
        ('kit-geometry-magnitude', 'Shaft | canoe'),
        ('presence-scale-magnitude', 'Pin | canoe')}
got = {(f['kind'], f['object']) for f in proof['failures']}
assert want <= got, (want, got)
assert len(proof['failures']) == 5, proof['failures']
print('PLANT PASS: halved canoe head/shaft + Pin x3 FAIL by name; '
      'total 5 = 3 magnitude + 2 houseboat')
