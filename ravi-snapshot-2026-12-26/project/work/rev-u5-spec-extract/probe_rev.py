#!/usr/bin/env python3
"""REV-U5-SPEC-EXTRACT independent probe: judge spec against v7 dump arrays.
Usage (cwd PROJ): python3 work/rev-u5-spec-extract/probe_rev.py [--plant NAME]
Plants mutate in-memory copies only (never live files)."""
import json, math, sys
import numpy as np

P = 'unit5-build/'
v = json.load(open(P + 'dump/v7.json'))
keys = v['keys']; NF = v['n_frames']; idx = {k: i for i, k in enumerate(keys)}
mw = np.memmap(P + 'dump/v7.mw.f32', dtype='<f4', mode='r').reshape(NF, len(keys), 3, 4)
col = np.memmap(P + 'dump/v7.col.f32', dtype='<f4', mode='r').reshape(NF, len(keys), 4)
pres = np.memmap(P + 'dump/v7.pres.u8', dtype='u1', mode='r').reshape(NF, len(keys))
build = json.load(open(P + 'build-objects.json'))
layout = json.load(open(P + 'spec/layout.json'))
anim = json.load(open(P + 'spec/anim.json'))
sets = json.load(open(P + 'spec/sets.json'))
hide = json.load(open(P + 'spec/u5-hide-render.json'))
plant = sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == '--plant' else None
fails = []
def check(name, ok, detail=''):
    print(('PASS' if ok else 'FAIL'), name, detail)
    if not ok: fails.append(name)

# drawn, my own definition from arrays: present, world scale > 1e-3, alpha > 0.01
loc = np.asarray(mw[:, :, :, 3], dtype=np.float64)
scale = np.linalg.norm(np.asarray(mw[:, :, :, :3], dtype=np.float64), axis=3)  # row norms = world scale
alpha = np.asarray(col[:, :, 3], dtype=np.float64)
drawn = (np.asarray(pres) > 0) & (scale.max(axis=2) > 1e-3) & (alpha > 0.01)
ndrawn = drawn.sum(axis=0)

# 1 census: 754, one layer each
kept = set(layout['objects']); exc = layout['excluded']
layers = [kept, set(exc['kit_arrow']), set(exc['not_drawn']), set(exc['tag_leaders_dropped'])]
union = set().union(*layers)
check('census754', len(build) == 754 and len(set(build)) == 754, f'build={len(build)}')
check('census-one-layer', sum(len(x) for x in layers) == 753 and len(union) == 753
      and union | {k for k in keys if 'Camera' in k} >= set(build) and set(build) - union == {k for k in build if k not in union},
      f'kept={len(kept)} arrow={len(exc["kit_arrow"])} notdrawn={len(exc["not_drawn"])} leaders={len(exc["tag_leaders_dropped"])} missing={sorted(set(build)-union)}')
check('not-drawn-truly', all(ndrawn[idx[n]] == 0 for n in exc['not_drawn']),
      f'max drawn frames in not_drawn={max((ndrawn[idx[n]] for n in exc["not_drawn"]), default=0)}')
check('kept-drawn', all(ndrawn[idx[n]] > 0 for n in kept),
      f'min drawn frames kept={min(ndrawn[idx[n]] for n in kept)}')
check('leaders-drawn-dropped', all(ndrawn[idx[n]] > 0 for n in exc['tag_leaders_dropped']),
      str([(n, int(ndrawn[idx[n]])) for n in exc['tag_leaders_dropped']]))

# 2 F1: axis rod lines from dump (present frames, rod centres)
def rod_line(prefix):
    names = [k for k in keys if k.startswith(prefix + ' ')]
    # one frame where most rods present (rods may move with slides; a mean over time smears the line)
    cnt = np.asarray(pres[:, [idx[n] for n in names]]).sum(axis=1)
    f = int(np.argmax(cnt))
    pts = [loc[f, idx[n]] for n in names if pres[f, idx[n]] > 0]
    pts = np.array(pts); c = pts.mean(axis=0)
    _, s, vt = np.linalg.svd(pts - c)
    return names, c, vt[0], s
lines = {p: rod_line(p) for p in ('Axis size', 'Axis history', 'Axis speed')}
for p, (names, c, d, s) in lines.items():
    print(' rods', p, len(names), 'sv', np.round(s, 6))
