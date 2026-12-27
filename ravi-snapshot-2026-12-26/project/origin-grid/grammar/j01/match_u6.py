#!/usr/bin/env python3
"""Compare the landed-map grid on J01's last frame with Unit 6 v5's opening grid (probe-f0001.png).
Grid-only images = frame minus the same view without a grid (Unit 5 v6 last frame, which has no grid).
Reports: grid max/p99 brightness, centroid, principal line angles (structure tensor), extent, mask IoU, edge band."""
import sys, json, subprocess, numpy as np
from PIL import Image
R = '/home/hatch/workspace/projects/section-zero-blender/'
clip = sys.argv[1]; nframes = int(sys.argv[2])
def fr(p, n):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', f"select='eq(n\\,{n})'", '-frames:v', '1',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, 'u1').reshape(720, 1280, 3).astype(float)
base = fr(R + 'unit5-ravi-v2/deliver/Unit-05-Ravi-v6.mp4', 3094)
a = fr(clip, nframes - 1)
u6 = np.asarray(Image.open(R + 'unit6-ravi-v2/v5-prep/probe-f0001.png').convert('RGB').resize((1280, 720))).astype(float)
def grid(img):
    d = np.clip(img - base, 0, None).max(axis=2); return d
def stats(d, tag):
    m = d > 4; ys, xs = np.nonzero(m); w = d[m]
    gy, gx = np.gradient(d); th = np.degrees(np.arctan2(gy, gx))[m]; mag = np.hypot(gx, gy)[m]
    hist, edges = np.histogram((th + 180) % 180, bins=36, range=(0, 180), weights=mag)
    top = sorted(range(36), key=lambda i: -hist[i])[:2]
    edge = np.concatenate([d[:3].ravel(), d[-3:].ravel(), d[:, :3].ravel(), d[:, -3:].ravel()])
    return dict(tag=tag, lit_px=int(m.sum()), max=float(d.max()), p99=float(np.percentile(w, 99)) if len(w) else 0,
                centroid=[float((xs * w).sum() / w.sum()), float((ys * w).sum() / w.sum())] if len(w) else None,
                bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(w) else None,
                line_normal_angles_deg=[float(edges[i] + 2.5) for i in top], edge_band_max=float(edge.max())), m
sa, ma = stats(grid(a), 'J01 last'); su, mu = stats(grid(u6), 'U6 v5 f1')
iou = float((ma & mu).sum() / max((ma | mu).sum(), 1))
full = np.abs(a - u6).max(axis=2)
out = dict(j01=sa, u6=su, mask_iou=iou, full_frame_absdiff_mean=float(full.mean()), full_frac_gt8=float((full > 8).mean()),
           full_p99=float(np.percentile(full, 99)))
print(json.dumps(out, indent=1))
Image.fromarray(np.concatenate([np.clip(grid(a) * 4, 0, 255), np.clip(grid(u6) * 4, 0, 255)], 1).astype('u1')).resize((800, 225)).save(sys.argv[3])
