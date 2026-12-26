"""REV-INV-U2-2 independent probe. Re-derives intervals/expansion from dump+inv,
extracting only MANUAL/EXIT_ROW/claimed_channels literals+fn from confirm_dump.py
(AST), then tests variants the builder did not: channel-strict backward,
construction-scope bounds, fake intervals (unlisted / wrong channel / far-after)."""
import ast, collections, json, os
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
src = open(P+'unit2-inventory/confirm_dump.py').read()
tree = ast.parse(src)
ns = {}
for node in tree.body:
    if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') in ('MANUAL','EXIT_ROW','TIMING_STILLS','ITEM_PROOF'):
        ns[node.targets[0].id] = ast.literal_eval(node.value)
    if isinstance(node, ast.FunctionDef) and node.name == 'claimed_channels':
        exec(compile(ast.Module([node], []), 'claimed', 'exec'), ns)
MANUAL, EXIT_ROW, claimed = ns['MANUAL'], ns['EXIT_ROW'], ns['claimed_channels']

dump = json.load(open(P+'unit2-build/dump/dump-FIX1.json'))
inv = json.load(open(P+'unit2-inventory/INVENTORY-DRAFT.json'))
conf = json.load(open(P+'unit2-inventory/INV-U2-CONFIRM.json'))
objs = {o['name']: o for o in dump['objects']}
children = collections.defaultdict(list)
for o in dump['objects']:
    if o['parent']: children[o['parent']].append(o['name'])
def desc(n):
    out, stack = [], list(children.get(n, []))
    while stack:
        x = stack.pop(); out.append(x); stack += children.get(x, [])
    return out
def expand(names):
    exp = set()
    for n in names:
        exp.add(n)
        if n in objs:
            ds = desc(n); exp.update(ds)
            for x in [n]+ds: exp.update(objs[x]['materials'])
    return exp
def fcurves(o): return o['anim']['fcurves'] if o.get('anim') else []
ints, clear = [], []
for o in dump['objects']:
    tgt = clear if o['name'].startswith('Clear plate') else ints
    for x in fcurves(o):
        for a, b in x['intervals']:
            tgt.append(dict(owner=o['name'], kind='object', path=x['path'], idx=x['idx'], a=a, b=b))
for n, m in dump['materials'].items():
    if m.get('nodes') and m['nodes'].get('anim'):
        for x in m['nodes']['anim']['fcurves']:
            for a, b in x['intervals']:
                ints.append(dict(owner=n, kind='matnode', path=x['path'], idx=x['idx'], a=a, b=b))
comp = dump['scene']['compositor_nodes']['anim']['fcurves'][0]
for a, b in comp['intervals']:
    ints.append(dict(owner='compositor Mix Fac', kind='compositor', path=comp['path'], idx=comp['idx'], a=a, b=b))
print('intervals', len(ints), 'clear', len(clear),
      'by path', dict(collections.Counter(i['path'] for i in ints)),
      'by kind', dict(collections.Counter(i['kind'] for i in ints)))

allnames = sorted(list(objs)+list(dump['materials']), key=len, reverse=True)
def drivers(r):
    if r['id'] in MANUAL: return list(MANUAL[r['id']])
    hits = [n for n in allnames if n in r['driver']]
    return [n for n in hits if not any(n != m and n in m for m in hits)]
ROW_EXP = {r['id']: expand(drivers(r)) for r in inv['animation_rows']}
byid = {r['id']: r for r in inv['animation_rows']}
def fr(r): return r.get('fix1') or r['final']
def ov(it, f): return it['a'] <= f[1] and it['b'] >= f[0]
def chan(it): return 'matnode' if it['kind']=='matnode' else it['path']

apply_log = json.load(open(P+'unit2-ravi-v1/logs/apply_u2v1.json'))
EXIT_GROUPS = apply_log['exits']; EXIT_EXP = [expand(e['assets']) for e in EXIT_GROUPS]
FLIGHTS = list(apply_log['flights'])
def fexp(a):
    par = objs[a]['parent']
    return expand([par] if a.startswith('ID | print') and par else [a])
FLIGHT_EXP = {a: fexp(a) for a in FLIGHTS}
FEND = {}
for r in inv['animation_rows']:
    if r['layer']=='label' or r['id'] in ('U2-14','U2-19','U2-70'):
        for a in FLIGHTS:
            if a in ROW_EXP[r['id']]: FEND[a] = max(FEND.get(a,0), fr(r)[1])

