# J0041: Blender job list for the tray stills: camera K_of(p) (screen px) -> eye/pitch/F/u0/v0 + border box.
import sys, json, numpy as np
sys.path.insert(0, '/home/hatch/workspace/section-zero/polish/plans/jobs/J0041-tilt16b')
from tiltcam16b import *
ps = [float(x) for x in sys.argv[2].split(',')]; names = sys.argv[3].split(',')
jobs = []
for p, nm in zip(ps, names):
    K = K_of(p); b = proj(K, TRAY_S); pad = 8
    jobs.append(dict(name=nm, p=p, eye=K['E'].tolist(), pitch=K['th'], f=K['F'], cx=K['u0'], cy=K['v0'], scale=K_TRAY,
                     centre=[float(CW[0]), float(CW[1]), 0.0], mesh_box=[*b.min(0).tolist(), *b.max(0).tolist()],
                     border=[float(b[:, 0].min() - pad), float(b[:, 1].min() - pad), float(b[:, 0].max() + pad), float(b[:, 1].max() + pad)]))
json.dump(jobs, open(sys.argv[1], 'w'), indent=1)
