"""Round 3 check of her fixed design (bpeople3 'her'): a turnaround strip, head and body, in the act's paint rule.
Run: MESA_SHADER_CACHE_DISABLE=true python3.13 her_test.py  -> ../frames/her_test.png (frames/ is gitignored)"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
import r3lib as R
import kfw as K

sc, look = R.setup(1, res=(1280, 720), spp=16)
for i, (yaw, expr, pose) in enumerate(((0, 'smile', 'stand'), (35, 'neutral', 'stand'), (90, 'curious', 'stand'), (180, 'neutral', 'stand'), (-30, 'talk', 'phone'))):
    R.person('her', pose, expr, (i * 1.1 - 2.2, 0.0, 0.0), yaw, tag='her%d' % i)
K.set_camera((0.0, -6.5, 1.15), (0.0, 0.0, 0.95), 50.0, clip=(0.1, 100.0))
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
R.convert()
sc.render.filepath = os.path.join(HERE, '..', 'frames', 'her_test.png')
bpy.ops.render.render(write_still=True)
K.set_camera((0.0, -1.6, 1.42), (0.0, 0.0, 1.42), 85.0, clip=(0.1, 100.0))
sc.render.filepath = os.path.join(HERE, '..', 'frames', 'her_head.png')
bpy.ops.render.render(write_still=True)
