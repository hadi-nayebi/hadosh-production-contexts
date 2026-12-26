# blender -b -t 1 -Y <unit-05 blend> -P render_frames.py -- outdir f1 f2 ...  (raw RGB 1280x720, the unit's own light renderer)
import sys, os, bpy
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/project')
import light
a = sys.argv[sys.argv.index('--') + 1:]
out = a[0]; os.makedirs(out, exist_ok=True)
s = bpy.context.scene; r = light.Renderer(s)
try:
    for f in map(int, a[1:]):
        s.frame_set(f); open(os.path.join(out, 'f%04d.rgb' % f), 'wb').write(r.render())
finally:
    r.close()
print('RENDERED', len(a) - 1)
