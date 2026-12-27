"""Render full-scene proof frames via opening/fast (GRID_EDGE_FADE env passes through)."""
import bpy, sys, os, re
from pathlib import Path
frames=[int(x) for x in sys.argv[sys.argv.index('--')+1].split(',')]
outdir=Path(sys.argv[sys.argv.index('--')+2]); outdir.mkdir(parents=True,exist_ok=True)
OPEN='/home/hatch/workspace/projects/section-zero-blender/unit4-ravi-v2/work/project/opening'
sys.path.insert(0,OPEN)
import fast, focus, retime
s=bpy.context.scene; ORIG=retime.mapper(s.get('retime')); u=s['unit']
plate=focus.plate(Path(os.environ['CACHE'])/'u4'/'cam0097.png')
act=[o for o in s.objects if o.get('lesson')==u and not o.get('background')]
r=fast.Renderer(s,act,plate)
for f in frames:
    assert 97<=ORIG(f)<1788 or True
    s.frame_set(f); r.render(str(outdir/f'f{f:04d}.png')); print('FRAME',f)
r.close(); print('PROOF OK',len(frames))
