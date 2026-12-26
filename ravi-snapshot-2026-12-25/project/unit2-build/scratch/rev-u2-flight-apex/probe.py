"""REV-U2-FLIGHT-APEX independent probe: own composition + projection from spec
layout/anim (kit sparse_keys eval only), FIX1 keys dump for bounce identity,
evaluated mw dump for landing. No roundtrip code."""
import copy, json, os, sys
import numpy as np
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit')); sys.path.insert(0, os.path.join(ROOT, 'unit2-build'))
import sparse_keys as S, flight_apex as FA
P = lambda *a: os.path.join(ROOT, *a)
lay = json.load(open(P('unit2-build/spec/layout.json')))['objects']
anim = json.load(open(P('unit2-build/spec/anim.json')))
camd = json.load(open(P('unit2-build/spec/camera.json')))
chan = {}
for c in anim['channels']:
    chan.setdefault(c['owner'], {})[(c['path'], c['index'])] = c['keys']
def val(owner, path, idx, f, default):
    k = chan.get(owner, {}).get((path, idx))
    return S.eval_fcurve(k, f, 'CONSTANT') if k else default
def rot(e):
    x, y, z = e
    Rx = np.array([[1,0,0],[0,np.cos(x),-np.sin(x)],[0,np.sin(x),np.cos(x)]])
    Ry = np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]])
    Rz = np.array([[np.cos(z),-np.sin(z),0],[np.sin(z),np.cos(z),0],[0,0,1]])
    return Rz @ Ry @ Rx
def world(name, f):
    o = lay[name]
    loc = [val(name,'location',i,f,o['loc'][i]) for i in range(3)]
    eul = [val(name,'rotation_euler',i,f,o['rot_euler'][i]) for i in range(3)]
    scl = [val(name,'scale',i,f,o['scale'][i]) for i in range(3)]
    M = np.eye(4); M[:3,:3] = rot(eul) @ np.diag(scl); M[:3,3] = loc
    if o.get('parent'):
        return world(o['parent'], f) @ np.array(o['mpi'], float) @ M
    return M
def project(pts, f):
    M = world(camd['object'], f)
    R = M[:3,:3] / np.linalg.norm(M[:3,:3], axis=0)
    fpx = camd['data']['lens'] / camd['data']['sensor'] * 1280
    out = []
    for p in pts:
        rel = (np.asarray(p, float) - M[:3,3]) @ R
        out.append([640 + fpx*rel[0]/-rel[2], 360 - fpx*rel[1]/-rel[2]])
    return np.array(out)
def desc(n):
    out = []
    for k, v in lay.items():
        if v.get('parent') == n: out.append(k); out += desc(k)
    return out
# FIX1 evaluated mw for landing
meta = json.load(open(P('unit2-build/dump/fix1.json')))
names = meta['objects'] if 'objects' in meta else meta.get('names')
print('dump meta keys', list(meta), 'names type', type(names), len(names) if names else None)
mw = np.memmap(P('unit2-build/dump/fix1.mw.f32'), dtype='<f4', mode='r')
print('mw floats', mw.size, 'per frame-obj', mw.size/2748/(len(names) if names else 1))
keys = json.load(open(P('unit2-build/dump/keys-FIX1.json')))
for fl in FA.FLIGHTS:
    L, C, owner = fl['launch'], fl['land'], fl['owner']
    fr = list(range(L, C+1))
    pts = [world(owner, f)[:3,3] for f in fr]
    xy = np.array([project([p], f)[0] for p, f in zip(pts, fr)])
    apex_i = int(xy[:,1].argmin()); rise = xy[0,1] - xy[:,1].min()
    sc = [[val(owner,'scale',i,f,lay[owner]['scale'][i]) for i in range(3)] for f in (L, L+apex_i, C)]
    sub = [owner] + desc(owner)
    top_origin = min(project([world(n, f)[:3,3] for n in sub], f)[:,1].min() for f in fr)
    top_apex = project([world(n, L+apex_i)[:3,3] for n in sub], L+apex_i)[:,1].min()
    # bounce identity: spec keys after land vs FIX1 keys after land (co/hl/hr/ipo), all 6 chans
    bounce_bad = []
    for c in anim['channels']:
        if c['owner'] != owner or c['path'] not in ('location','scale'): continue
        fk = None
        for a, fcs in keys['actions'].items():
            for fc in fcs:
                if a == c['action'] and fc['path'] == c['path'] and fc['index'] == c['index']: fk = fc['keys']
        spec_after = [k for k in c['keys'] if k['co'][0] > C]
        fix_after = [k for k in fk if k['co'][0] > C]
        norm = lambda ks: [(tuple(k['co']), tuple(k['hl']), tuple(k['hr']), k['ipo']) for k in ks]
        if norm(spec_after) != norm(fix_after):
            bounce_bad.append((c['path'], c['index'], len(spec_after), len(fix_after)))
        # landing key co + hr/ipo vs FIX1
        sk = [k for k in c['keys'] if abs(k['co'][0]-C) < 1e-6]
        fkC = [k for k in fk if abs(k['co'][0]-C) < 1e-6]
        if c['path'] == 'location' and sk and fkC:
            if abs(sk[0]['co'][1]-fkC[0]['co'][1]) > 1e-6 or sk[0]['hr'] != fkC[0]['hr'] or sk[0]['ipo'] != fkC[0]['ipo']:
                bounce_bad.append(('landkey', c['index']))
    print('%s %s rise %.1f apex_i %d (rec %d) origin_top_y %.1f subtree_top_origin_y %.1f apex_subtree_top %.1f '
          'scale L/apex/C %s bounce_bad %s x[%.0f,%.0f]' % (
          fl['row'], owner, rise, apex_i, fl['apex_i'], xy[:,1].min(), top_origin, top_apex,
          [[round(v,4) for v in s] for s in sc], bounce_bad, xy[:,0].min(), xy[:,0].max()))