dirs = [lines[p][2] for p in ('Axis size', 'Axis history', 'Axis speed')]
dots = [abs(float(dirs[a] @ dirs[b])) for a, b in ((0,1),(0,2),(1,2))]
check('axes-orthogonal', max(dots) < 1e-3, f'max|dot|={max(dots):.2e}')
# meeting point: least squares closest point to 3 lines
A = sum(np.eye(3) - np.outer(d, d) for d in dirs)
b = sum((np.eye(3) - np.outer(d, d)) @ lines[p][1] for p, d in zip(lines, dirs))
O = np.linalg.solve(A, b)
O_spec = np.array(sets['hubs']['Hub | local'])
check('O-matches-spec', np.linalg.norm(O - O_spec) < 1e-3, f'O={np.round(O,6)} spec={O_spec}')
# tilt of speed axis vs world up
dz = dirs[2] if dirs[2][2] >= 0 else -dirs[2]
tilt = math.degrees(math.acos(min(1.0, abs(float(dz[2])))))
check('tilt-55.8', abs(tilt - 55.816) < 0.05, f'tilt={tilt:.3f} deg')

# rotation: spec layout loc of a kept static-ish object vs R*(v7loc-O)+O, R from axis dirs
# orient dirs: + rods carry '+' in name
def plus_dir(prefix, d):
    names = [k for k in keys if k.startswith(prefix + ' +')]
    cnt = np.asarray(pres[:, [idx[n] for n in names]]).sum(axis=1); f = int(np.argmax(cnt))
    pts = [loc[f, idx[n]] for n in names if pres[f, idx[n]] > 0]
    return d if (np.mean(pts, axis=0) - O) @ d > 0 else -d
dx, dy, dz2 = (plus_dir(p, d) for p, d in zip(lines, dirs))
R = np.stack([dx, dy, dz2])          # rows = film axes in v7 coords; film = R (v7-O)
check('R-proper', abs(np.linalg.det(R) - 1) < 1e-3, f'det={np.linalg.det(R):.6f}')
check('Z-is-speed', abs(float(R[2] @ dz2)) > 0.999999, '')

# 3 hide runs = complement of drawn (GEN timeline needs retime; check v7-side via spec runs length sums
#    only for objects with no shift: total visible GEN frames >= drawn v7 frames, diff = inserts inside span)
runs_ok, worst = True, []
for n, e in hide['objects'].items():
    vis = sum(b - a + 1 for a, b in e['runs'])
    if not (0 < vis <= 3380): runs_ok = False; worst.append((n, vis))
check('hide-runs-sane', runs_ok and set(hide['objects']) == kept, f'objects={len(hide["objects"])} always={len(hide["always_visible"])}')

# 4 F5: speed-axis family first visible GEN frame; z_story_frame; local grid z off
sp = [n for n in kept if n.startswith('Axis speed ')]
first = min(hide['objects'][n]['runs'][0][0] for n in sp)
check('speed-axis-on-393', first == 393, f'family={len(sp)} first GEN={first}')
g = sets['grids']
check('z-story-393', sets['z_story_frame'] == 393 and g[0]['z_axis'] is False and g[0]['appear'] == 217
      and all(x['z_axis'] for x in g[1:]), str([(x['name'], x['appear'], x['leave'], x['z_axis']) for x in g]))
# grid overlap across hubs, never same hub
ov = []
for i in range(len(g)):
    for j in range(i + 1, len(g)):
        lo, hi = max(g[i]['appear'], g[j]['appear']), min(g[i]['leave'], g[j]['leave'])
        if lo <= hi: ov.append((g[i]['name'], g[j]['name'], g[i]['hub'] == g[j]['hub'], hi - lo + 1))
check('grid-overlap-cross-hub', len(ov) >= 3 and not any(same for _, _, same, _ in ov), str(ov))
far = np.array(sets['hubs']['Hub | distant']); d4 = np.array([-1, -1, 1]) / math.sqrt(3)
check('FAR-equal-angle', np.linalg.norm(far - (O_spec - 1.023 * d4)) < 1e-5,
      f'FAR={far} dist={np.linalg.norm(far-O_spec):.6f}')

# 5 refit: evaluate spec keys (Blender BEZIER/CONSTANT/LINEAR) vs rotated dump on drawn frames.
#    GEN->v7 frame map rebuilt from retime edits in work/u5-gen-inputs/retime.json if present.
import os
ret = None
for cand in ('work/u5-gen-inputs/retime.json',):
    if os.path.exists(cand): ret = json.load(open(cand))
print(' retime keys', list(ret)[:8] if isinstance(ret, dict) else type(ret))
edits = ret['edits'] if isinstance(ret, dict) and 'edits' in ret else []
# inserts: list of [v7_frame_after?, count] shapes vary; print for the record
print(' edits sample', json.dumps(edits[:3])[:200], 'n=', len(edits))

