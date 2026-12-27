"""REV-U6-C1-FIXES independent probe (read-only except this folder).
Run from PROJ: python3 work/rev-u6-c1-fixes/probe.py"""
import collections, json, os, shutil, subprocess, sys
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
os.chdir(ROOT)
sys.path.insert(0, 'unit6-build'); sys.path.insert(0, 'unit3-build'); sys.path.insert(0, 'kit')
import compare_u6 as C
import check_screen_floors as F

gh, gmw, gcol, gpres = C.load_dump('unit6-build/dump-gen/gen')
rh, rmw, rcol, rpres = C.load_dump('unit6-build/dump/v5g')
src = C.gen2src(2323); ridx = np.array([src[g-1]-1 for g in range(1, 2324)])
rmap_mw, rmap_col = rmw[ridx], rcol[ridx]

print('== 1 houseboat alpha: spec vs retime-mapped v5g, GEN dump (old)')
anim = json.load(open('unit6-build/spec/anim.json'))
for idx, owner in ((1440, 'Shaft | houseboat'), (1441, 'Head | houseboat')):
    c = anim['channels'][idx]
    assert (c['owner'], c['index']) == (owner, 3)
    xs = [k['co'][0] for k in c['keys']]; ys = [k['co'][1] for k in c['keys']]
    ipos = collections.Counter(k['ipo'] for k in c['keys'])
    j = rh['keys'].index(owner); ref = rmap_col[:, j, 3]
    spec = np.interp(np.arange(1, 2324), xs, ys)
    gj = gh['keys'].index(owner)
    print(owner, 'keys', len(xs), 'ipo', dict(ipos),
          'spot GEN/spec/v5g', [(g, round(float(spec[g-1]), 6), round(float(ref[g-1]), 6))
                                for g in (1, 702, 1356, 1361, 1410, 2046, 2100)],
          'maxdiff 1-2100 %.3g' % np.abs(spec[:2100]-ref[:2100]).max(),
          'GENdump alpha f1/f702', float(gcol[0, gj, 3]), float(gcol[701, gj, 3]))
same = [c for c in anim['channels'] if c.get('source') == 'v5g eval (refit) U6-ARROWS']
print('same-source channels', len(same), 'key ipo census',
      collections.Counter(k['ipo'] for c in same for k in c['keys']))

print('== 2 compare residuals + declaration magnitude ratios (C1 frames)')
proof = json.load(open('work/u6-c1-fixes/compare-proof.json'))
fails = proof['failures']
print('fails', len(fails), collections.Counter(f['kind'] for f in fails))
col = [f for f in fails if 'colour' in f['kind'] and f['worst'] is not None]
print('colour worst excl houseboat %.3g' % max(f['worst'] for f in col if 'houseboat' not in f['object']),
      'matrix worst %.3g tol %g' % (max(f['worst'] for f in fails if f['kind'] == 'matrix'), C.TOL),
      'presence-mismatch max frames', max(f['frames'] for f in fails if f['kind'] == 'presence-mismatch'),
      'presence objects', [(f['object'], f['frames']) for f in fails if f['kind'] == 'presence-mismatch'])
entries = json.load(open('unit6-build/spec/intended-differences.json'))['entries']
for ch in ('kit-geometry', 'presence-scale'):
    ratios = []
    for e in entries:
        if e.get('channel') != ch or e['span_gen'][0] > 702:
            continue
        gj, rj = gh['keys'].index(e['object']), rh['keys'].index(e['ref_object'])
        lo, hi = max(e['span_gen'][0], 1), min(e['span_gen'][1], 702)
        if ch == 'kit-geometry':
            gn = np.linalg.norm(gmw[lo-1:hi, gj, :, e['axis_gen']], axis=1)
            rn = np.linalg.norm(rmap_mw[lo-1:hi, rj, :, e['axis_ref']], axis=1)
        else:
            gn = np.linalg.norm(gmw[lo-1:hi, gj, :, :3], axis=1).max(axis=1)
            rn = np.linalg.norm(rmap_mw[lo-1:hi, rj, :, :3], axis=1).max(axis=1)
        ok = (gn > 0) & (rn > 0)
        if ok.any():
            r = gn[ok] / rn[ok]
            ratios.append((e['object'], float(r.min()), float(r.max())))
    print(ch, 'pairs in C1', len(ratios),
          'axis/scale norm ratio GEN/ref overall min %.4g max %.4g'
          % (min(r[1] for r in ratios), max(r[2] for r in ratios)),
          'widest within-pair spread', max(ratios, key=lambda r: r[2]-r[1]))

