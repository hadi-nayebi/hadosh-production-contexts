# J0041 (99156251): tray contact shadow for the tilt, built in TABLE space and projected through K(p).
# Look = the 1D tray shadow (register.py recipe, read not run): the tray's foot outline offset (+3.5, +4.5) px on screen at
# the overhead, filled at alpha 140, Gaussian blur 5.6 px, colour (48,31,20). Converted to table units with the overhead
# screen scale (S * ppu55 = 294.55 px/unit), so softness and offset are properties of the table and stay physical in every pose.
import sys, math, json, numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/hatch/workspace/section-zero/polish/plans/jobs/J0041-tilt16b')
from tiltcam16b import *
PXU = S * 181.0
TEX = 0.0015
def texture():
    foot = TRAY_S[TRAY_S[:, 2] < 1e-4][:, :2]
    from scipy.spatial import ConvexHull
    hull = foot[ConvexHull(foot).vertices] + np.array([3.5 / PXU, -4.5 / PXU])
    sig = 5.6 / PXU; m = 5 * sig
    x0, y0 = hull.min(0) - m; x1, y1 = hull.max(0) + m
    W = int(math.ceil((x1 - x0) / TEX)); H = int(math.ceil((y1 - y0) / TEX)); ss = 4
    img = Image.new('L', (W * ss, H * ss), 0)
    ImageDraw.Draw(img).polygon([((p[0] - x0) / TEX * ss, (y1 - p[1]) / TEX * ss) for p in hull], fill=140)
    img = img.resize((W, H), Image.Resampling.BOX).filter(ImageFilter.GaussianBlur(sig / TEX))
    return np.asarray(img).astype(np.float32), (x0, y1)
def project_tex(tex, origin, K, R=1.0):
    H, W = tex.shape; x0, y1 = origin
    cs = proj(K, np.array([[x, y, 0] for x in (x0, x0 + W * TEX) for y in (y1, y1 - H * TEX)]))
    bx0 = max(0, int(math.floor(cs[:, 0].min()))); bx1 = min(1280, int(math.ceil(cs[:, 0].max())))
    by0 = max(0, int(math.floor(cs[:, 1].min()))); by1 = min(720, int(math.ceil(cs[:, 1].max())))
    U, V = np.meshgrid(np.arange(bx0, bx1) + 0.5, np.arange(by0, by1) + 0.5)
    XY = ray_table(K, U, V); fx = (XY[..., 0] - x0) / TEX - 0.5; fy = (y1 - XY[..., 1]) / TEX - 0.5
    ix = np.floor(fx).astype(int); iy = np.floor(fy).astype(int); ax = fx - ix; ay = fy - iy
    def g(i, j):
        ok = (i >= 0) & (i < W) & (j >= 0) & (j < H)
        return np.where(ok, tex[np.clip(j, 0, H - 1), np.clip(i, 0, W - 1)], 0)
    a = g(ix, iy) * (1 - ax) * (1 - ay) + g(ix + 1, iy) * ax * (1 - ay) + g(ix, iy + 1) * (1 - ax) * ay + g(ix + 1, iy + 1) * ax * ay
    return a, (bx0, by0)
if __name__ == '__main__':
    out = sys.argv[1]; ps = json.load(open(sys.argv[2]))['p']; tex, org = texture(); boxes = {}
    for j, p in enumerate(ps):
        a, (bx, by) = project_tex(tex, org, K_of(p))
        rgba = np.zeros(a.shape + (4,), np.uint8); rgba[..., 0], rgba[..., 1], rgba[..., 2] = 48, 31, 20
        rgba[..., 3] = np.clip(np.rint(a), 0, 255).astype(np.uint8)
        ys, xs = np.where(rgba[..., 3] > 0); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        Image.fromarray(rgba[y0:y1, x0:x1]).save(f'{out}/tray-shadow-{j:02d}.webp', quality=92, alpha_quality=100, method=6)
        boxes[j] = [int(bx + x0), int(by + y0), int(x1 - x0), int(y1 - y0)]
    json.dump(boxes, open(f'{out}/tray-shadow-boxes.json', 'w'), indent=1)
