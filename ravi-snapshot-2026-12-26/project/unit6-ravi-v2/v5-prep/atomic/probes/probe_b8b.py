import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import b_u6_bpy as g, b_u6_core as K, bpy
fr = g.frames(); C, Q, F = g.cam(fr)
cam = bpy.context.scene.camera
print('CAM', cam.name, 'parent', cam.parent.name if cam.parent else None, 'scale', tuple(cam.scale), 'F', float(np.median(F)))
mv = np.r_[0, np.linalg.norm(np.diff(C, axis=0), axis=1)]
for n in ('houseboat | rim', 'cutter | rim', 'carrack | rim', 'kayak | rim', 'liner | rim'):
    o, t = g.track(n, fr); vis = np.asarray(t['vis'], bool)
    d = K.depth(C, Q, np.asarray(t['location'], float)); sc = np.asarray(t['scale'], float)[:, 0]
    dev = vis & (np.abs(d - 0.0434) > 2e-5)
    idx = np.flatnonzero(dev)
    print('OBJ', n, 'scale/depth', float(np.median(sc[vis] / d[vis])), 'dev frames', int(dev.sum()),
          'cam moving on dev frames', int((mv[idx] > 1e-7).sum()), 'examples', [(int(fr[i]), round(float(d[i]), 5), round(float(mv[i]), 5)) for i in idx[::max(1, len(idx)//8)][:10]])
