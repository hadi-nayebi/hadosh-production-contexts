#!/usr/bin/env python3
"""U4-C1-COMPARE-TRIAGE: reproduce C1 compare uncapped + census every fail.

From PROJ: render-slot/cpulock --job U4-C1-COMPARE-TRIAGE -- nice -n 15 python3 work/u4-c1-compare-triage/triage.py

Method: slice GEN dump-gen-c01 (1-710) to 1-680 exactly as
work/u4-compare-fix/slice_gen.py did; copy unit4-build/compare_gen_u4.py
verbatim except (a) ROOT pinned to PROJ, (b) proof fail cap [:200] removed,
and assert those are the only two diffs vs the original. Original compare
code and spec are never edited. Then census the full fail list by
kind/object/detail and cross-check shared non-look channels.
"""
import collections, difflib, json, os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

# 1. slice GEN 1-680 (same as u4-compare-fix/slice_gen.py)
src = os.path.join(ROOT, 'unit4-build', 'dump-gen-c01', 'gen')
dst = os.path.join(HERE, 'gen-c01-680')
os.makedirs(dst, exist_ok=True)
h = json.load(open(src + '.json'))
lo, hi = 1, 680
assert h['frames'][0] <= lo and hi <= h['frames'][1], h['frames']
NF, NO, NC = h['n_frames'], len(h['keys']), len(h['channels'])
sl = slice(lo - h['frames'][0], hi - h['frames'][0] + 1)
for suf, dt, shape in (('.mw.f32', '<f4', (NF, NO, 12)), ('.col.f32', '<f4', (NF, NO, 4)),
                       ('.pres.u8', 'u1', (NF, NO)), ('.ch.f32', '<f4', (NF, NC))):
    a = np.fromfile(src + suf, dtype=dt).reshape(shape)
    np.ascontiguousarray(a[sl]).tofile(os.path.join(dst, 'gen' + suf))
gh = dict(h); gh['frames'] = [lo, hi]; gh['n_frames'] = hi - lo + 1
json.dump(gh, open(os.path.join(dst, 'gen.json'), 'w'))
print('sliced', src, h['frames'], '->', dst, gh['frames'], 'keys', NO, 'channels', NC)

# 2. uncapped copy of compare, diff asserted
orig = open(os.path.join(ROOT, 'unit4-build', 'compare_gen_u4.py')).read()
copy = orig.replace(
    "ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))",
    "ROOT = %r" % ROOT)
copy = copy.replace(
    "'fails': [list(x) for x in (refused + [x for x in fails\n"
    "                                                    if x[2] != 'head-geometry-refused'])[:200]]}",
    "'fails': [list(x) for x in (refused + [x for x in fails\n"
    "                                                    if x[2] != 'head-geometry-refused'])]}")
assert copy != orig
diff = [l for l in difflib.unified_diff(orig.splitlines(), copy.splitlines(), lineterm='')
        if l[:1] in '+-' and not l.startswith(('---', '+++'))]
print('compare copy diff lines (%d):' % len(diff))
for l in diff:
    print(' ', l[:160])
assert len(diff) <= 6, diff
cmp_path = os.path.join(HERE, 'compare_uncapped.py')
open(cmp_path, 'w').write(copy)

out = os.path.join(HERE, 'compare-c01-680-full.json')
r = subprocess.run([sys.executable, cmp_path, dst, '--gen', 'gen',
                    '--ref', os.path.join(ROOT, 'unit4-build', 'dump', 'v3'),
                    '--out', out], capture_output=True, text=True, cwd=ROOT)
print(r.stdout.splitlines()[0] if r.stdout else '', 'rc', r.returncode)
if r.returncode not in (0, 1):
    print(r.stdout[-2000:], r.stderr[-2000:]); sys.exit(2)

p = json.load(open(out))
ref = json.load(open(os.path.join(ROOT, 'work', 'u4-compare-fix', 'compare-c01-680.json')))
print('verdict', p['verdict'], 'n_fails', p['n_fails'], 'frames', p['frames'],
      'camera_worst_px', p['camera_worst_px'])
print('fails_by_kind', p['fails_by_kind'])
print('matches capped proof n_fails/kinds/judged/camera:',
      p['n_fails'] == ref['n_fails'], p['fails_by_kind'] == ref['fails_by_kind'],
      p['judged'] == ref['judged'], p['camera_worst_px'] == ref['camera_worst_px'],
      'gen_sha same:', p['gen_sha256'] == ref['gen_sha256'])
print('full fail rows', len(p['fails']))

fails = p['fails']
# census by kind x object: count, frame span, distinct details (numbers stripped)
def norm(detail):
    return re.sub(r'[-+0-9.eE]+', '#', str(detail))
census = {}
for f, name, kind, detail in fails:
    c = census.setdefault((kind, name), {'n': 0, 'fmin': f, 'fmax': f, 'details': collections.Counter()})
    c['n'] += 1; c['fmin'] = min(c['fmin'], f); c['fmax'] = max(c['fmax'], f)
    c['details'][norm(detail)] += 1
rows = [{'kind': k, 'object': n, 'n': c['n'], 'fmin': c['fmin'], 'fmax': c['fmax'],
         'details': dict(c['details'].most_common())}
        for (k, n), c in sorted(census.items(), key=lambda kv: -kv[1]['n'])]
json.dump(rows, open(os.path.join(HERE, 'census.json'), 'w'), indent=1)
for kind in sorted(p['fails_by_kind']):
    kr = [r for r in rows if r['kind'] == kind]
    print('\n== %s total %d objects %d' % (kind, p['fails_by_kind'][kind], len(kr)))
    for r in kr:
        print('  %-44s n=%-6d f%d-%d  %s' % (r['object'], r['n'], r['fmin'], r['fmax'],
              '; '.join('%s x%d' % (d, n) for d, n in list(r['details'].items())[:3])))

# 3. cross-check shared non-look channels (same rule as summarize.py)
gh2 = json.load(open(os.path.join(dst, 'gen.json')))
rh = json.load(open(os.path.join(ROOT, 'unit4-build', 'dump', 'v3.json')))
gch = np.fromfile(os.path.join(dst, 'gen.ch.f32'), '<f4').reshape(gh2['n_frames'], len(gh2['channels'])).astype(float)
rch = np.fromfile(os.path.join(ROOT, 'unit4-build', 'dump', 'v3.ch.f32'), '<f4').reshape(rh['n_frames'], len(rh['channels'])).astype(float)[:680]
gc = {c: i for i, c in enumerate(gh2['channels'])}
rc = {c: i for i, c in enumerate(rh['channels'])}
shared = [c for c in gc if c in rc and not c.startswith('look|')]
diffch, frames_hit = [], np.zeros(680, dtype=bool)
for c in shared:
    gv, rv = gch[:, gc[c]], rch[:, rc[c]]
    tol = 0.0 if c.endswith('|body_hash') or c.endswith('|geo|n') else 1e-4
    bad = ~np.isfinite(gv) | ~np.isfinite(rv) | (np.abs(gv - rv) > tol)
    if bad.any():
        diffch.append((c, int(bad.sum()))); frames_hit |= bad
print('\nshared non-look channels', len(shared), 'differing', len(diffch),
      'frames with a differing channel', int(frames_hit.sum()), 'of 680')
print('gen-only channels', sum(1 for c in gc if c not in rc),
      'ref-only channels', sum(1 for c in rc if c not in gc))