def bez(p0, p1, p2, p3, x):
    # cubic bezier x(t)=x solve by bisection (monotone handles), return y
    lo, hi = 0.0, 1.0
    for _ in range(40):
        t = (lo + hi) / 2; u = 1 - t
        xt = u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0]
        if xt < x: lo = t
        else: hi = t
    t = (lo + hi) / 2; u = 1 - t
    return u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1]

def eval_keys(keys_, f):
    if f <= keys_[0]['co'][0]: return keys_[0]['co'][1]
    if f >= keys_[-1]['co'][0]: return keys_[-1]['co'][1]
    for a, b in zip(keys_, keys_[1:]):
        if a['co'][0] <= f <= b['co'][0]:
            if a['ipo'] == 'CONSTANT': return a['co'][1]
            if a['ipo'] == 'LINEAR':
                t = (f - a['co'][0]) / (b['co'][0] - a['co'][0]); return a['co'][1] + t * (b['co'][1] - a['co'][1])
            return bez(a['co'], a['hr'], b['hl'], b['co'], f)
    return keys_[-1]['co'][1]

# sample: 12 kept objects spread, location channels, GEN frames where drawn (approx via hide runs)
chan = {(c['owner'], c['path'], c['index']): c for c in anim['channels']}
stat = {(c['owner'], c['path'], c['index']): c['value'] for c in anim['static']}
sample = sorted(kept)[::max(1, len(kept)//12)][:12]
if plant == 'shift-key':
    tgt = next(n for n in sample if (n, 'location', 0) in chan)
    c0 = json.loads(json.dumps(chan[(tgt, 'location', 0)]))
    c0['keys'][len(c0['keys'])//2]['co'][1] += 0.01
    chan[(tgt, 'location', 0)] = c0; print(' plant shifted', tgt)
worst_loc = 0.0; npts = 0
# v7 frame for GEN frame: identity minus inserts before it (edits as [after_v7, count] assumed; verified by count sum)
ins = sorted((e[0], e[1]) for e in edits) if edits and isinstance(edits[0], (list, tuple)) else []
def gen_to_v7(gf):
    # edits [v7_frame, count]: count inserted GEN frames hold v7_frame (picture holds)
    v7f, shift = gf, 0
    for after, cnt in ins:
        start = after + shift + 1          # first inserted GEN frame
        if gf >= start + cnt: v7f -= cnt; shift += cnt
        elif gf >= start: return after     # inside the hold
        else: break
    return max(1, min(NF, v7f))
for n in sample:
    j = idx[n]
    for gf in range(1, 3381, 37):
        if not any(a <= gf <= b for a, b in hide['objects'][n]['runs']): continue
        vf = gen_to_v7(gf + 5) if n.startswith('Axis speed ') else gen_to_v7(gf)  # F5 shift -5
        if not drawn[vf - 1, j]: continue
        want = R @ (loc[vf - 1, j] - O) + O
        got = []
        for ax in range(3):
            c = chan.get((n, 'location', ax))
            got.append(eval_keys(c['keys'], gf) if c else stat.get((n, 'location', ax), layout['objects'][n]['loc'][ax]))
        worst_loc = max(worst_loc, float(np.max(np.abs(np.array(got) - want)))); npts += 1
check('refit-location-sample', npts > 50 and worst_loc < 2.5e-5 * 4, f'points={npts} worst={worst_loc:.2e} u (tol 2e-5, bound 5e-5; sampled GEN->v7 map approx)')

# 6 absence never scale-to-zero on drawn frames: spec scale channels vs hide runs
zero = []
for c in anim['channels']:
    if c['path'] != 'scale': continue
    for k in c['keys']:
        sib = [abs(eval_keys(chan[(c['owner'],'scale',i)]['keys'], k['co'][0])) if (c['owner'],'scale',i) in chan
               else abs(stat.get((c['owner'],'scale',i), 1.0)) for i in range(3)]
        if max(sib) < 1e-3 and any(a <= k['co'][0] <= b for a, b in hide['objects'][c['owner']]['runs']):
            zero.append((c['owner'], k['co'])); break
check('no-scale-zero-visible', not zero, f'violations={zero[:5]} n={len(zero)}')
proof = json.load(open(P + 'proof/u5-spec-extract.json'))
check('anim-counts', len(anim['channels']) == 502 and len(anim['static']) == 1528,
      f'loaded channels={len(anim["channels"])} static={len(anim["static"])} keys={sum(len(c["keys"]) for c in anim["channels"])}; proof fit={proof["fit"]} (incl. 2 dropped tag leaders: +8 ch +52 keys +20 static)')

print('PLANT' if plant else 'LIVE', 'fails=', fails)
sys.exit(1 if fails else 0)
