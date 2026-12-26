"""Unit 4 v4 grid hold-contrast curve, measured from the delivered mp4 (review worker, Dec 24 2026).
Method: aqua index c = G - R per pixel (grid lines are aqua, G-R ~ +90/255 at full; wood/cream/labels/orange
shafts are <= 0; dark-teal shelf and window are low, smooth). Local high-pass r = c - uniform_filter(c, 15)
isolates thin bright aqua lines from smooth background. Grid pixel = r > 6. Per frame:
  count  = grid pixels;  light = sum of r over grid pixels (grid light, 0-255 units);
  peak   = 95th pct of r over grid pixels (line contrast against its own background);
  edge   = max r within 12 px of left/right frame edge (5x5 median to drop single-pixel noise).
Shafts: orange index o = R - B, high-pass the same way, peak = 95th pct (contrast of the arrow shafts).
Frame numbers are 1-based (frame 1 = first decoded frame), same as the Blender timeline.
"""
import subprocess, json, sys, numpy as np
from scipy.ndimage import uniform_filter, median_filter
V = sys.argv[1]; OUT = sys.argv[2]; F0, F1 = 77, 560
W, H = 1280, 720
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '1', '-i', V, '-vf', f'select=between(n\\,{F0-1}\\,{F1-1})',
                      '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
rows = []
f = F0
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    a = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    c = G - R
    r = c - uniform_filter(c, 15)
    m = r > 6
    n = int(m.sum())
    light = float(r[m].sum()) if n else 0.0
    peak = float(np.percentile(r[m], 95)) if n > 50 else 0.0
    cen = r[:, 400:880]; mc = cen > 6
    peak_c = float(np.percentile(cen[mc], 95)) if mc.sum() > 50 else 0.0
    eL = float(median_filter(np.clip(r[:, :12], 0, None), 5).max())
    eR = float(median_filter(np.clip(r[:, -12:], 0, None), 5).max())
    o = R - B; ro = o - uniform_filter(o, 15); mo = ro > 15
    sh = float(np.percentile(ro[mo], 95)) if mo.sum() > 50 else 0.0
    rows.append(dict(f=f, count=n, light=round(light), peak=round(peak, 1), peak_centre=round(peak_c, 1),
                     edgeL=round(eL, 1), edgeR=round(eR, 1), shaft_peak=round(sh, 1), shaft_px=int(mo.sum())))
    f += 1
json.dump(rows, open(OUT, 'w'))
print(len(rows), 'frames')
