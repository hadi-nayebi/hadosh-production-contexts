"""REV-U1-SCALEHIDE proof (plain Python, no Blender).

Finds every Unit 1 object FIX1 hides by keying scale to 1e-4 ("present but scaled away"), computes the frames
where it is absent (own or any ancestor's scale at the 1e-4 hidden value), and writes the corrected spec:
hide_render keys (CONSTANT) on every renderable object in each hidden hierarchy for exactly those frames.
Scale keys are untouched (grow-from-3%-dot and shrink-away motion stay as authored / as the arc specs give them).

Checks:
 1. predicted absent set == objects whose dumped world scale is at the hidden value, on every frame of
    unit1-build/proof/dump-fix1-dict.json (15 frames, in motion) and unit1-fix2/proof/dump-fix1.json (6 frames);
 2. no visible (>= 3 % dot) frame is ever marked hidden (no picture loss);
 3. projected size of every hidden object while hidden is sub-pixel (upper bound, camera from FIX1 keys),
    so switching it out of the render changes no visible pixel beyond filter noise.
Sign: U1-ARC-SIGN.json supersedes FIX1 for 'B007 | On the back bench' (no shrink at f1136).
Usage: python3 unit1-build/rev_scalehide.py  -> writes unit1-build/spec/u1-hide-render.json + proof json.
"""
import json, math, os, sys
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
from sparse_keys import eval_fcurve

HID = 1e-4
TOL = 1e-6                      # hidden test: scale <= 1e-4 + 1e-6
FR = range(1, 1357)
K = json.load(open(os.path.join(ROOT, 'unit1-fix2/keys-FIX1.json')))
INV = {o['name']: o for o in json.load(open(os.path.join(ROOT, 'unit1-inventory/inv_method/dump-FIX1.json')))['objects']}
SIGN = json.load(open(os.path.join(ROOT, 'unit1-fix2/spec/U1-ARC-SIGN.json')))
EXT = {0: 'CONSTANT', 1: 'LINEAR'}


def scale_curves(name):
    if name == SIGN['object']:
        ch = {c['index']: c for c in SIGN['channels'] if c['path'] == 'scale'}
        if ch:
            return {i: (c['keys'], c.get('extrapolation', 'CONSTANT')) for i, c in ch.items()}
    act = K['object_action'].get(name)
    out = {}
    for fc in K['actions'].get(act, []) if act else []:
        if fc['path'] == 'scale':
            out[fc['index']] = (fc['keys'], EXT.get(fc.get('extend', 0), 'CONSTANT'))
    return out


def own_scale(name, f):
    cs = scale_curves(name)
    rest = INV[name]['scale']
    return max(abs(eval_fcurve(cs[i][0], f, cs[i][1])) if i in cs else abs(rest[i]) for i in range(3))


parent = {n: o.get('parent') for n, o in INV.items()}
kids = {}
for n, p in parent.items():
    if p:
        kids.setdefault(p, []).append(n)

roots = sorted(n for n in INV if scale_curves(n) and
               min(min(k['co'][1] for k in c[0]) for c in scale_curves(n).values()) <= HID + TOL)
own_hidden = {n: {f for f in FR if own_scale(n, f) <= HID + TOL} for n in roots}


def ancestors(n):
    while parent.get(n):
        n = parent[n]
        yield n


def absent(n):
    s = set(own_hidden.get(n, set()))
    for a in ancestors(n):
        s |= own_hidden.get(a, set())
    return s


def descendants(n):
    for c in kids.get(n, []):
        yield c
        yield from descendants(c)


hier = {}
for r in roots:
    if any(a in roots for a in ancestors(r)):
        continue                         # covered by a hidden ancestor's hierarchy (own frames merged below)
    hier[r] = [r] + list(descendants(r))
render_types = {'MESH', 'CURVE', 'FONT', 'SURFACE', 'META', 'GPENCIL', 'CURVES', 'POINTCLOUD', 'VOLUME'}


def runs(frames):
    fs = sorted(frames); out = []
    for f in fs:
        if out and f == out[-1][1] + 1:
            out[-1][1] = f
        else:
            out.append([f, f])
    return out


spec = {'job': 'REV-U1-SCALEHIDE', 'method': (
    'Absent = not rendered: Object > Visibility > Show in Renders (hide_render) keyed with CONSTANT interpolation '
    'on every renderable object of the hierarchy for the frames FIX1 held it at scale 1e-4 (visibility is not '
    'inherited through parenting, so each object gets its own channel). Scale keys stay for the visible '
    'grow/shrink motion. Blender 4.3 manual Object Properties > Visibility; bpy.types.Object.hide_render (animatable).'),
    'builder_call': 'kit.sparse_keys.apply_spec_channels(obj, entry)  # hide_render fcurve, CONSTANT keys',
    'note': 'hide_render only (not hide_viewport): viewport depsgraph and kit/eval_state dumps keep every object, '
            'so evaluated-equality proofs vs FIX1 still compare all objects; gate reader honours keyed hide_render.',
    'objects': {}}
