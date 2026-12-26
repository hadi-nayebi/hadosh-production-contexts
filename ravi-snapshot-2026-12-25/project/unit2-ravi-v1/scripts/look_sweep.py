"""(Blender part; score with look_sweep_score.py) Look-match sweep: draw frame F with the fast tray path for several shadow settings in ONE Blender run and score each
against the full-Cycles frame (kit/render_preset.look_match + shadow-region numbers).
blender -b Picture-02-Ravi-v1.blend -t 2 -P look_sweep.py -- F plate.png cycles.png out.json"""
import sys, os, json, itertools
import bpy
a = sys.argv[sys.argv.index('--') + 1:]
F, plate, cyc, outj = int(a[0]), a[1], a[2], a[3]
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-ravi-v1/work/project/opening'))
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
import fast
s = bpy.context.scene; u = s['unit']
actors = [o for o in s.objects if o.get('lesson') == u and not o.get('background')]
s.frame_set(F)
grid = [dict(op=1, mul=2.8, cap=6, rings=1)]
GRID = json.loads(os.environ.get('SWEEP_GRID', '[[0.55,0.65,0.75],[2.8,5.0],[6,10],[1,2]]'))
grid += [dict(op=o, mul=m, cap=c, rings=r) for o, m, c, r in itertools.product(*GRID)]
res = []
for g in grid:
    os.environ.update(SZ_SH_OPACITY=str(g['op']), SZ_SH_MUL=str(g['mul']), SZ_SH_CAP=str(g['cap']), SZ_SH_RINGS=str(g['rings']))
    r = fast.Renderer(s, actors, plate); p = '/tmp/u2/lm/sweep%02d.png' % len(res); r.render(p); r.close()
    res.append(dict(g, png=p))
json.dump(res, open(outj, 'w'), indent=1)
