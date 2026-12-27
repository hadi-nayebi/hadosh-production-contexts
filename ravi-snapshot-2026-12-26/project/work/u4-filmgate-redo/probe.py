#!/usr/bin/env python3
"""Isolated probe: copy draft/film_gate.py + retime_record.py to a temp tree, plant reviewer known-bads."""
import hashlib, json, os, shutil, subprocess, sys, tempfile
PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
tmp = tempfile.mkdtemp(prefix='u4-filmgate-redo-')
proj = os.path.join(tmp, 'proj'); os.makedirs(os.path.join(proj, 'draft', 'u4', 'c01')); os.makedirs(os.path.join(proj, 'kit'))
shutil.copy(os.path.join(PROJ, 'kit', 'retime_scene.py'), os.path.join(proj, 'kit', 'retime_scene.py'))
for f in ('film_gate.py', 'retime_record.py'):
    shutil.copy(os.path.join(PROJ, 'draft', f), os.path.join(proj, 'draft', f))
src, out = os.path.join(proj, 'gen.blend'), os.path.join(proj, 'retimed.blend')
open(src, 'wb').write(b'gen 1962'); open(out, 'wb').write(b'retimed 1950')
rp = os.path.join(proj, 'draft', 'u4', 'c01', 'retime.json'); rpt = os.path.join(proj, 'retimed.retime.json')
def report(pauses):
    json.dump({'src': src, 'dst': out, 'pauses': pauses, 'old_frames': 1962, 'new_frames': 1950,
               'curve_mismatches': 0, 'src_sha256': sha(src), 'dst_sha256': sha(out),
               'retime_property': {'orig_frames': 1962, 'pauses': pauses}}, open(rpt, 'w'))
def run():
    os.path.exists(rp) and os.remove(rp)
    r = subprocess.run([sys.executable, os.path.join(proj, 'draft', 'retime_record.py'), 'u4', 'c01',
                        '--src', src, '--out', out, '--expect', '1950', '--pauses', '[[119,-9],[1290,-3]]'],
                       capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip().splitlines()[-1], os.path.exists(rp)
report([[119, -9], [1290, -3]]); os.utime(src, (1, 1))
print('good pinned+hash-bound', run())
open(out, 'wb').write(b'gen 1962'); print('out replaced unretimed', run())
open(out, 'wb').write(b'retimed 1950x'); print('out edited', run())
open(out, 'wb').write(b'retimed 1950'); open(src, 'wb').write(b'other gen'); os.utime(src, (1, 1))
print('src replaced old-mtime', run())
open(src, 'wb').write(b'gen 1962'); os.utime(src, (1, 1))
for wrong in ([[119, -12]], [[500, -9], [1290, -3]]):
    report(wrong); os.utime(src, (1, 1)); print('wrong pauses', wrong, run())
shutil.rmtree(tmp, ignore_errors=True)
