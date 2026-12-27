#!/usr/bin/env python3
"""REV-U4-KIT-TIPZ independent probe: head-dump vs H(t) from DEFINITION only,
live census, unseen hostile plants. No builder model imported for H(t)."""
import copy, json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import arrow_layer as AL

spec = os.path.join(ROOT, 'work/u4-kit-tipz/spec-copy')
arrows = json.load(open(os.path.join(spec, 'arrows.json')))
boats = {b['boat']: b for b in json.load(open(os.path.join(spec, 'boats_map.json')))['boats']}
anim = json.load(open(os.path.join(spec, 'anim.json')))
chans = anim['channels'] + anim['static']
dump = json.load(open(os.path.join(ROOT, 'work/u4-kit-tipz/head-dump.json')))
# head_len declared in DEFINITION derived / compare log: standard 0.153 x shrink
SHRINK = {'houseboat': 0.627, 'speedboat': 0.627, 'cutter': 0.627, 'canoe': 0.826, 'kayak': 0.826}
HUB = (0.1, -0.58, 0.1442)

def eval_curve(keys, f):
    """Own F-curve eval: CONSTANT extrapolation; LINEAR/CONSTANT/BEZIER(cubic hermite
    via handles, Blender-style segment solve by bisection on x)."""
    ks = sorted(keys, key=lambda k: k['co'][0])
    if f <= ks[0]['co'][0]: return ks[0]['co'][1]
    if f >= ks[-1]['co'][0]: return ks[-1]['co'][1]
    for a, b in zip(ks, ks[1:]):
        if a['co'][0] <= f <= b['co'][0]:
            ipo = a.get('ipo', 'BEZIER')
            if ipo == 'CONSTANT': return a['co'][1]
            if ipo == 'LINEAR':
                t = (f - a['co'][0]) / (b['co'][0] - a['co'][0])
                return a['co'][1] + t * (b['co'][1] - a['co'][1])
            p0, p1 = a['co'], a.get('hr', a['co'])
            p2, p3 = b.get('hl', b['co']), b['co']
            lo, hi = 0.0, 1.0
            for _ in range(60):
                t = (lo + hi) / 2
                x = ((1-t)**3*p0[0] + 3*(1-t)**2*t*p1[0] + 3*(1-t)*t*t*p2[0] + t**3*p3[0])
                if x < f: lo = t
                else: hi = t
            t = (lo + hi) / 2
            return ((1-t)**3*p0[1] + 3*(1-t)**2*t*p1[1] + 3*(1-t)*t*t*p2[1] + t**3*p3[1])
    raise AssertionError(f)

def interp(keys, f):
    if f <= keys[0][0]: return keys[0][1]
    if f >= keys[-1][0]: return keys[-1][1]
    for (f0, z0), (f1, z1) in zip(keys, keys[1:]):
        if f0 <= f <= f1: return z0 + (z1 - z0) * (f - f0) / (f1 - f0)

items = [i for i in arrows['map_arrows']['items'] if 'head_z' in i]
print('census head_z items', len(items))
rig_owners = set()
for i in items:
    for role in ('Vector', 'Length', 'Shaft', 'Head', 'Arrowhead'):
        rig_owners.add('%s | %s' % (role, i['id']))
mine = [c for c in chans if c.get('owner') in rig_owners]
from collections import Counter
print('census rig channels', len(mine), Counter((c['owner'].split(' | ')[0], c['path'], c['index'],
      'keyed' if c.get('keys') else 'static') for c in mine))
ipos = Counter(k.get('ipo') for c in mine if c.get('keys') for k in c['keys'])
print('census q/length key ipos', ipos)
# schema census: shapes outside claimed set
outside = 0
for i in items:
    hz = i['head_z']
    if set(hz) != {'interpolation', 'keys'} or hz['interpolation'] != 'linear': outside += 1
    for f, z in hz['keys']:
        if not isinstance(f, int) or isinstance(f, bool): outside += 1
print('census schema count_outside', outside)
live = open(os.path.join(ROOT, 'unit4-build/spec/arrows.json')).read()
print('live spec head_z count', live.count('head_z'))

