"""bpy glue for B7/B8/B12 (Unit 6). Reuses origin-grid/stability/atomic/bpy_tracks.py (per-fcurve reads,
per-frame writes, camera track). Reports go to v5-prep/atomic/reports/."""
import sys, json, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / 'origin-grid' / 'stability' / 'atomic')]
import bpy, numpy as np
import bpy_tracks as bt
REPORTS = HERE / 'reports'

def frames(): return bt.frames()
def cam(fr):
    C, Q, F = bt.cam_track(fr); return C, Q, F
def track(name, fr):
    o = bt.ob(name); tr = bt.read_all(o, fr)
    tr['rotation_quaternion'] = tr['rotation_quaternion'] / np.linalg.norm(tr['rotation_quaternion'], axis=1, keepdims=True)
    tr['vis'] = bt.visible(tr); return o, tr
def zrange(o):
    zs = [v[2] for v in o.bound_box]; return min(zs), max(zs)
def report(job, t0, data):
    data = dict(job=job, seconds=round(time.time() - t0, 2), **data)
    REPORTS.mkdir(exist_ok=True); (REPORTS / f'{job}.json').write_text(json.dumps(data, indent=1, default=float))
    print(f'{job} REPORT', json.dumps({k: v for k, v in data.items() if k in ('job', 'seconds', 'status', 'summary')}, default=float))
    return data
