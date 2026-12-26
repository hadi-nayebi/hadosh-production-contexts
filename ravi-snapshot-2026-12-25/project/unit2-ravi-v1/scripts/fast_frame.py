"""Draw ONE frame with the fast tray path (opening/fast) over a given Cycles plate, as film.py does.
blender -b Picture-02-Ravi-v1.blend -t 2 -P fast_frame.py -- FRAME plate.png out.png"""
import sys, os, bpy
a = sys.argv[sys.argv.index('--') + 1:]
f, plate, out = int(a[0]), a[1], a[2]
root = os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-ravi-v1/work/project/opening')
sys.path.insert(0, root)
import fast
s = bpy.context.scene; u = s['unit']
actors = [o for o in s.objects if o.get('lesson') == u and not o.get('background')]
r = fast.Renderer(s, actors, plate)
s.frame_set(f); r.render(out); r.close()
print('FAST', f, out)