worst = (0.0, None, None)
for i in items:
    b = i['id']
    head_len = 0.153 * SHRINK.get(b, 1.0)
    denom = i['length'] - head_len
    ang = math.radians(boats[b]['angle_deg'])
    dirxy = (math.cos(ang), math.sin(ang))
    qch = [c for c in chans if c['owner'] == 'Head | %s' % b and c['path'] == 'location' and c['index'] == 0]
    lch = [c for c in chans if c['owner'] == 'Length | %s' % b and c['path'] == 'scale' and c['index'] == 0]
    assert len(qch) == len(lch) == 1, b
    pair = max(abs(eval_curve(qch[0]['keys'], f) - eval_curve(lch[0]['keys'], f)) for f in range(1, 1963))
    bw = 0.0; bf = None
    for f in range(1, 1963):
        q = eval_curve(qch[0]['keys'], f) / denom   # s_root=1 census
        H = (HUB[0] + dirxy[0] * q * denom, HUB[1] + dirxy[1] * q * denom,
             interp(i['head_z']['keys'], f))
        got = dump['frames'][str(f)][b]
        err = math.dist(H, got)
        if err > bw: bw, bf = err, f
    print('boat %-10s head_len %.6f pair_err %.3g blender_max_err %.6g at f%d' % (b, head_len, pair, bw, bf))
    if bw > worst[0]: worst = (bw, b, bf)
print('INDEPENDENT HEAD-DUMP max_err %.6g worst %s f%d tol 5e-5 %s' %
      (worst[0], worst[1], worst[2], 'PASS' if worst[0] <= 5e-5 else 'FAIL'))
rig = dump['rig']
print('rig census: modes', Counter(r['root_rotation_mode'] for r in rig.values()),
      'root loc max dev from hub', max(math.dist(r['root_location'], HUB) for r in rig.values()))

# ---- unseen hostile plants (not in builder tests) ----
HUBT = (0.1, -0.58, 0.1442)
DENOM = 0.709 - 0.153 * 0.627
def item():
    return {'id': 'houseboat', 'shaft_d': 0.018, 'length': 0.709, 'surface_z': 0.083,
            'clearance': 0.022827602, 'head': 'standard', 'sizing': 'world',
            'overlap': {'factor': 0.627, 'mode': 'shrink', 'source': 'world_overlap', 'timing': 'static'},
            'material': {'shaft': 'Map | houseboat | line', 'head': 'Map | houseboat | line'},
            'head_z': {'interpolation': 'linear', 'keys': [[1, 0.124], [300, 0.85]]}}
def k(f, v, ipo='LINEAR'):
    return {'co': [f, v], 'hl': [f, v], 'hr': [f, v], 'ipo': ipo, 'h1': 'FREE', 'h2': 'FREE'}
def channels():
    q = [k(1, 0.01), k(60, DENOM)]
    return [{'owner': 'Head | houseboat', 'path': 'location', 'index': 0, 'owner_kind': 'OBJECT', 'extend': 'CONSTANT', 'keys': copy.deepcopy(q)},
            {'owner': 'Length | houseboat', 'path': 'scale', 'index': 0, 'owner_kind': 'OBJECT', 'extend': 'CONSTANT', 'keys': copy.deepcopy(q)},
            {'owner': 'Head | houseboat', 'path': 'location', 'index': 1, 'owner_kind': 'OBJECT', 'keys': None, 'value': 0.0},
            {'owner': 'Head | houseboat', 'path': 'location', 'index': 2, 'owner_kind': 'OBJECT', 'keys': None, 'value': 0.0},
            {'owner': 'Head | houseboat', 'path': 'scale', 'index': 0, 'owner_kind': 'OBJECT', 'keys': None, 'value': 1.0}]
def plan(it=None, chs=None, span=(1, 300)):
    a = {'map_arrows': {'defaults': {'seat': {'surface': 'tray', 'surface_z': 0.083, 'hub_z': 0.1442}, 'sizing': 'world'},
                        'items': [it or item()]}}
    return AL.plan_arrows(a, {'boats': [{'boat': 'houseboat', 'angle_deg': -69.0, 'length': 0.709}]},
                          HUBT, anim=channels() if chs is None else chs, span=span)[0]
def plant(name, fn):
    try:
        fn(); print('PLANT %-46s ACCEPTED' % name)
    except Exception as e:
        print('PLANT %-46s refused: %s' % (name, str(e)[:130]))

def mut_hz(**kw):
    it = item(); it['head_z'].update(kw); return it
def add(ch):
    return channels() + [ch]
def chan(owner, path, index, keys=None, value=None, **extra):
    c = {'owner': owner, 'path': path, 'index': index, 'owner_kind': 'OBJECT', 'extend': 'CONSTANT'}
    if keys is not None: c['keys'] = keys
    if value is not None: c['value'] = value
    c.update(extra); return c