obj_runs = {}
for r, members in hier.items():
    for n in members:
        if INV[n]['type'] not in render_types:
            continue
        a = absent(n)
        if not a:
            continue
        rr = runs(a)
        keys = []
        for lo, hi in rr:
            if lo > 1 or not keys:
                keys.append({'co': [float(lo), 1.0], 'ipo': 'CONSTANT'})
            if hi < 1356:
                keys.append({'co': [float(hi + 1), 0.0], 'ipo': 'CONSTANT'})
        if rr[0][0] > 1:
            keys.insert(0, {'co': [1.0, 0.0], 'ipo': 'CONSTANT'})
        spec['objects'][n] = {'root': r, 'channels': [{'path': 'hide_render', 'index': 0,
                                                     'extrapolation': 'CONSTANT', 'keys': keys}],
                              'hidden_runs': rr}
        obj_runs[n] = a

# ---- check 1/2 against both dumps (world scale from matrix columns)
def wscale(mw):
    return max(math.sqrt(sum(mw[r][c] ** 2 for r in range(3))) for c in range(3))

fails, checked = [], 0
for p in ('unit1-build/proof/dump-fix1-dict.json', 'unit1-fix2/proof/dump-fix1.json'):
    D = json.load(open(os.path.join(ROOT, p)))
    for fs, v in D['per_frame'].items():
        f = int(fs)
        for n in obj_runs:
            o = v['objects'].get(n)
            if not o:
                continue
            checked += 1
            ws = wscale(o['mw']); rest = max(abs(x) for x in INV[n]['scale']) or 1.0
            hid_dump = ws <= (HID + TOL) * max(1.0, rest) * 1.5
            if (f in obj_runs[n]) != hid_dump:
                # FIX1 sign shrink 1123-1136 is intentionally removed by U1-ARC-SIGN: dump shows hidden, spec not
                if not (f >= 1123 and any(a == SIGN['object'] for a in [n] + list(ancestors(n)))):
                    fails.append((p, f, n, ws, f in obj_runs[n]))
# visible frames never hidden: own scale >= 3 % dot whenever not absent is implied; assert no absent frame has
# any ancestor-chain scale above 1e-4
for n, a in obj_runs.items():
    for f in a:
        chain = [n] + list(ancestors(n))
        if min(own_scale(x, f) if scale_curves(x) else 1.0 for x in chain) > HID + TOL:
            fails.append(('visible marked hidden', n, f))

# ---- check 3: sub-pixel bound
cam = next(n for n in K['object_action'] if n.startswith('Camera'))
cfc = {(fc['path'], fc['index']): fc for fc in K['actions'][K['object_action'][cam]]}
lens, sensor, W = 35.0, 36.0, 1280
def camloc(f):
    return [eval_fcurve(cfc[('location', i)]['keys'], f) for i in range(3)]
MAXDIM = 3.0   # conservative: largest Unit 1 prop (bench sign ~1.5 u, prompt card ~1 u)
worst = 0.0
for n, a in obj_runs.items():
    wl = INV[n]['world_loc']
    for f in sorted(a)[::7] + [max(a)]:
        c = camloc(f); dist = math.dist(c, wl)
        chain_scale = min(own_scale(x, f) if scale_curves(x) else 1.0 for x in [n] + list(ancestors(n)))
        px = MAXDIM * chain_scale * max(abs(s) for s in INV[n]['scale']) * (W * lens / sensor) / max(dist, 0.5)
        worst = max(worst, px)

proof = dict(roots=roots, hierarchies=len(hier), objects_with_hide_keys=len(spec['objects']),
             hide_keys=sum(len(e['channels'][0]['keys']) for e in spec['objects'].values()),
             dump_checks=checked, fails=fails[:30], n_fails=len(fails),
             worst_hidden_projected_px_upper_bound=round(worst, 4))
proof['result'] = 'PASS' if not fails and worst < 0.5 else 'FAIL'
SP = os.path.join(ROOT, 'unit1-build/spec/u1-hide-render.json')
if os.path.exists(SP):
    old = json.load(open(SP))
    if 'builder_mapping' in old:
        spec['builder_mapping'] = old['builder_mapping']   # hand-written mapping notes survive reruns
json.dump(spec, open(SP, 'w'), indent=1)
json.dump(proof, open(os.path.join(ROOT, 'unit1-build/proof/rev-scalehide-proof.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in proof.items() if k != 'roots'}, indent=1))
print('roots', len(roots), roots)
print('REV-U1-SCALEHIDE PROOF', proof['result'])
