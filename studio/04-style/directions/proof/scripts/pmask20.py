"""v4.1: KF20's cloud mask on the key frame (its triangles rasterised through the key camera; occluders in front of it
ignored: nothing stands in front of the cloud in this shot), for the rim/body measure (pkf20_41.py).
Writes renders/kf20_cloud_mask_v41.png. usage: python3.13 pmask20.py"""
import sys, os
import numpy as np
sys.argv = ['p_kf20.py', 'still', '100', '1']
os.environ.setdefault('PTEST', '_mask')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); os.chdir(HERE)
src = open(os.path.join(HERE, 'p_kf20.py')).read()
j = src.index('\n', src.index("D.bloom(threshold=0.6, size=7, glare='BLOOM', strength=0.8)"))
exec(compile(src[:j], 'p_kf20', 'exec'))
from PIL import Image, ImageDraw
V, T_, _ = D.mesh_arrays(cl)
u, v, z = cam.px(V)
im = Image.new('L', (1920, 1080), 0); dr = ImageDraw.Draw(im)
for t in T_:
    dr.polygon([(float(u[i]), float(v[i])) for i in t], fill=255)
im.save(K.PROOF + '/renders/kf20_cloud_mask_v41.png')
print('MASK', int((np.asarray(im) > 0).sum()))
