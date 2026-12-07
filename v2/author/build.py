"""Assemble film2.json: one continuous unit on the bench."""
import json, sys
from common import TILE, W, k
from bench import bench_objects, bench_lights, TEXTURES
from d1 import d1
objs = bench_objects(); pos = []; tgt = []; blur = [k(0, 0)]
o1, p1, t1, b1 = d1(); objs += o1; pos += p1; tgt += t1; blur = b1
for mod in ('d2', 'd3', 'd4'):
    try:
        m = __import__(mod); o, p, t, b = getattr(m, mod)(); objs += o; pos += p; tgt += t; blur += b
    except ImportError: pass
pos.sort(key=lambda x: x[0]); tgt.sort(key=lambda x: x[0]); blur.sort(key=lambda x: x[0])
DUR = W['_end']
old = json.load(open('/home/claude/q3d/film.json'))
tex = {k_: v for k_, v in old['textures'].items() if k_ in ('floorTiles', 'rackFace', 'rackLeds', 'bookSpine', 'facade', 'windows', 'streets', 'earthDay', 'earthNight', 'glow', 'paper2017', 'paperPage', 'wood')}
tex.update(TEXTURES)
film = {"title": "3.2 Quadrillion v2", "width": 1920, "height": 1080, "fps": 30, "duration": DUR, "msaa": 4, "assets": "assets/",
        "fonts": old['fonts'], "fonts3d": old['fonts3d'], "tileStyle": TILE, "textures": tex,
        "units": [{"id": "bench", "start": 0, "end": DUR + 0.01,
                   "scene": {"background": "#6b5d50", "envIntensity": 0.55, "exposure": [k(0, 0.0), k(0.6, 1.0, 'out'), k(DUR - 1.5, 1.0), k(DUR, 0.0, 'in')]},
                   "post": {"bloom": 0.35, "bloomRadius": 0.4, "bloomThreshold": 0.9, "vignette": 0.38, "grain": 0.022, "blur": blur, "blurDir": [1, 0],
                            "tiltBlur": 6, "tiltFocus": 0.5, "tiltWidth": 0.24, "tiltFall": 0.3},
                   "camera": {"fov": 30, "near": 0.002, "far": 40, "position": pos, "target": tgt, "shake": {"amp": 0.0006, "freq": 0.3}},
                   "lights": bench_lights(), "objects": objs}]}
# the sun's shadow camera follows what the camera looks at
film['units'][0]['lights'][1]['tracks'] = {"target": tgt}
json.dump(film, open('/home/claude/q3d/film2.json', 'w'))
print('duration', DUR, 'objects', len(objs), 'cam keys', len(pos))
