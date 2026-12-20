#!/usr/bin/env python3
"""Demo spec for the 05:14 primitives (not a deliverable): one very long ness line + one continuous camera, halo on the
far end, two local origins whose grid + perpendicular joiners reveal by camera distance, the line punching through
each grid, a held camera at the end (cache hits)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
SP = 400.0; objs = [{'id': 'ness', 'kind': 'arrow', 'pts': [[0, -50, 0], [0, 4 * SP, 0]], 'col': '#ffb84a', 'r': 0.08, 'nohead': True,
        'strength': 1.6, 'halo': {'near': 60, 'far': 260}}]
tag = os.path.expanduser('~/workspace/your_files/section-zero-pdfs-ravi/unit-08/build/lib/tags')
img = sorted(f for f in os.listdir(tag) if f.endswith('.png'))[0] if os.path.isdir(tag) else None
for i, y in enumerate((SP, 2 * SP)):
    O = [0, y, 0]
    objs += [{'id': 'grid%d' % i, 'kind': 'grid', 'center': O, 'normal': [0, 1, 0], 'half': 30, 'n': 10, 'r': 0.05, 'col': '#38ff6b',
              'strength': 1.4, 'edge_soft': 0.45, 'reveal': {'anchor': O, 'near': 50, 'far': 170}},
             {'id': 'join%d' % i, 'kind': 'joiners', 'origin': O, 'axis': [0, 1, 0], 'n': 14, 'length': 70, 'bend': 0.8, 'r': 0.05,
              'col': '#7fb8ff', 'strength': 1.2, 'seed': 3 + i, 'reveal': {'anchor': O, 'near': 40, 'far': 150, 'mode': 'grow'}},
             {'id': 'core%d' % i, 'kind': 'glow', 'c': O, 'r': 0.5, 'col': '#eaffef', 'strength': 6, 'reveal': {'anchor': O, 'near': 40, 'far': 200}}]
    if img: objs.append({'id': 'tag%d' % i, 'kind': 'card', 'image': os.path.join(tag, img), 'pos': [2.5, y - 4, 2.0], 'height': 1.2,
                         'reveal': {'anchor': O, 'near': 30, 'far': 90}})
keys = [{'f': 0, 'eye': [1.4, -40, 0.8], 'target': [0, 60, 0], 'lens': 35},
        {'f': 24, 'eye': [1.4, SP - 25, 0.8], 'target': [0, SP + 80, 0], 'lens': 35},
        {'f': 30, 'eye': [6.0, SP + 10, 3.0], 'target': [0, SP + 120, 0], 'lens': 35},     # step off the line near the origin
        {'f': 48, 'eye': [1.4, 2 * SP - 30, 0.8], 'target': [0, 2 * SP + 80, 0], 'lens': 35},
        {'f': 52, 'eye': [1.4, 2 * SP - 30, 0.8], 'target': [0, 2 * SP + 80, 0], 'lens': 35}]
spec = {'factory': 1, 'name': 'ride-demo', 'prio': 'asset', 'out': os.path.join(HERE, 'out', 'ride_demo'),
        'render': {'res': [480, 270], 'samples': 8, 'denoise': True, 'transparent': False, 'glow': {'mix': 0.0, 'size': 7, 'thr': 0.5},
                   'profile': 'fast', 'clip_end': 5000},
        'frames': {'list': list(range(0, 49, 4)) + [50, 51, 52]}, 'camera': {'interp': 'smooth', 'keys': keys}, 'objects': objs,
        'proj': {'origin0': [0, SP, 0], 'origin1': [0, 2 * SP, 0]}}
json.dump(spec, open(os.path.join(HERE, 'spec_ride_demo.json'), 'w'), indent=1); print('ok', len(objs), 'objects, card image', img)
