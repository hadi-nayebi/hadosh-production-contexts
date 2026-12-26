# blender -b -t 1 -Y <unit-06 blend> -P render_frames.py -- outdir f1 f2 ...   (PNG, the unit's own light renderer)
import sys, os, bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(bpy.data.filepath)), 'unit-05'))
import light
a = sys.argv[sys.argv.index('--') + 1:]
out = a[0]; os.makedirs(out, exist_ok=True)
s = bpy.context.scene; r = light.Renderer(s)
try:
    for f in map(int, a[1:]):
        s.frame_set(f); r.render(os.path.join(out, 'f%04d.png' % f))
finally:
    r.close()
