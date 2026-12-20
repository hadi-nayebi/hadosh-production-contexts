#!/usr/bin/env python3
"""Convert real U8 B082.5 reveal requests (lib-thirteen + grow13 post) into ONE arrow-factory spec: the 13 library
arrows become factory 'arrow' objects with grow keys, the per-frame library cameras become camera keys (linear,
exact at each key). Same geometry the live ticket renders; used to prove the factory re-renders a real spec.
usage: from_u08.py <profile> <out_spec.json> <frame names...>"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'libsnap'))
import u08_lib_assemble as LA
profile, outp, names = sys.argv[1], sys.argv[2], sys.argv[3:]
lib = LA.load(os.path.join(HERE, 'libsnap', 'u08_scene_lib.json'))
reqs = {r['name']: r for r in json.load(open(os.path.join(HERE, 'reqs-arrows.json')))}
keys, objs, render = [], {}, None
for nm in names:
    req = reqs[nm]; f = int(nm.split('-f')[1].split('-')[0]); shot, _ = lib.build(req); g = req['post']['grow13']
    keys.append({'f': f, 'eye': shot['eye'], 'target': shot['target'], 'up': shot['up'], 'lens': shot['lens']})
    render = {'res': shot['res'], 'samples': shot['samples'], 'denoise': shot['denoise'], 'transparent': shot.get('transparent', False),
              'glow': {'mix': shot.get('glow_mix', 0.0), 'size': 8, 'thr': 0.5}, 'profile': profile, 'tube_segments': 28}
    for a in shot['arrows']:
        o = objs.setdefault(a['name'], {'id': a['name'].replace(':', '-'), 'kind': 'arrow', 'pts': a['pts'], 'col': a['col'], 'r': a['r'],
                                        'strength': a['strength'], 'head': a['head'], 'keys': []})
        assert o['pts'] == a['pts'], 'library arrow moved between frames: %s' % a['name']
        o['keys'].append({'f': f, 'grow': g})
spec = {'factory': 1, 'name': 'b825-%s' % profile, 'prio': 'asset', 'out': os.path.join(HERE, 'out', 'factory_' + profile),
        'render': render, 'frames': [k['f'] for k in keys] if len(keys) != 2 else {'start': keys[0]['f'], 'end': keys[1]['f'], 'step': keys[1]['f'] - keys[0]['f']},
        'camera': {'interp': 'linear', 'keys': keys}, 'objects': list(objs.values())}
if len(spec['frames']) == 3:  # avoid the [start,end,step] reading of a 3-item list
    spec['frames'] = {'start': 0, 'end': 0, 'list': spec['frames']}
json.dump(spec, open(outp, 'w'), indent=1); print('wrote', outp, len(objs), 'arrows', [k['f'] for k in keys])
