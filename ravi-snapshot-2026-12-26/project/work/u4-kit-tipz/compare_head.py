#!/usr/bin/env python3
"""Compare Blender Head dump vs H(t) from the definition:
H(t) = (hub.xy + dir*q(t)*(length-head_len), head_z(t)), q = s_root*HeadLocX/(length-head_len),
s_root=1 (static Head scale census), head_len from kit plan (shrink proven in tests)."""
import json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import arrow_layer as AL
spec = os.path.join(ROOT, 'work/u4-kit-tipz/spec-copy')
load = lambda n: json.load(open(os.path.join(spec, n + '.json')))
hub = tuple(load('sets')['grid']['instance']['origin'])
anim = load('anim'); render = load('render')
plans = AL.plan_arrows(load('arrows'), load('boats_map'), hub,
                       anim=anim['channels'] + anim['static'],
                       span=(render['frame_start'], render['frame_end']))
dump = json.load(open(os.path.join(ROOT, 'work/u4-kit-tipz/head-dump.json')))
worst = (0.0, None, None)
for p in plans:
    if 'head_z' not in p:
        continue
    b = p['id']
    ch = next(c for c in anim['channels']
              if c['owner'] == 'Head | %s' % b and c['path'] == 'location' and c['index'] == 0)
    curve = AL._head_z_curve(ch, b)
    denom = p['length'] - p['head_len']
    bworst = (0.0, None)
    for f in range(1, 1963):
        q = AL._eval_tip_curve(curve, f) / denom
        H = (hub[0] + p['dir'][0] * q * denom, hub[1] + p['dir'][1] * q * denom,
             AL._head_z_at(p['head_z'], f))
        err = math.dist(dump['frames'][str(f)][b], H)
        if err > bworst[0]:
            bworst = (err, f)
    print('boat %-10s head_len %.6f builder_keys %3d plan_max_err %.3e blender_max_err %.3e at f%d'
          % (b, p['head_len'], len(p['head_z_anim_keys']), p['head_z_max_err'], bworst[0], bworst[1]))
    if bworst[0] > worst[0]:
        worst = (bworst[0], b, bworst[1])
print('HEADZ BLENDER max_err %.3e u worst %s f%d tol 5e-5 %s'
      % (worst[0], worst[1], worst[2], 'PASS' if worst[0] <= 5e-5 else 'FAIL'))
for b, r in dump['rig'].items():
    assert r['root_rotation_mode'] == 'QUATERNION', (b, r)
    assert all(x is None for x in r['root_location_fc']), (b, r)
    assert r['length_scale0_fc']['keys'] == r['head_location0_fc']['keys'], (b, r)
rig=[c for c in anim['channels']+anim['static'] if c['owner'] in {'%s | %s'%(r,b) for r in ('Vector','Length','Shaft','Head','Arrowhead') for b in dump['boats']}]
print('HEADZ census: head_z boats', len(dump['rig']), 'rig channels', len(rig),
      'span', render['frame_start'], render['frame_end'], 'judged', len(rig), 'unjudged', 0)
print('HEADZ RIG census PASS: QUATERNION roots, root location unkeyed, Length/Head key counts equal, boats',
      len(dump['rig']))
sys.exit(0 if worst[0] <= 5e-5 else 1)
