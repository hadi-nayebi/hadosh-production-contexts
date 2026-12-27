"""Reviewer census/plants for REV-U4-WORLD-AUDIT (read-only)."""
import copy, importlib.util, json, re
from collections import Counter
from pathlib import Path
PROJ = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('a', PROJ / 'work/u4-world-audit/audit.py')
a = importlib.util.module_from_spec(spec); spec.loader.exec_module(a)
d = json.load(open(PROJ / 'unit4-build/dump/dump-v3.json'))
SYN = re.compile(r'colour|color|transform|display|gamma|exposure|look|world|transparent|sequencer', re.I)
paths = []
def walk(o, p):
    if isinstance(o, dict):
        for k, v in o.items():
            if SYN.search(str(k)): paths.append(p + '.' + str(k))
            walk(v, p + '.' + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o[:5]): walk(v, f'{p}[{i}]')
walk(d.get('world'), 'world'); walk(d.get('scene'), 'scene')
print('recursive synonym paths', sorted(set(paths)))
print('world keys', sorted(d['world']), 'color len', len(d['world']['color']))
print('render_post keys', sorted(d['scene']['render_post']))
out, outside = a.audit(d)
print('rows', len(out), 'verdicts', dict(Counter(r[3] for r in out)), 'outside', outside)
print('count_outside', len(outside))
plants = [('scene.display_device', 'sRGB'), ('view_transform', 'Standard'), ('world.color.3', 0.0),
          ('scene.look', 'none'), ('scene.look', None), ('scene.exposure', [0.0]), ('world.nodes', []),
          ('world.anim', {}), ('scene.gamma', -1.0), ('world.node.strength', 0.0), ('world.node.mute', 0),
          ('scene.view_transform', ['Standard']), ('display_device', 'Rec709'),
          ('sequencer_colorspace', 'sRGB'), ('scene.render_post.use_sequencer', 0)]
for k, v in plants:
    try: print('plant', k, repr(v), '->', a.judge(k, v))
    except Exception as e: print('plant', k, repr(v), 'RAISES', type(e).__name__, e)
for k in [['scene.look'], {'x': 1}, None, 3]:
    try: print('keyplant', repr(k), '->', a.judge(k, 'None'))
    except Exception as e: print('keyplant', repr(k), 'RAISES', type(e).__name__, e)
for label, mut in [('extra world leaf', lambda x: x['world'].update(strength=5)),
                   ('color 4ch', lambda x: x['world'].update(color=[0, 0, 0, 1])),
                   ('extra render_post key', lambda x: x['scene']['render_post'].update(display='x')),
                   ('scene colour_space key', lambda x: x['scene'].update(colour_space='Filmic'))]:
    x = copy.deepcopy(d); mut(x); o, outs = a.audit(x)
    print(label, 'rows', len(o), 'verdicts', dict(Counter(r[3] for r in o)), 'outside', outs)
