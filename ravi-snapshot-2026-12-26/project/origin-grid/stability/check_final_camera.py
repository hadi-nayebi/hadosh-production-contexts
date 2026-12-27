"""U5-grid: check the FINAL scene's camera (dumped by dump_cam_fcurve.py) with check_camera.py's own report().
Path source stays the default (u5-camera-v7fixed.json + u5-windows-v7fixed.json), as in check_camera.py.
usage: python3 check_final_camera.py FINAL_CAM.json"""
import sys, json, math
import numpy as np
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability')
import camera_lookback as cl, check_camera as cc
assert cl.CAM_JSON.name == 'u5-camera-v7fixed.json', cl.CAM_JSON
d = json.load(open(sys.argv[1])); F = {int(k): np.array(v, float) for k, v in d['frames'].items()}
E = cl._existing(); path = cl.build_path()
dp = max(np.linalg.norm(F[f][:3, 3] - path[f][:3, 3]) for f in range(2972, 3237))
da = 0.
for f in range(2972, 3237):
    D = path[f][:3, :3].T @ F[f][:3, :3]; da = max(da, math.degrees(math.acos(max(-1, min(1, (np.trace(D) - 1) / 2)))))
pre = max(np.abs(F[f] - E[f]).max() for f in range(1, 2972))
print(f"final camera vs look-back path f2972-3236: max pos {dp:.2e} u, max orient {da:.2e} deg")
print(f"final camera vs fixed-base camera f1-2971: max matrix diff {pre:.2e} (must be ~0: unchanged before the look-back)")
ok1, _ = cc.report("FINAL scene camera, distant grid visible (C3)", list(range(2972, 3124)), F, cl.FAR, limits=True)
edge = min(cl.metrics(F[f], cl.FAR)['edge'] for f in range(2972, 3124))
print(f"  C3 min edge-on on final camera: {edge:.2f} deg (limit >=15)")
dpos = np.linalg.norm(F[3236][:3, 3] - E[3236][:3, 3])
ok = ok1 and edge >= 15 and dp <= 1e-5 and da <= 1e-3 and pre <= 1e-5 and dpos < 1e-5
print(f"  landing f3236 vs Unit 6 start pose: {dpos:.2e} u")
print("FINAL CAMERA:", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