# known-bad: dropped flight / perturbed g through validate_spec (builder's checker)
import roundtrip as RT
layers = {n: json.load(open(P('unit2-build/spec', n + '.json'))) for n in
          ('anim','look','layout','u2-hide-render','assets','camera','render','sound','intended-differences','INDEX','fades','sets')}
layers['intended'] = layers.pop('intended-differences'); layers['hide'] = layers.pop('u2-hide-render')
inv = json.load(open(P('unit2-build/dump/dump-FIX1.json')))
# validate_spec signature check
import inspect; print('validate_spec', inspect.signature(RT.validate_spec))

print('--- part 2: element top at apex (head from unit2-ravi-v1/logs/apply_u2v1.txt, bound_box in Blender), bounce values, known-bad')
HEAD = {'U2-12':137,'U2-38':192,'U2-40':140,'U2-41':132,'U2-60':121,'U2-62':142,'U2-64':197}
for fl in FA.FLIGHTS:
    L, C, owner = fl['launch'], fl['land'], fl['owner']
    fr = list(range(L, C+1))
    xy = np.array([project([world(owner,f)[:3,3]], f)[0] for f in fr])
    sc = np.array([val(owner,'scale',0,f,1.0) for f in fr])
    top = xy[:,1] - HEAD[fl['row']] * sc   # approx: head scales with grow
    print('%s head %d apex_origin_y %.1f element_top_apex_y %.1f min_top_y %.1f frames_top<6px %s' % (
        fl['row'], HEAD[fl['row']], xy[:,1].min(), xy[int(xy[:,1].argmin()),1]-HEAD[fl['row']],
        top.min(), [fr[i] for i in range(len(fr)) if top[i] < 6]))
    # bounce: evaluated spec vs FIX1, frames C..C+40, loc+scale
    worst = 0.0
    for c in anim['channels']:
        if c['owner'] != owner or c['path'] not in ('location','scale'): continue
        fk = next(fc['keys'] for a, fcs in keys['actions'].items() if a == c['action']
                  for fc in fcs if fc['path'] == c['path'] and fc['index'] == c['index'])
        for f in range(C, C+41):
            worst = max(worst, abs(S.eval_fcurve(c['keys'], f, 'CONSTANT') - S.eval_fcurve(fk, f, 'CONSTANT')))
    print('   bounce/landing evaluated spec-vs-FIX1 max diff f%d..%d: %.3g' % (C, C+40, worst))
# known-bad dropped flight through validate_spec
layers = dict(anim=anim, look=json.load(open(P('unit2-build/spec/look.json'))),
              layout=json.load(open(P('unit2-build/spec/layout.json'))),
              hide=json.load(open(P('unit2-build/spec/u2-hide-render.json'))),
              assets=json.load(open(P('unit2-build/spec/assets.json'))),
              camera=camd, render=json.load(open(P('unit2-build/spec/render.json'))),
              sound=json.load(open(P('unit2-build/spec/sound.json'))),
              index=json.load(open(P('unit2-build/spec/INDEX.json'))),
              intended=json.load(open(P('unit2-build/spec/intended-differences.json'))))
inv = json.load(open(P('unit2-build/dump/dump-FIX1.json')))
audio = json.load(open(P('unit2-build/proof/u2-audio-kit.json')))
clear = {o['name'] for o in inv['objects'] if o['name'].startswith('Clear plate | ')}
leftover = {o['name'] for o in inv['objects'] if o['name'] not in clear and o['name'] not in layers['layout']['objects']}
live = RT.validate_spec(copy.deepcopy(layers), inv, keys, audio, clear, leftover)
bad = copy.deepcopy(layers)
for d in bad['intended']['differences']:
    if d['id'] == 'U2-FLIGHT-APEX': d['flights'] = d['flights'][1:]
badp = RT.validate_spec(bad, inv, keys, audio, clear, leftover)
print('validate live problems', live)
print('dropped-flight problems', [p for p in badp if 'FLIGHT' in p], 'total', len(badp))