SKIP = ('U2-99','U2-100','U2-101','U2-102','U2-104')
def rows_for(it, channel_strict=False):
    got = []
    for r in inv['animation_rows']:
        if r['layer']=='timing' or r['id'] in SKIP: continue
        if it['owner'] in ROW_EXP[r['id']] and ov(it, fr(r)):
            if channel_strict and chan(it) not in claimed(r): continue
            got.append(r['id'])
    if it['kind']=='compositor': got.append('U2-101')
    if it['path']=='hide_render':
        for rid, gi in EXIT_ROW.items():
            if it['owner'] in EXIT_EXP[gi] and it['a'] > fr(byid[rid])[1]: got.append('U2-99')
    if it['path']=='location':
        for a in FLIGHTS:
            if it['owner'] in FLIGHT_EXP[a] and a in FEND and FEND[a] < it['a'] <= FEND[a]+25:
                got.append('U2-102')
    return sorted(set(got))

unc = [i for i in ints if not rows_for(i)]
print('backward as-built uncovered', len(unc))
unc_cs = [i for i in ints if not rows_for(i, channel_strict=True)]
print('backward CHANNEL-STRICT uncovered', len(unc_cs),
      'by path', dict(collections.Counter(i['path'] for i in unc_cs)))
for i in unc_cs[:15]: print('  cs-unc', i, 'as-built rows', rows_for(i))

# construction scope distances
d99 = []
for it in ints:
    if it['path']=='hide_render':
        for rid, gi in EXIT_ROW.items():
            if it['owner'] in EXIT_EXP[gi] and it['a'] > fr(byid[rid])[1]:
                d99.append((it['a']-fr(byid[rid])[1], rid, it['owner'], it['a'], it['b']))
print('U2-99 scope hits', len(d99), 'per exit row', dict(collections.Counter(d[1] for d in d99)),
      'distance a-row_end min/max', min(d[0] for d in d99), max(d[0] for d in d99))
print('  farthest', sorted(d99)[-5:])
d102 = []
for it in ints:
    if it['path']=='location':
        for a in FLIGHTS:
            if it['owner'] in FLIGHT_EXP[a] and a in FEND and FEND[a] < it['a'] <= FEND[a]+25:
                d102.append((it['a']-FEND[a], a, it['owner'], it['a'], it['b']))
print('U2-102 scope hits', len(d102), 'distance min/max', min(d[0] for d in d102), max(d[0] for d in d102))

# fake probes
listed = set().union(*ROW_EXP.values()) if ROW_EXP else set()
unlisted = [n for n in objs if n not in listed and not n.startswith('Clear plate')]
print('objects in no row expansion (non-Clear):', len(unlisted), unlisted[:10])
fakes = [
 ('unlisted real object', dict(owner=unlisted[0], kind='object', path='scale', idx=0, a=100, b=110)),
 ('wrong channel inside a row (hide_viewport on U2-03 driver)', None),
 ('hide_render on exit identity far after exit (a=2700)', None),
 ('location on flight identity at row_end+26', None),
 ('location on flight identity at row_end+25', None),
 ('hide_render on non-exit identity after exit rows', None),
]
r3 = byid['U2-03']; d3 = drivers(r3)[0]
fakes[1] = (fakes[1][0], dict(owner=d3, kind='object', path='hide_viewport', idx=0, a=fr(r3)[0], b=fr(r3)[1]))
ex0 = EXIT_GROUPS[0]['assets'][0]
fakes[2] = (fakes[2][0], dict(owner=ex0, kind='object', path='hide_render', idx=0, a=2700, b=2700))
a0 = FLIGHTS[0]
fakes[3] = (fakes[3][0], dict(owner=a0, kind='object', path='location', idx=0, a=FEND[a0]+26, b=FEND[a0]+30))
fakes[4] = (fakes[4][0], dict(owner=a0, kind='object', path='location', idx=0, a=FEND[a0]+25, b=FEND[a0]+30))
fakes[5] = (fakes[5][0], dict(owner=unlisted[0], kind='object', path='hide_render', idx=0, a=2700, b=2700))
for name, f in fakes:
    print('FAKE', name, f['owner'], f['path'], f['a'], '->', rows_for(f), '| channel-strict ->', rows_for(f, True))

