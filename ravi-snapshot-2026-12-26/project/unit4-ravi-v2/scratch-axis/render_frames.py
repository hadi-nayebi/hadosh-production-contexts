import sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'work/project'))
import render
orig_run = render.sp.run
BLENDER = '/home/hatch/workspace/tools/blender-4.3.2/blender'
def run(cmd, *args, **kwargs):
    cmd = list(cmd)
    if cmd and cmd[0] == 'blender':
        cmd[0] = BLENDER
        for i in range(len(cmd) - 1):
            if cmd[i] == '-t':
                cmd[i + 1] = '1'
    return orig_run(cmd, *args, **kwargs)
render.sp.run = run
scene = root / 'work/project/opening/Picture-04-Ravi-v2.blend'
for frame in (5, 300):
    out = root / f'scratch-axis/axis-f{frame}.mp4'
    if out.exists():
        out.unlink()
    render.render(4, frame, frame, scene, out)
    print('RENDERED', frame, out)
