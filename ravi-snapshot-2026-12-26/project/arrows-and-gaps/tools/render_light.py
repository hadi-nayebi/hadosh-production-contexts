# blender -b -t 2 <blend> -P render_light.py -- <light_dir_parent> outdir f1 f2 ...
import sys, os, bpy
a = sys.argv[sys.argv.index('--') + 1:]
sys.path.insert(0, a[0]); import light
out = a[1]; os.makedirs(out, exist_ok=True)
s = bpy.context.scene; r = light.Renderer(s)
tag = os.path.splitext(os.path.basename(bpy.data.filepath))[0]
try:
    for f in map(int, a[2:]):
        s.frame_set(f); r.render(os.path.join(out, '%s-f%04d.png' % (tag, f)))
finally:
    r.close()
