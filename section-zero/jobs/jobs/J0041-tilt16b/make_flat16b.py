# J0041 (99156251): things that lie FLAT on the table, re-projected from the 1D overhead frame into every tilt pose.
# Physically exact for a planar layer: screen px at K(p) -> table point (z=0) -> screen px of the 1D camera K_1D -> sample.
#  - tray shadow: the 1D tray-shadow-55 (exactly what the 1D shot shows, box 257.5,42.5,895,667) -> still 0 == the 1D shadow.
#  - guide (leaf + key cards, flat paper on the table): ChatGPT's tilt still 8 (cer-b21-guide8, p = 0.00015 ~ overhead),
#    box 6,316,247,239. Its baked fade is none; only its camera changes.
# Output in SCREEN coords (these layers are not filmed through cameras.push), RGBA, cropped to alpha; boxes json.
import sys, math, json, numpy as np
from PIL import Image
sys.path.insert(0, '/home/hatch/workspace/section-zero/polish/plans/jobs/J0041-tilt16b')
from tiltcam16b import *
A = '/home/hatch/workspace/section-zero/polish/pipeline/jobs/p001-exe-g/system/scenes/assets/opening/'
SRC = {'tray-shadow': (A + 'assets/one-number/camera/tray-shadow-55.webp', (257.5, 42.5, 895, 667)),
       'guide': (A + 'ceramic-direction/assets/two-numbers/guide/008.webp', (6.0, 316.0, 247.0, 239.0))}
def reproject(name, K, ss=2):
    path, (bx, by, bw, bh) = SRC[name]; im = np.asarray(Image.open(path).convert('RGBA')).astype(np.float32)
    ih, iw = im.shape[:2]; sxs, sys_ = iw / bw, ih / bh
    # premultiply for correct filtering
    im[..., :3] *= im[..., 3:4] / 255.0
    corners = ray_table(K_1D, np.array([bx, bx + bw, bx + bw, bx]), np.array([by, by, by + bh, by + bh]))
    cs = proj(K, np.c_[corners, np.zeros(4)])
    x0 = max(0, int(math.floor(cs[:, 0].min())) - 1); x1 = min(1280, int(math.ceil(cs[:, 0].max())) + 1)
    y0 = max(0, int(math.floor(cs[:, 1].min())) - 1); y1 = min(720, int(math.ceil(cs[:, 1].max())) + 1)
    U, V = np.meshgrid(x0 + (np.arange((x1 - x0) * ss) + 0.5) / ss, y0 + (np.arange((y1 - y0) * ss) + 0.5) / ss)
    T = ray_table(K, U, V); Q = proj(K_1D, np.c_[T.reshape(-1, 2), np.zeros(T.size // 2)]).reshape(T.shape)
    fx = (Q[..., 0] - bx) * sxs - 0.5; fy = (Q[..., 1] - by) * sys_ - 0.5
    ix = np.floor(fx).astype(int); iy = np.floor(fy).astype(int); ax = (fx - ix)[..., None]; ay = (fy - iy)[..., None]
    def g(i, j):
        ok = ((i >= 0) & (i < iw) & (j >= 0) & (j < ih))[..., None]
        return np.where(ok, im[np.clip(j, 0, ih - 1), np.clip(i, 0, iw - 1)], 0)
    o = g(ix, iy) * (1 - ax) * (1 - ay) + g(ix + 1, iy) * ax * (1 - ay) + g(ix, iy + 1) * (1 - ax) * ay + g(ix + 1, iy + 1) * ax * ay
    o = o.reshape((y1 - y0), ss, (x1 - x0), ss, 4).mean((1, 3))           # box-filter the supersamples
    a = o[..., 3:4]; o[..., :3] = np.where(a > 0, o[..., :3] * 255.0 / np.maximum(a, 1e-6), 0)
    return np.clip(np.rint(o), 0, 255).astype(np.uint8), (x0, y0)
def save(rgba, org, path):
    ys, xs = np.where(rgba[..., 3] > 0); a0, a1, b0, b1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    Image.fromarray(rgba[b0:b1, a0:a1]).save(path, quality=92, alpha_quality=100, method=6)
    return [int(org[0] + a0), int(org[1] + b0), int(a1 - a0), int(b1 - b0)]
if __name__ == '__main__':
    out = sys.argv[1]; ps = json.load(open(sys.argv[2]))['p']; names = sys.argv[3].split(',')
    for nm in names:
        boxes = {}
        for j, p in enumerate(ps):
            rgba, org = reproject(nm, K_of(p)); boxes[j] = save(rgba, org, f'{out}/{nm}-{j:02d}.webp')
        json.dump(boxes, open(f'{out}/{nm}-boxes.json', 'w'), indent=1); print(nm, boxes[0], boxes[len(ps) - 1], flush=True)
