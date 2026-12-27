#!/usr/bin/env python3
"""U4-SPEC-FILL-INVENTORY: read-only inventory of unit4-build/dump by U3 spec layer.
Refuses by name on any count/shape mismatch. Never reads ch.f32 values for the
10 unreadable channels (names only, from v3.json 'unreadable')."""
import json, collections, re, sys, os
from pathlib import Path
PROJ = Path(__file__).resolve().parents[2]
D = Path(os.environ.get('U4_DUMP_DIR', PROJ / 'unit4-build/dump'))
def load(n): return json.loads((D/n).read_text())
v3, dump, ex, geom, acc = load('v3.json'), load('dump-v3.json'), load('extras-v3.json'), load('geom-v3.json'), load('v3-acceptance.json')
objs = dump['objects']; names = [o['name'] for o in objs]
def refuse(msg): print('REFUSE:', msg); sys.exit(2)
if len(objs) != 1376: refuse(f'objects {len(objs)} != 1376')
if v3['frames'] != [1, 1962] or v3['n_frames'] != 1962: refuse('frames != 1-1962')
if len(ex['arrows']) != 19: refuse(f"arrows {len(ex['arrows'])} != 19")
if len(ex['tethers']) != 5: refuse(f"tethers {len(ex['tethers'])} != 5")
unread = sorted(v3['unreadable'])
if len(unread) != 10: refuse(f'unreadable {len(unread)} != 10')
if acc['verdict'] != 'PASS': refuse('acceptance not PASS')
keys = v3['keys']; nf, nk = v3['shapes']['pres.u8']
if (nf, nk) != (1962, len(keys)): refuse('pres shape mismatch')
pres = (D/'v3.pres.u8').read_bytes()
if len(pres) != nf*nk: refuse('pres bytes mismatch')
import numpy as np
mw = np.memmap(D/'v3.mw.f32', dtype='<f4', mode='r').reshape(nf, nk, 12)
# drawn = present AND world basis norm > 1e-3 (scale-0 parking is not drawn)
basis = mw[:, :, [0,1,2,4,5,6,8,9,10]].reshape(nf, nk, 3, 3)  # 3 rows x [basis3, trans]
norm = np.sqrt((basis.astype(np.float64)**2).sum(axis=3)).max(axis=2)
pres_np = np.frombuffer(pres, dtype=np.uint8).reshape(nf, nk)
drawn_np = (pres_np > 0) & (norm > 1e-3)
def drawn(name):
    if name not in keys: return None
    i = keys.index(name); fr = np.flatnonzero(drawn_np[:, i]) + 1
    return [int(fr[0]), int(fr[-1]), int(len(fr))] if len(fr) else [None, None, 0]
# primary layer per object (exactly once), U3 INDEX order pattern
SET_COLL = {'01  •  Atelier','02  •  Cherry workbench','03  •  Brush jar'}
def layer(o):
    colls = [c[0] for c in o['collections']]
    if o['type'] in ('CAMERA','LIGHT'): return 'camera'
    if '04  •  B001–02   /   English dictionary' in colls: return 'dictionary_rig'
    if colls and colls[0] in SET_COLL: return 'sets'
    return 'assets'
layers = collections.Counter(layer(o) for o in objs)
assert sum(layers.values()) == 1376
coll = collections.Counter((o['collections'][0][0] if o['collections'] else '(none)') for o in objs)
types = collections.Counter(o['type'] for o in objs)
anim_objs = [o for o in objs if o.get('anim')]
paths = collections.Counter(); nfc = 0; hide_keyed = 0
for o in anim_objs:
    for fc in o['anim']['fcurves']:
        paths[fc['path']] += 1; nfc += 1
        if fc['path'] == 'hide_render': hide_keyed += 1
mat_users = collections.Counter(m for o in objs for m in o['materials'])
chan = v3['channels']
chan_by = collections.Counter(c.rsplit('|',1)[-1] if '|' in c else c for c in chan)
# story elements: name patterns -> first/last drawn (presence), beat by v2 take frames
takes = json.loads((PROJ/'unit4-ravi-v2/work/audio/u4-v2.json').read_text())['takes']
def beat(f):
    b = None
    for t in takes:
        if f >= t['v2_frame']: b = t['id']
    return b
