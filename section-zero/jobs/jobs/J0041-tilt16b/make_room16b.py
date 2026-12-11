# J0041 (99156251): room plates for the B021 tilt, in push-camera (q) coordinates like room-clean-55.
# Same method and source as Ravi's approved B009 clean plates (b009-assets/make_room_plates.py): the wide workshop photo
# (pose 0) re-projected through the table plane z=0 -- here into the tilt camera K(p) (tiltcam16b.K_of), pulled back
# through the push camera A (q = A^-1(screen)) because these layers are filmed through cameras.push like the 1D room.
# 4x Lanczos source, bicubic perspective warp, unsharp (r 1.6, 55 %), webp q92 -- identical recipe -> still 0 == room-clean-55.
import sys, json, numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, '/home/hatch/workspace/section-zero/polish/plans/jobs/J0041-tilt16b')
from tiltcam16b import *
SRC = '/home/hatch/workspace/section-zero/assets-intake/oned/assets/centered-workshop/wide.webp'
UP = 4; W, H = 1280, 720
TABLE = [(216, 355), (1039, 355), (1250, 678), (29, 678)]
def inside(pt):
    x, y = pt; sg = None
    for (x1, y1), (x2, y2) in zip(TABLE, TABLE[1:] + TABLE[:1]):
        c = (x2 - x1) * (y - y1) - (y2 - y1) * (x - x1)
        if sg is None: sg = c > 0
        elif (c > 0) != sg: return False
    return True
def homog(a, b):
    A = []
    for (x, y), (u, v) in zip(a, b):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y, -u]); A.append([0, 0, 0, x, y, 1, -v * x, -v * y, -v])
    _, _, Vt = np.linalg.svd(np.array(A, float)); h = Vt[-1].reshape(3, 3); return h / h[2, 2]
c0 = pose(0)
po = [(0, 0), (W, 0), (W, H), (0, H), (W / 2, 0), (W / 2, H), (0, H / 2), (W, H / 2)]
VIS = [((0 - X0[0]) / S, (0 - X0[1]) / S), ((W - X0[0]) / S, (0 - X0[1]) / S), ((W - X0[0]) / S, (H - X0[1]) / S), ((0 - X0[0]) / S, (H - X0[1]) / S)]
def photo_pts(K, qpts):
    out = []
    for u, v in qpts:
        sx, sy = X0[0] + S * u, X0[1] + S * v
        x, y = ray_table(K, np.array(sx), np.array(sy)); out.append(project(c0, (float(x), float(y), 0.0)))
    return out
if __name__ == '__main__':
    out_dir = sys.argv[1]; ps = [float(x) for x in sys.argv[2].split(',')]; names = sys.argv[3].split(',')
    src = Image.open(SRC).convert('RGB'); big = src.resize((src.width * UP, src.height * UP), Image.LANCZOS)
    rep = {}
    for p, nm in zip(ps, names):
        K = K_of(p); pp = photo_pts(K, po); vis = photo_pts(K, VIS)
        h = homog(po, [(x * UP, y * UP) for x, y in pp])
        im = big.transform((W, H), Image.PERSPECTIVE, tuple(h.flatten()[:8]), resample=Image.BICUBIC)
        im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=55, threshold=2))
        im.save(f'{out_dir}/{nm}.webp', quality=92, method=6)
        rep[nm] = {'p': p, 'visible_on_table': all(inside(x) for x in vis), 'vis_photo_px': [list(map(float, x)) for x in vis]}
        print(nm, round(p, 4), 'visible frame on table:', rep[nm]['visible_on_table'], flush=True)
    json.dump(rep, open(f'{out_dir}/room_report_{names[0]}.json', 'w'), indent=1)
