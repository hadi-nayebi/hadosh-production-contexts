"""U6-GEN-INPUTS inventory: every drawn item and animation in the Unit 6 reference, from scene-keys.json
(work/u6-gen-inputs/u6_scene_dump.py, key-level, Direction-06-Ravi-v5g-baked.blend sha 9a607a80...).
Plain Python, read-only. Writes inventory.json beside it and prints the census to stdout (run.log).
Run (cwd PROJ): render-slot/cpulock --job U6-GEN-INPUTS -- nice -n 15 python3 work/u6-gen-inputs/inventory.py
"""
import json, re, os, sys, bisect, collections
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'scene-keys.json')
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'inventory.json')
REF_SHA = '9a607a80c86ff9dd0c1cb03eacb0d2cb534e106aba83726fd71e528aef53a382'
WORDS = os.path.join(HERE, '..', '..', 'origin-grid', 'timing', 'words-u6.json')
A_MIN, S_MIN = 0.003, 1e-8   # hidden state in this scene = scale 1e-9 (measured), alpha 0


def refuse(msg):
    print('REFUSE:', msg); sys.exit(2)


def ev(full, f):
    """value at integer frame f from keys (step before first/after last; linear between keys)."""
    xs, ys = full
    if not xs:
        return None
    i = bisect.bisect_right(xs, f)
    if i == 0:
        return ys[0]
    if i >= len(xs):
        return ys[-1]
    x0, x1, y0, y1 = xs[i - 1], xs[i], ys[i - 1], ys[i]
    return y0 if x1 == x0 else y0 + (y1 - y0) * (f - x0) / (x1 - x0)


def spans(mask, F0):
    out, start = [], None
    for i, m in enumerate(mask):
        if m and start is None:
            start = i
        if not m and start is not None:
            out.append([F0 + start, F0 + i - 1]); start = None
    if start is not None:
        out.append([F0 + start, F0 + len(mask) - 1])
    return out


def family(name):
    n = re.sub(r'\.\d{3}$', '', name)
    n = re.sub(r'\b\d{1,2}\b', 'NN', n)
    return n


d = json.load(open(SRC))
if not d.get('source', '').endswith('Direction-06-Ravi-v5g-baked.blend'):
    refuse('dump source is not the v5g-baked reference: %r' % d.get('source'))
F0, F1 = d['frames']
if (F0, F1) != (1, 2346):
    refuse('frame range %s != 1-2346' % [F0, F1])
if d['counts']['objects'] != len(d['objects']):
    refuse('object count mismatch')
words = json.load(open(WORDS))
if words[-1]['f1'] > F1:
    refuse('word timings exceed the unit (different basis)')


def word_at(f):
    best = None
    for w in words:
        if w['f0'] <= f:
            best = w
    nxt = next((w for w in words if w['f0'] >= f), None)
    return (best['w'] if best else None, nxt['w'] if nxt else None, nxt['f0'] if nxt else None)


frames = list(range(F0, F1 + 1))
OBJ = {o['name']: o for o in d['objects']}
_own = {}


def own_mask(o):
    if o['name'] in _own:
        return _own[o['name']]
    fc = {(c['path'], c['idx']): c for c in o['fcurves']}
    a = fc.get(('color', 3)); sx = fc.get(('scale', 0)); sz = fc.get(('scale', 2))
    for c in (a, sx, sz):
        if c is not None and c.get('full') is None:
            refuse('alpha/scale keys missing for %s (dump without FULL)' % o['name'])
    alpha = [ev(a['full'], f) for f in frames] if a else [1.0] * len(frames)
    scx = [ev(sx['full'], f) for f in frames] if sx else [o['scale'][0]] * len(frames)
    scz = [ev(sz['full'], f) for f in frames] if sz else [o['scale'][2]] * len(frames)
    m = [al > A_MIN and abs(x) > S_MIN and abs(z) > S_MIN and not o['hide_render'] for al, x, z in zip(alpha, scx, scz)]
    _own[o['name']] = (m, alpha, scx, scz)
    return _own[o['name']]


def drawn_mask(o):
    m = list(own_mask(o)[0]); p = o['parent']
    while p:
        pm = own_mask(OBJ[p])[0]
        m = [x and y for x, y in zip(m, pm)]
        p = OBJ[p]['parent']
    return m


