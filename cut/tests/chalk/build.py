#!/usr/bin/env python3
"""Chalk handwriting test (E6 on the delivered Kalam font and U4-board plate). Not part of the film.

Writes "In this series" (T3 48 u) and "predict the next word" (T1 34 u) on the photographed board, stroke by stroke,
from units/04-board/assets/strokes.json (tools/strokes.py on Kalam-Regular). Checks PLAN 4.1 sizes against L4 / T1 / T3.
Run: python3 tests/chalk/build.py  (writes unit.json and video.json beside this file)
"""
import json, sys, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / 'plan/build'))
from lib import chalk_text

CUT = HERE.parent.parent
DUR = 5.5
strokes = json.loads((CUT / 'units/04-board/assets/strokes.json').read_text())
video = json.loads((CUT / 'video.json').read_text())
video['title'] = 'Chalk handwriting test (E6, L4, PLAN 4.1)'
video['_about'] = 'Test film: Kalam strokes drawn in chalk on the delivered U4-board plate. Not part of the film.'
video['units'] = [{'id': 'chalk-test', 'src': 'unit.json'}]
video['fonts'] = {k: '../../' + v for k, v in video['fonts'].items()}
nodes = [{'id': 'board', 'type': 'image', 'space': 'world', 'time': [0, DUR], 'asset': 'U4-board', 'at': [0, 0], 'size': [1000, 562.5], 'z': 0,
          '_why': 'I1/P22: the photographed slate with its frame and rail, full frame as at the end of the 4.1 dolly'}]
n1, e1 = chalk_text('series', 'In this series', strokes, 48, [120, 150], 0.3, tier='T3', time_end=DUR)     # PLAN 4.1: T3 48 u, top left
n2, e2 = chalk_text('predict', 'predict the next word', strokes, 34, [120, 260], e1 + 0.4, cps=9.5, tier='T1', time_end=DUR)   # 2.2 s: between "one" and "another" (2.29 s)   # PLAN 4.1: T1 34 u
for i, n in enumerate(n1 + n2): n['z'] = 2
nodes += n1 + n2
unit = {'id': 'chalk-test', 'title': 'chalk test', 'duration': DUR, 'copy': 'copy.json', 'assets': {'U4-board': {'src': '../../units/04-board/assets/img/U4-board.jpg', 'kind': 'image'}},
        'cues': {}, 'audio': [], 'camera': {'x': [[0, 500]], 'y': [[0, 281.25]], 'zoom': [[0, 1]], '_why': 'locked off: the camera holds while text is written (skill section 5)'}, 'scenes': [{'id': 'board', 'time': [0, DUR], 'nodes': nodes}]}
(HERE / 'copy.json').write_text('{}\n'); (HERE / 'unit.json').write_text(json.dumps(unit, indent=1)); (HERE / 'video.json').write_text(json.dumps(video, indent=1))
print(f'{len(nodes) - 1} strokes; writing ends at {e2:.2f} s')