# forward shift metric recompute + MANUAL validity
bad_manual = [(rid, n) for rid, ns_ in MANUAL.items() for n in ns_ if n not in objs and n not in dump['materials']]
print('MANUAL names not in dump:', bad_manual)
shift = []
for r in inv['animation_rows']:
    if r['layer']=='timing' or r['id'] in SKIP: continue
    f = fr(r); ch = claimed(r)
    if any(i['owner'] in ROW_EXP[r['id']] and chan(i) in ch and ov(i, [f[0]+30, f[1]+30]) for i in ints):
        shift.append(r['id'])
print('shift+30 still pass recomputed', len(shift), 'matches JSON', shift == conf['trace']['shift30_still_pass'])
# drivers/NLA in dump?
print('object anim keys sample', collections.Counter(tuple(sorted((o.get('anim') or {}).keys())) for o in dump['objects'] if o.get('anim')))
print('scene keys', sorted(dump['scene'].keys()))
print('rows', len(inv['animation_rows']), 'items', len(inv['items']),
      'row verdicts', dict(collections.Counter(r.get('verdict') for r in inv['animation_rows'])))

print('\n--- channel-strict uncovered grouped ---')
grp = collections.Counter()
for i in unc_cs:
    grp[(tuple(rows_for(i)), i['path'], i['a'], i['b'])] += 1
for k, v in sorted(grp.items(), key=lambda kv: kv[0][2]):
    r = byid[k[0][0]] if k[0] else None
    print(v, k, '| row:', r['layer'], fr(r), r['what'][:70], '| driver:', r['driver'][:90])

# timing rows: all 6, shift +-30 must fail (recompute still runs from dm)
import numpy as np
dm = np.load(P+'unit2-inventory/pacing/work/u2-dmean.npy')
moving = dm > 0.02
runs, a = [], None
for i, m in enumerate(moving):
    if not m and a is None: a = i
    if m and a is not None: runs.append([a+2, i+1]); a = None
if a is not None: runs.append([a+2, len(moving)+1])
TS = ns['TIMING_STILLS']
def tok(rid, f):
    spans = TS[rid]
    if any(s not in runs for s in spans): return False
    if f[0] < spans[0][0]-2 or f[1] > spans[-1][1]+2: return False
    seg = dm[f[0]-1:f[1]-1]
    return float((seg<=0.02).mean()) >= 0.92 and int((seg>0.02).sum()) <= 2
for rid in TS:
    f = byid[rid]['final']
    print('TIMING', rid, f, 'ok', tok(rid,f), '+30', tok(rid,[f[0]+30,f[1]+30]), '-30', tok(rid,[f[0]-30,f[1]-30]))

# proposed right-way backward: channel in claimed U explicit overrides;
# hide_render only as boundary toggle (a within 2 of row start/end);
# U2-99 bounded a in (row_end, row_end+25]
OVERRIDE = {'U2-42': {'scale'}, 'U2-70': {'scale'}, 'U2-86': {'scale'}}
def rows_rw(it):
    got = []
    for r in inv['animation_rows']:
        if r['layer']=='timing' or r['id'] in SKIP: continue
        if it['owner'] not in ROW_EXP[r['id']] or not ov(it, fr(r)): continue
        ch = claimed(r) | OVERRIDE.get(r['id'], set())
        if chan(it) in ch: got.append(r['id'])
        elif it['path']=='hide_render' and (abs(it['a']-fr(r)[0])<=2 or abs(it['a']-fr(r)[1])<=2):
            got.append(r['id'])
    if it['kind']=='compositor': got.append('U2-101')
    if it['path']=='hide_render':
        for rid, gi in EXIT_ROW.items():
            if it['owner'] in EXIT_EXP[gi] and fr(byid[rid])[1] < it['a'] <= fr(byid[rid])[1]+25:
                got.append('U2-99')
    if it['path']=='location':
        for a in FLIGHTS:
            if it['owner'] in FLIGHT_EXP[a] and a in FEND and FEND[a] < it['a'] <= FEND[a]+25:
                got.append('U2-102')
    return sorted(set(got))
unc_rw = [i for i in ints if not rows_rw(i)]
print('RIGHT-WAY RULE uncovered', len(unc_rw), unc_rw[:5])
for name, f in fakes:
    print('RW FAKE', name, '->', rows_rw(f))