print('== 2b plant: halved Head/Shaft canoe axis + Pin canoe x3 in a dump COPY')
plant = 'work/rev-u6-c1-fixes/plant-dump'
os.makedirs(plant, exist_ok=True)
for ext in ('json', 'mw.f32', 'col.f32', 'pres.u8', 'ch.f32'):
    s, d = 'unit6-build/dump-gen/gen.' + ext, plant + '/gen.' + ext
    if os.path.exists(s):
        shutil.copyfile(s, d)
        assert os.stat(s).st_ino != os.stat(d).st_ino
mw = np.fromfile(plant + '/gen.mw.f32', np.float32).reshape(702, len(gh['keys']), 3, 4).copy()
for name, colidx, factor in (('Head | canoe', [0], 0.5), ('Shaft | canoe', [0], 0.5),
                             ('Pin | canoe', [0, 1, 2], 3.0)):
    j = gh['keys'].index(name)
    mw[:, j, :, colidx] *= factor
mw.tofile(plant + '/gen.mw.f32')
p = subprocess.run([sys.executable, 'unit6-build/compare_u6.py', plant,
                    '--out', 'work/rev-u6-c1-fixes/plant-proof.json'],
                   capture_output=True, text=True)
pp = json.load(open('work/rev-u6-c1-fixes/plant-proof.json'))
print('plant rc', p.returncode, 'fails', len(pp['failures']),
      'canoe fails', [(f['kind'], f['object']) for f in pp['failures'] if 'canoe' in f['object']])

print('== 3 hide partition identity (spec rows, axis dash residual)')
hide = json.load(open('unit6-build/spec/u6-hide-render.json'))['objects']
arrows = json.load(open('unit6-build/spec/arrows.json'))
kit = {}
for t in arrows['tip_arrows']['items']:
    for kind in ('Head', 'Shaft'):
        kit['%s | %s' % (kind, t['id'])] = t['drawn_runs']
    if 'pin' in t:
        for kind in ('Pin', 'Nucleus'):
            kit['%s | %s' % (kind, t['id'])] = t['drawn_runs']
    if 'edge' in t:
        kit[t['edge']['names']['shaft']] = t['edge']['drawn_runs']
        kit[t['edge']['names']['head']] = t['edge']['drawn_runs']
for fam, pre in (('curve_arcs', 'Arc'), ('glow_runs', 'Glow run')):
    for it in arrows[fam]['items']:
        kit['%s | %s' % (pre, it['id'])] = it['drawn_runs']
print('hide objects', len(hide), 'kit rows derived', len(kit),
      'kit rows in spec exact runs', sum(hide.get(k, {}).get('runs') == v for k, v in kit.items()),
      'axis dash rows in spec', [k for k in hide if k.startswith('Axis dash')],
      'axis dash in GEN keys', [k for k in gh['keys'] if k.startswith('Axis dash')])

print('== 4 screen floors classify census + head foreshortening')
for name in ('Head | canoe', 'Headline | x', 'Arc | arc-0', 'Arc | other',
             'Mean • shaft edge', 'Mean • tip edge', 'Axis dash | axis-0',
             'Origin grid | Grid • local 1 | z+ ruler', 'Home 3 | line',
             'galleon | line', 'houseboat | line', 'Pin | canoe'):
    c = F.classify(name)
    print(' classify', repr(name), '->', (c[:60] + '...') if c and len(c) > 60 else c)
rep = json.load(open('work/u6-c1-checks/screen-floors/report-gate-gen-0001-0702.json'))
print('report ok', rep['ok'], 'problems', len(rep['problems']), 'stats', rep['stats'])
# GEN head axis vs camera: foreshortening implied by axis norm vs base columns
camj = gh['keys'].index('Camera • continuous') if 'Camera • continuous' in gh['keys'] else None
for boat in ('canoe', 'carrack', 'galleon', 'kayak', 'longship', 'mean', 'houseboat'):
    name = 'Head | ' + boat
    if name not in gh['keys']:
        continue
    j = gh['keys'].index(name)
    norms = np.linalg.norm(gmw[:, j, :, :3], axis=1)   # col norms x,y,z
    print(' head', boat, 'col-norm medians', np.round(np.median(norms, axis=0), 5),
          'axis(x)/base(y) median %.3f' % float(np.median(norms[:, 0] / norms[:, 1])))

print('== 5 story declarations census')
removed = [e for e in entries if e['kind'] in
           ('removed_v6', 'must_not_draw_gen', 'removed_v6/must_not_draw_gen')]
print('removed', len(removed), collections.Counter(e['kind'] for e in removed),
      'span overlapping C1', sum(e['span_gen'][0] <= 702 and e['span_gen'][1] >= 1 for e in removed),
      'removed names in GEN keys', [e['object'] for e in removed if e['object'] in gh['keys']][:5],
      'entries total', len(entries))
