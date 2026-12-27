import json, os, sys
import numpy as np
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
os.chdir(ROOT); sys.path.insert(0, 'kit')
import sparse_keys as S
J = lambda p: json.load(open(p))
inv = J('unit6-build/dump/dump-v5g.json'); ev = J('unit6-build/dump/v5g.json')
objs = {o['name']: o for o in inv['objects']}; K = ev['keys']; ki = {n: i for i, n in enumerate(K)}
F1, NK = 2346, len(K)
mw = np.fromfile('unit6-build/dump/v5g.mw.f32', np.float32).reshape(F1, NK, 3, 4).astype(np.float64)
col = np.fromfile('unit6-build/dump/v5g.col.f32', np.float32).reshape(F1, NK, 4).astype(np.float64)
pres = np.fromfile('unit6-build/dump/v5g.pres.u8', np.uint8).reshape(F1, NK)
VIS = (pres > 0) & (col[:, :, 3] > 0.01)
mb = J('work/u6-gen-inputs/retime.json')['map_B']
edits = [(i['insert_after'], i['frames']) for i in mb['inserts']] + [(c['remove'][0]-1, -c['frames']) for c in mb['cuts']]
def W(f):  # independent remap: inserts after f shift later frames; cuts remove span
    g = f
    for at, n in sorted(edits):
        if n > 0 and f > at: g += n
        if n < 0 and f > at: g += n
    return g
removed = set()
for c in mb['cuts']: removed.update(range(c['remove'][0], c['remove'][1]+1))
G1 = W(F1); GEN2SRC = np.zeros(G1+1, int)
for f in range(1, F1+1):
    if f not in removed: GEN2SRC[W(f)] = f
for g in range(1, G1+1):
    if GEN2SRC[g] == 0: GEN2SRC[g] = GEN2SRC[g-1]
print('GEN frames', G1, 'house GEN W(1927)', W(1927), 'cuts', sum(c['frames'] for c in mb['cuts']),
      'inserts', sum(i['frames'] for i in mb['inserts']))
END = 1319; GV = GEN2SRC[1:END+1]-1
def gvis(n): return VIS[GV, ki[n]]
def runs(v):
    out, s = [], None
    for g, x in enumerate(v, 1):
        if x and s is None: s = g
        if not x and s is not None: out.append([s, g-1]); s = None
    if s is not None: out.append([s, len(v)])
    return out
spec = lambda n: J('unit6-build/spec/' + n)
lay, anim, hide = spec('layout.json'), spec('anim.json'), spec('u6-hide-render.json')['objects']
sets = spec('sets.json'); kept = list(lay['objects'])
print('census total', len(objs), 'kept', len(kept),
      {k: len(v) for k, v in lay['excluded'].items() if isinstance(v, list)},
      'sum', len(kept)+sum(len(v) for v in lay['excluded'].values() if isinstance(v, list))+1)
# hub: shaft origins over frames
shafts = sorted(n for n in objs if n.startswith('Shaft | '))
for fr in (1, 100, 350, 700, 1319):
    src = GEN2SRC[fr]-1; pts = mw[src, [ki[n] for n in shafts], :, 3]
    print('hub GEN', fr, 'spread', float(np.abs(pts-pts.mean(0)).max()), 'mean', np.round(pts.mean(0), 9).tolist())
print('sets hub', sets['hubs'], 'grid', [(g['appear'], g['leave'], g['hub'], g['z_axis']) for g in sets['grids']])
# hide runs + layout rest vs dump
bad_hide = [n for n in kept if hide[n]['runs'] != runs(gvis(n))]
print('hide runs mismatch', bad_hide)
worst_rest = 0.0
for n in kept:
    first = int(np.flatnonzero(gvis(n))[0])
    worst_rest = max(worst_rest, float(np.abs(np.array(lay['objects'][n]['loc']) - mw[GV[first], ki[n], :, 3]).max()))
print('layout rest loc worst err', worst_rest)
# anim location/color/scale evaluated vs dump on drawn frames (MF5 grow labels excluded scale/alpha in window)
grow = anim.get('label_growth', {})
worst = {'location': 0, 'color': 0, 'scale': 0}
for c in anim['channels'] + anim['static']:
    if c['path'] not in worst: continue
    n, idx = c['owner'], c['index']; vis = gvis(n)
    if c.get('keys'): vals = np.array([S.eval_fcurve(c['keys'], float(g)) for g in range(1, END+1)])
    else: vals = np.full(END, c['value'])
    if c['path'] == 'location': ref = mw[GV, ki[n], idx, 3]
    elif c['path'] == 'color': ref = col[GV, ki[n], idx]
    else: ref = np.linalg.norm(mw[GV, ki[n], :, :3], axis=1)[:, idx]
    mask = vis.copy()
    if n in grow and c['path'] in ('scale', 'color'):
        mask[grow[n]['launch']-1:grow[n]['apex']] = False
    if mask.any(): worst[c['path']] = max(worst[c['path']], float(np.abs(vals[mask]-ref[mask]).max()))
print('anim vs dump worst drawn err', worst)
print('max keys/channel', max(len(c['keys']) for c in anim['channels']),
      'channels', len(anim['channels']), 'static', len(anim['static']))
# leaders / house / pending drawn in scope
print('leaders in layout', [n for n in lay['excluded']['leader_removed'] if n in lay['objects']])
later = lay['excluded']['later_chunk']
print('later house/home names', [n for n in later if 'house' in n.lower() or 'home' in n.lower()][:20],
      'count', sum(1 for n in later if 'house' in n.lower() or 'home' in n.lower()))
for cls in ('kit_arrow', 'axis_dash', 'arc', 'light_sweep'):
    names = lay['excluded'][cls]
    drawn_c1 = sum(1 for n in names if VIS[GEN2SRC[1:703]-1, ki[n]].any())
    drawn_c2 = sum(1 for n in names if gvis(n).any())
    print(cls, len(names), 'drawn GEN1-702', drawn_c1, 'drawn GEN1-1319', drawn_c2)
# camera reference move vs rig dolly
cam = [o['name'] for o in inv['objects'] if o['type'] == 'CAMERA'][0]
cp = mw[GV, ki[cam], :, 3]; move = np.flatnonzero(np.abs(np.diff(cp, axis=0)).max(axis=1) > 1e-9)
print('camera move GEN frames', int(move[0])+2, int(move[-1])+2, 'rig dolly',
      [(k['co'][0], k['co'][1]) for k in spec('camera.json')['rig']['dolly_keys']])
# TODO owners vs register
jobs = {j['id']: j.get('status') for j in J(os.path.expanduser(
    '~/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json'))['jobs']}
for line in open('unit6-build/spec/TODO-FILL.tsv'):
    p, note, owner = line.rstrip('\n').split('\t')
    print('TODO owner', owner, jobs.get(owner, 'NOT IN REGISTER'), p[:60])
