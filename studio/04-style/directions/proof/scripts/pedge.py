"""proof v4: cloud silhouette edge width (review-proof-v3 item 5: a soft 10-20 px edge). Along a scan line that
crosses the outline from sky into cloud: luma profile; plateau levels = median of the first / last 12 px; the 10-90 %
ramp width in px. Usage: pedge.py img x0 y0 x1 y1 (line end points; samples every 0.5 px) ..."""
import sys, json
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

def ramp(L, p0, p1):
    n = int(np.hypot(p1[0] - p0[0], p1[1] - p0[1]) * 2)
    xs = np.linspace(p0[0], p1[0], n); ys = np.linspace(p0[1], p1[1], n)
    pr = map_coordinates(L, [ys, xs], order=1)
    a, b = np.median(pr[:24]), np.median(pr[-24:])
    t = (pr - a) / (b - a + 1e-9)
    i10 = np.argmax(t > 0.1); i90 = np.argmax(t > 0.9)
    return dict(width_px=round(float((i90 - i10) / 2.0), 1), sky=round(float(a), 1), cloud=round(float(b), 1))

if __name__ == '__main__':
    a = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
    L = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    v = [float(x) for x in sys.argv[2:]]
    out = []
    for i in range(0, len(v), 4):
        out.append(dict(line=v[i:i + 4], **ramp(L, v[i:i + 2], v[i + 2:i + 4])))
    print(json.dumps(out))