plant("head_z=None explicit", lambda: plan(mut_hz2()) if False else plan({**item(), 'head_z': None}))
plant("head_z keys tuple pairs", lambda: plan(mut_hz(keys=[(1, 0.124), (300, 0.85)])))
plant("head_z z bool True", lambda: plan(mut_hz(keys=[[1, True], [300, 0.85]])))
plant("interpolation 'linear ' trailing space", lambda: plan(mut_hz(interpolation='linear ')))
plant("head_z first key after span start", lambda: plan(mut_hz(keys=[[2, 0.124], [300, 0.85]])))
plant("owner 'head | houseboat' lowercase", lambda: plan(chs=add(chan('head | houseboat', 'location', 0, keys=[k(1, 0.01)]))))
plant("owner 'Head | Houseboat' capital boat", lambda: plan(chs=add(chan('Head | Houseboat', 'location', 0, keys=[k(1, 0.01)]))))
plant("owner 'Head  | houseboat' double space", lambda: plan(chs=add(chan('Head  | houseboat', 'location', 0, keys=[k(1, 0.01)]))))
plant("owner 'Head | houseboat ' trailing space", lambda: plan(chs=add(chan('Head | houseboat ', 'location', 0, keys=[k(1, 0.01)]))))
plant("owner 'Head | houseboat.001' suffix", lambda: plan(chs=add(chan('Head | houseboat.001', 'location', 0, keys=[k(1, 0.01)]))))
plant("owner 'Head | houseboats' longer name", lambda: plan(chs=add(chan('Head | houseboats', 'location', 0, keys=[k(1, 0.01)]))))
plant("path 'location ' trailing space", lambda: plan(chs=add(chan('Head | houseboat', 'location ', 1, keys=[k(1, 0.0)]))))
plant("index '0' string on extra channel", lambda: plan(chs=add(chan('Head | houseboat', 'location', '0', keys=[k(1, 0.01)]))))
plant("index 3 Vector scale", lambda: plan(chs=add(chan('Vector | houseboat', 'scale', 3, value=1.0))))
plant("exact duplicate q channel", lambda: plan(chs=add(channels()[0])))
plant("q ipo 'AUTO'", lambda: plan(chs=[dict(c, keys=[k(1, 0.01, 'AUTO'), k(60, DENOM, 'AUTO')]) if c['index'] == 0 and c['path'] == 'location' else c for c in channels()]))
plant("q key unknown field 'easing'", lambda: plan(chs=[dict(c, keys=[dict(k(1, 0.01), easing='BACK'), k(60, DENOM)]) if c['owner'].startswith('Head') and c['path'] == 'location' and c['index'] == 0 else c for c in channels()]))
plant("static-rest value True (Length scale[1])", lambda: plan(chs=add(chan('Length | houseboat', 'scale', 1, value=True))))
plant("keyed+value both on q", lambda: plan(chs=[dict(c, value=1.0) if c['owner'].startswith('Head') and c['index'] == 0 and c['path'] == 'location' else c for c in channels()]))
plant("extend 'LINEAR' on q", lambda: plan(chs=[dict(c, extend='LINEAR') if c['owner'].startswith('Head') and c['index'] == 0 and c['path'] == 'location' else c for c in channels()]))
plant("owner_kind 'MATERIAL' on q", lambda: plan(chs=[dict(c, owner_kind='MATERIAL') if c['owner'].startswith('Head') and c['index'] == 0 and c['path'] == 'location' else c for c in channels()]))
plant("span reversed (300,1)", lambda: plan(span=(300, 1)))
plant("span float (1.0,300)", lambda: plan(span=(1.0, 300)))
plant("anim channel non-dict entry", lambda: plan(chs=channels() + ['Head | houseboat']))
plant("s_root keyed non-uniform mid-span only", lambda: plan(chs=channels() + [chan('Vector | houseboat', 'scale', i, keys=[k(1, 1.0), k(150, v), k(300, 1.0)]) for i, v in enumerate((1.0, 1.0, 1.5))]))
plant("scale keyed missing h1/h2 (L4 write_keys)", lambda: plan(chs=channels() + [chan('Vector | houseboat', 'scale', i, keys=[{'co': [1, 1.0], 'hl': [1, 1.0], 'hr': [1, 1.0], 'ipo': 'LINEAR'}]) for i in range(3)]))
plant("scale keyed h1='FOO'", lambda: plan(chs=channels() + [chan('Vector | houseboat', 'scale', i, keys=[dict(k(1, 1.0), h1='FOO')]) for i in range(3)]))
plant("q negative making H==hub-ish (dist>0 check)", lambda: plan(chs=[dict(c, keys=[k(1, 0.0), k(60, DENOM)]) if c['index'] == 0 and c.get('keys') else c for c in channels()]))
print('probe done')
