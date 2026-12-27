"""U4-DUMP-EXTRAS known-bads: reader disagreement must FAIL by name (copies only, live files untouched).
Run from PROJ: python3 work/u4-dump-extras/probe.py"""
import copy
import json
import os
import subprocess
import sys

PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
D = os.path.join(PROJ, 'unit4-build/dump')
W = os.path.join(PROJ, 'work/u4-dump-extras')
sdna = json.load(open(os.path.join(D, 'sdna-v3.json')))
geom = json.load(open(os.path.join(D, 'geom-v3.json')))


def run(sd, ge, tag):
    sp, gp, op = (os.path.join(W, 'plant-%s-%s.json' % (tag, k)) for k in ('sdna', 'geom', 'out'))
    json.dump(sd, open(sp, 'w'))
    json.dump(ge, open(gp, 'w'))
    if os.path.exists(op):
        os.remove(op)
    r = subprocess.run([sys.executable, 'unit3-build/compare_extras2.py', sp, gp,
                        os.path.join(D, 'dump-v3.json'), op],
                       cwd=PROJ, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip(), os.path.exists(op)


fails = []


def check(tag, sd, ge, want_rc, want_text):
    rc, out, out_exists = run(sd, ge, tag)
    ok = rc == want_rc and want_text in out and (want_rc == 0 or not out_exists)
    print('%s %s rc=%d out_file=%s :: %s' % ('PASS' if ok else 'FAIL', tag, rc, out_exists, out[:160]))
    if not ok:
        fails.append(tag)


check('honest', sdna, geom, 0, 'EXTRAS2 AGREE')

bad = copy.deepcopy(sdna)
bad['objects']['B008 | Tray • fluted stoneware']['rot'][0] += 0.1
check('sdna-rot', bad, geom, 1, 'B008 | Tray')

bad = copy.deepcopy(geom)
bad['surfaces']['B008 | Tray • fluted stoneware']['verts'][0][2] += 0.01
check('geom-surface-vert', sdna, bad, 1, 'surfaces[B008 | Tray')

bad = copy.deepcopy(sdna)
bad['surfaces'] = {}
check('no-surface', bad, geom, 1, 'surface')

bad = copy.deepcopy(geom)
del bad['meshes']['Direction | head']
check('geom-missing-mesh', sdna, bad, 1, 'Direction | head')

# sdna-only with the wrong frame count must refuse by name
r = subprocess.run([sys.executable, 'unit3-build/compare_extras2.py', '--sdna-only',
                    os.path.join(D, 'sdna-v3.json'), '--frames', '4084'],
                   cwd=PROJ, capture_output=True, text=True)
ok = r.returncode == 1 and 'frame' in (r.stdout + r.stderr)
print('%s sdna-only-wrong-frames rc=%d :: %s' % ('PASS' if ok else 'FAIL', r.returncode,
                                                 (r.stdout + r.stderr).strip()[:160]))
if not ok:
    fails.append('sdna-only-wrong-frames')

print('PROBE', 'ALL PASS' if not fails else 'FAILURES %r' % fails)
sys.exit(1 if fails else 0)
