"""Render single frames of Unit 4 with the fast tabletop pass exactly as opening/film.py does.
env: FASTDIR (folder containing the fast package to use), CACHE (folder with u4/cam0097.png), OUTDIR, FRAMES (comma list)"""
import os, sys, bpy
from pathlib import Path
OPEN = Path('/home/hatch/workspace/projects/section-zero-blender/unit4-ravi-v2/work/project/opening')
sys.path.insert(0, os.environ['FASTDIR']); import fast
assert Path(fast.__file__).resolve().parent.parent == Path(os.environ['FASTDIR']).resolve(), fast.__file__
sys.path.insert(1, str(OPEN)); import focus, retime
s = bpy.context.scene; u = s['unit']; ORIG = retime.mapper(s.get('retime'))
cache = Path(os.environ['CACHE']) / 'u4'
actors = [o for o in s.objects if o.get('lesson') == u and not o.get('background')]
import re
if os.environ.get('DROP'): actors = [o for o in actors if not re.search(os.environ['DROP'], o.name)]   # proof isolation only
if os.environ.get('KEEP'): actors = [o for o in actors if re.search(os.environ['KEEP'], o.name)]   # proof isolation only
out = Path(os.environ['OUTDIR']); out.mkdir(parents=True, exist_ok=True)
r = None
for f in map(int, os.environ['FRAMES'].split(',')):
    of = ORIG(f); assert 97 <= of < 1788, of
    plate = focus.plate(cache / 'cam0097.png')
    if r is None: r = fast.Renderer(s, actors, plate)
    s.frame_set(f)
    r.render(str(out / f'f{f:04d}.png'))
    print('PROOF', f, out / f'f{f:04d}.png', flush=True)
r.close()
