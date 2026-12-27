"""U6-final proof frames: render listed frames with the unit's own light renderer to PNG (full + 400 px).
  blender -b Direction-06-Ravi-v5c-baked.blend -t 2 -P proof_u6final.py -- OUTDIR 300,791,1200,1356,2100,2346
"""
import sys, bpy, time
from pathlib import Path
import numpy as np
U6 = Path('/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v2/work/project/unit-05')
sys.path.insert(0, str(U6))
import light
argv = sys.argv[sys.argv.index('--') + 1:]
out = Path(argv[0]); out.mkdir(parents=True, exist_ok=True)
frames = [int(x) for x in argv[1].split(',')]
s = bpy.context.scene; r = light.Renderer(s); t = time.monotonic()
for f in frames:
    s.frame_set(f)
    (out / ('f%04d.ppm' % f)).write_bytes(b'P6 1280 720 255\n' + bytes(r.render()))   # converted to PNG outside Blender
    print('PROOF', f, round(time.monotonic() - t, 2), flush=True)
r.close()
print('PROOF DONE', round(time.monotonic() - t, 2))
