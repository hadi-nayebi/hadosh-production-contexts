"""Independent probe REV-U6-SPEC-FILL-C2. From PROJ: python3 work/rev-u6-spec-fill-c2/probe.py"""
import json, re, sys
sys.path.insert(0, 'kit')
import asset_place
load = lambda p: json.load(open(p))
SPEC = 'unit6-build/spec-pending/spec-full-2323'; PEND = SPEC + '-pending'
lay = load(SPEC + '/layout.json'); objs = set(lay['objects'])
ex = {k: set(v) for k, v in lay['excluded'].items() if isinstance(v, list)}
dump = load('unit6-build/dump/dump-v5g.json'); dnames = {o['name'] for o in dump['objects']}
decl = set(objs)
for v in ex.values(): decl |= v
assert dnames - decl == {'Camera \u2022 continuous'}, dnames - decl
assert not decl - dnames
print('census partition exact: 243 library + 112+60+48+28+9 excluded + camera = 501, no overlaps',
      all(not (ex[a] & ex[b]) for a in ex for b in ex if a < b))
hide = load(SPEC + '/u6-hide-render.json')['objects']
first = {n: (h['runs'][0][0] if h['runs'] else None) for n, h in hide.items()}
print('first drawn <=1319:', sum(1 for f in first.values() if f and f <= 1319),
      '>1319:', sum(1 for f in first.values() if f and f > 1319),
      'never:', [n for n, f in first.items() if f is None])
# MF3 story order: every house/home library object (unseen-spelling census, case-insens)
hh = [n for n in objs if re.search(r'house|home', n, re.I) and 'houseboat' not in n.lower()]
early = [(n, first[n]) for n in hh if first[n] is not None and first[n] < 1892]
print('house/home library objects (excl houseboat):', len(hh), 'drawn before GEN 1892:', early)
arr = load(PEND + '/u6-arrows-pending.json')
print('later arrows:', [(i['id'], i['drawn_runs'][0][0]) for i in arr['later_arrows']['items']])
# camera rig verbatim + extent
lc, sc = load('unit6-build/spec/camera.json'), load(SPEC + '/camera.json')
def maxframe(o):
    m = 0
    if isinstance(o, dict):
        if isinstance(o.get('co'), list) and o['co']: m = max(m, o['co'][0])
        for v in o.values(): m = max(m, maxframe(v))
    elif isinstance(o, list):
        for v in o: m = max(m, maxframe(v))
    return m
print('rig verbatim vs live:', lc['rig'] == sc['rig'], 'rig max key frame:', maxframe(sc['rig']))
# staged facing declaration against the landed kit route (KIT-TEXT-FACING)
face = load(PEND + '/u6-facing.json'); anim = load(SPEC + '/anim.json')
names = asset_place.facing_plan(face, lay['objects'], anim)
print('facing_plan(staged declaration) ok:', names)
print('facing file in staged spec dir (builder reads spec/*-facing.json):',
      asset_place.facing_layer_name(SPEC))
# C1+C2 anim continuity vs live: only scope-end 1319 keys differ
la = load('unit6-build/spec/anim.json')
key = lambda r: (r['owner'], r['path'], r['index'])
lm = {key(r): r for r in la['channels']}; sm = {key(r): r for r in anim['channels']}
real = 0
for k in lm:
    lk = [tuple(x['co']) for x in lm[k]['keys'] if x['co'][0] <= 1319]
    sk = [tuple(x['co']) for x in sm[k]['keys'] if x['co'][0] <= 1319]
    if lk != sk and not (lk[:-1] == sk and lk[-1][0] == 1319): real += 1
print('live C1+C2 channels:', len(lm), 'real key diffs <=1319 (excl scope-end key):', real)
# unseen plant: a house spelling check_fill's prefixes miss
plant = 'House fan blade 00'
print('unseen plant %r: check_fill house prefixes match=%s, census regex match=%s'
      % (plant, plant.startswith('Home pin ') or plant.startswith('House mean point'),
         bool(re.search(r'house|home', plant, re.I))))