rows, grid = [], []
for o in d['objects']:
    fc = {(c['path'], c['idx']): c for c in o['fcurves']}
    if 'Origin grid' in o['colls']:
        grid.append(o); continue
    if o['type'] == 'CAMERA':
        continue
    _, alpha, scx, scz = own_mask(o)
    sc = [min(abs(x), abs(z)) if False else abs(x) * abs(z) for x, z in zip(scx, scz)]  # size proxy
    drawn = drawn_mask(o)
    sp = spans(drawn, F0)
    moves = sorted({p for p in ('location', 'rotation_quaternion', 'scale') if any(
        (k[0] == p and c['first_change'] is not None) for k, c in fc.items())})
    dense = sorted({k[0] for k, c in fc.items() if c['dense']})
    ent = ext = None
    if sp:
        i0 = sp[0][0] - F0
        win = range(i0, min(i0 + 20, len(frames)))
        smax = max(abs(sc[j]) for j in range(len(frames)) if drawn[j])
        amax = max(alpha[j] for j in range(len(frames)) if drawn[j])
        grow = abs(sc[i0]) < 0.25 * smax
        fade = alpha[i0] < 0.5 * amax
        ent = 'grow' if grow and not fade else 'fade' if fade and not grow else 'grow+fade' if grow else 'cut'
        if sp[-1][1] < F1:
            i1 = sp[-1][1] - F0
            shrink = abs(sc[i1]) < 0.25 * smax
            fadeo = alpha[i1] < 0.5 * amax
            ext = 'shrink' if shrink and not fadeo else 'fade' if fadeo and not shrink else 'shrink+fade' if shrink else 'cut'
        else:
            ext = 'held to last frame'
    rows.append(dict(name=o['name'], family=family(o['name']), coll=o['colls'][0] if o['colls'] else None,
                     type=o['type'], text=o['body'], parent=o['parent'], drawn=sp,
                     first=sp[0][0] if sp else None, last=sp[-1][1] if sp else None,
                     entrance=ent, exit=ext, animated=moves, dense_baked=dense,
                     facing_baked=('rotation_quaternion' in dense),
                     word_at_first=word_at(sp[0][0]) if sp else None,
                     custom=[k[0] for k in fc if k[0].startswith('[')]))

# camera
cam = next(o for o in d['objects'] if o['type'] == 'CAMERA')
camfc = {(c['path'], c['idx']): c for c in cam['fcurves']}
camera = dict(name=cam['name'], lens=d['camera_lens'], keys={'%s[%d]' % k: c['nkeys'] for k, c in camfc.items()},
              interp={'%s[%d]' % k: c['interp'] for k, c in camfc.items()},
              constraints=cam['constraints'], parent=cam['parent'])
# grid summary
gfc = collections.Counter((c['path'], c['nkeys']) for o in grid for c in o['fcurves'])
gfam = collections.Counter(family(o['name']).split(' | ')[-1].split(' ')[0] for o in grid)
grid_summary = dict(objects=len(grid), fcurve_shapes=[[list(k), v] for k, v in gfc.most_common(10)],
                    name_families=gfam.most_common(10),
                    spans=sorted({tuple(c['span']) for o in grid for c in o['fcurves'] if c['span']})[:20])

drawn_rows = [r for r in rows if r['drawn']]
never = [r['name'] for r in rows if not r['drawn']]
fam = collections.OrderedDict()
for r in sorted(drawn_rows, key=lambda r: (r['first'], r['name'])):
    k = (r['coll'], r['family'])
    g = fam.setdefault(k, dict(coll=r['coll'], family=r['family'], n=0, first=r['first'], last=r['last'],
                               entrances=collections.Counter(), exits=collections.Counter(), texts=[],
                               facing_baked=0, moving=0, dense=0, word_at_first=r['word_at_first']))
    g['n'] += 1; g['first'] = min(g['first'], r['first']); g['last'] = max(g['last'], r['last'])
    g['entrances'][r['entrance']] += 1; g['exits'][r['exit']] += 1
    if r['text']: g['texts'].append(r['text'])
    g['facing_baked'] += r['facing_baked']; g['moving'] += bool(r['animated']); g['dense'] += bool(r['dense_baked'])
families = [dict(v, entrances=dict(v['entrances']), exits=dict(v['exits'])) for v in fam.values()]

census = dict(reference_sha256=REF_SHA, scene=d['scene'], frames=[F0, F1], engine=d['engine'],
              objects_total=d['counts']['objects'], grid_pieces=len(grid), camera=1,
              scene_items=len(rows), drawn_items=len(drawn_rows), never_drawn=len(never),
              by_type=dict(collections.Counter(r['type'] for r in rows)),
              by_collection=dict(collections.Counter(r['coll'] for r in rows)),
              facing_baked=sum(r['facing_baked'] for r in rows),
              dense_baked_items=sum(bool(r['dense_baked']) for r in rows),
              constraints=sum(len(o['constraints']) for o in d['objects']),
              materials=d['counts']['materials'], libraries=d['libraries'], fonts=[f[0] for f in d['fonts']],
              families=len(families))
assert census['grid_pieces'] + census['camera'] + census['scene_items'] == census['objects_total']
res = dict(job='U6-GEN-INPUTS', census=census, camera=camera, grid=grid_summary, families=families,
           items=rows, never_drawn=never)
json.dump(res, open(OUT, 'w'), indent=1)
print('CENSUS', json.dumps(census))
print('CAMERA', json.dumps(camera))
print('GRID', json.dumps(grid_summary)[:1500])
print('FAMILIES (coll | family | n | first-last | entrance | exit | facing_baked | word at first)')
for g in families:
    print('  %-28s | %-34s | %3d | %4d-%4d | %-28s | %-34s | fb=%d | %s' % (
        g['coll'], g['family'][:34], g['n'], g['first'], g['last'], g['entrances'], g['exits'], g['facing_baked'],
        g['word_at_first']))
print('NEVER DRAWN', len(never), never[:30])
print('INVENTORY OK items=%d drawn=%d families=%d' % (len(rows), len(drawn_rows), len(families)))
