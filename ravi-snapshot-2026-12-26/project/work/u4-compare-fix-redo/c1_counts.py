#!/usr/bin/env python3
"""U4-COMPARE-FIX-REDO: live nested-declaration census + C1 slice rerun.
Slices GEN dump-gen-c01 frames 1-680 into own dir, runs compare vs v3 with
the live spec, prints the head counts that must be unchanged (head-geometry
5185, boat-shaft-geometry 8275, head-geometry-refused Arrowhead drawn 457).

From PROJ: python3 work/u4-compare-fix-redo/c1_counts.py
"""
import json, math, os, shutil, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))

# live census: every nested declaration the two judges dereference
arrows = json.load(open(os.path.join(ROOT, 'unit4-build', 'spec', 'arrows.json')))
place = arrows.get('history_axis_placement', {})
rods = [x['id'] for x in arrows['history_axis']]
clean_place = 0
for rid in rods:
    p = place.get(rid)
    ok = isinstance(p, dict) and all(
        isinstance(p.get(k), list) and len(p[k]) == 2
        and all(isinstance(x, (int, float)) and not isinstance(x, bool)
                and math.isfinite(x) for x in p[k]) for k in ('start', 'end'))
    clean_place += bool(ok)
    print('placement', rid, 'start+end finite pairs' if ok else 'MALFORMED %r' % p)
statics = [(e['id'], e['overlap']['factor']) for e in arrows['map_arrows']['items']
           if isinstance(e.get('overlap'), dict)
           and e['overlap'].get('timing') == 'static']
clean_static = sum(1 for _, f in statics
                   if isinstance(f, (int, float)) and not isinstance(f, bool)
                   and math.isfinite(f))
print('live census placement rods', len(rods), 'clean', clean_place,
      'static overlaps', len(statics), 'finite factor', clean_static, statics)

# C1 slice rerun, live spec
srcp = os.path.join(ROOT, 'unit4-build', 'dump-gen-c01', 'gen')
dst = os.path.join(HERE, 'gen-c01-680')
shutil.rmtree(dst, ignore_errors=True); os.makedirs(dst)
h = json.load(open(srcp + '.json'))
NF, NO, NC = h['n_frames'], len(h['keys']), len(h['channels'])
for suf, dt, shape in (('.mw.f32', '<f4', (NF, NO, 12)), ('.col.f32', '<f4', (NF, NO, 4)),
                       ('.pres.u8', 'u1', (NF, NO)), ('.ch.f32', '<f4', (NF, NC))):
    a = np.fromfile(srcp + suf, dtype=dt).reshape(shape)
    np.ascontiguousarray(a[:680]).tofile(os.path.join(dst, 'gen' + suf))
gh = dict(h); gh['frames'] = [1, 680]; gh['n_frames'] = 680
json.dump(gh, open(os.path.join(dst, 'gen.json'), 'w'))
out = os.path.join(HERE, 'compare-c01-680.json')
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, 'unit4-build', 'compare_gen_u4.py'),
                    dst, '--gen', 'gen', '--ref',
                    os.path.join(ROOT, 'unit4-build', 'dump', 'v3'),
                    '--out', out], capture_output=True, text=True)
print('C1 compare rc', r.returncode, 'traceback', 'Traceback' in r.stderr)
p = json.load(open(out))
print('verdict', p['verdict'], 'n_fails', p['n_fails'], 'frames', p['frames'])
print('fails_by_kind', p['fails_by_kind'])
print('judged', p['judged'])
for f in p['fails']:
    if f[2] == 'head-geometry-refused':
        print('REFUSED', f)
shutil.rmtree(dst, ignore_errors=True)