ELEMENTS = {
 'tray surface (B008)': r'^B008 \| Tray',
 'Z/speed axis (B036+spindle+head)': r'^(B036 \| Speed (axis|heading|study)|Spindle \||Arrowhead$)',
 'speed-reference grid (B037 lines)': r'^B037 \| (Parallel|Fulcrum|Brass stud|Suspended)',
 'readout third slot': r'^Third slot \|',
 '13 boat arrows (Shaft/Vector)': r'^(Shaft|Vector) \|',
 'arrowheads (extras 19)': r'^Arrowhead',
 'leaders/tethers': r'^(Leader|B035 \| (Tether|Copper line))',
 'word labels (13)': r'^Word \|',
 'photo (B040)': r'^(B040|Photo \|)',
 'register SIZE/HISTORY/SPEED': r'^(Coordinate register|Register jaw|B045 \|)',
 'fourth slot': r'^(B046|Indicator \| FOURTH)',
 'trial direction': r'^(B047|Trial \|)',
 'CRT/terminal': r'^CRT \|',
 'dictionary': r'^Dictionary \|',
 'LANGUAGE MODELS sign': r'LANGUAGE MODELS',
 'clear plates (dissolve, not evaluated)': r'^Clear plate \|',
 'echo (unreadable bevels)': r'^Echo \|',
 'inside-computer (B048)': r'^B048',
}
elements = {}
for label, pat in ELEMENTS.items():
    ms = [n for n in names if re.search(pat, n)]
    spans = [drawn(n) for n in ms]; spans = [s for s in spans if s and s[0]]
    pspans = []
    for n in ms:
        if n in keys:
            fr = np.flatnonzero(pres_np[:, keys.index(n)]) + 1
            if len(fr): pspans.append([int(fr[0]), int(fr[-1])])
    elements[label] = {'objects': len(ms), 'names': ms, 'drawn_by_name': {n: drawn(n) for n in ms},
        'first_drawn': min((s[0] for s in spans), default=None),
        'last_drawn': max((s[1] for s in spans), default=None),
        'presence_span': [min((s[0] for s in pspans), default=None), max((s[1] for s in pspans), default=None)]}
    elements[label]['beat_at_first'] = beat(elements[label]['first_drawn']) if elements[label]['first_drawn'] else None
out = {
 'reference': {'blend': v3['source'], 'sha256': v3['sha256_before'], 'frames': v3['frames'],
   'acceptance': acc['verdict'], 'scene': dump['scene']['name']},
 'counts': dump['counts'], 'eval_keys': len(keys), 'channels': len(chan),
 'not_evaluated': len(v3['not_evaluated']),
 'primary_layers': dict(layers), 'collections_first': dict(coll.most_common()),
 'types': dict(types), 'animated_objects': len(anim_objs), 'fcurves': nfc,
 'fcurve_paths': dict(paths.most_common()), 'hide_render_keyed': hide_keyed,
 'materials_declared': len(dump['materials']), 'materials_used': len(mat_users),
 'channel_kinds_top': dict(chan_by.most_common(12)),
 'arrows': {n: {'parent': a['parent'], 'animated': a['animated'], 'drawn': drawn(n)} for n, a in ex['arrows'].items()},
 'tethers': {n: {'parent': t['parent'], 'drawn': drawn(n)} for n, t in ex['tethers'].items()},
 'tethers_missing_rig': ex['missing'], 'tethers_note': ex['note'],
 'tray_surfaces': list(geom['surfaces'].keys()),
 'unreadable_never_read': unread, 'elements': elements,
 'takes_v2': takes,
}
Path(__file__).with_name('inventory.json').write_text(json.dumps(out, indent=1))
print(json.dumps({k: out[k] for k in ('counts','eval_keys','channels','not_evaluated','primary_layers',
  'animated_objects','fcurves','hide_render_keyed','materials_declared','materials_used','tray_surfaces')}, indent=1))
print('collections', dict(coll.most_common()))
print('paths', dict(paths.most_common()))
for k, e in elements.items(): print(k, e['objects'], e['first_drawn'], e['last_drawn'], e['beat_at_first'])
print('ALL PASS')
