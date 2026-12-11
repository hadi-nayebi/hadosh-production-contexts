# J0041 (99156251): book + book shadow stills for the tilt, in push-camera (q) coords (two-cover / two-dictionary are
# filmed through cameras.push). Book = Blender renders from book_bl.py (Ravi's model/placement/scale) through to_q(K_of(p)).
# Shadow = Ravi's table-space book shadow (b009-assets/tilt-book/make_tilt_assets.shadow_texture: same light direction,
# softness, colour, peak as the tray shadow) projected through the same camera. Images are 145 % renders of their boxes.
import sys, json, math, numpy as np
from PIL import Image
sys.path.insert(0, '/home/hatch/workspace/section-zero/polish/plans/jobs/J0041-tilt16b')
sys.path.insert(0, '/home/hatch/workspace/section-zero/polish/b009-assets/tilt-book')
from tiltcam16b import *
_argv = sys.argv; sys.argv = [_argv[0]]          # RT reads sys.argv[1] as its shadow throw K at import; keep its default 0.28
import make_tilt_assets as RT
sys.argv = _argv
R = 1.45
def warp_q(tex, origin, Kq):
    TEXU = RT.TEX; H, W = tex.shape; x0, y1 = origin
    cs = proj(Kq, np.array([[x, y, 0] for x in (x0, x0 + W * TEXU) for y in (y1, y1 - H * TEXU)]))
    bx0 = max(0, math.floor(cs[:, 0].min() * R)); bx1 = min(int(1280 * R), math.ceil(cs[:, 0].max() * R))
    by0 = max(0, math.floor(cs[:, 1].min() * R)); by1 = min(int(720 * R), math.ceil(cs[:, 1].max() * R))
    if bx1 <= bx0 or by1 <= by0: return None
    U, V = np.meshgrid((np.arange(bx0, bx1) + 0.5) / R, (np.arange(by0, by1) + 0.5) / R)
    XY = ray_table(Kq, U, V); fx = (XY[..., 0] - x0) / TEXU - 0.5; fy = (y1 - XY[..., 1]) / TEXU - 0.5
    ix = np.floor(fx).astype(int); iy = np.floor(fy).astype(int); ax = fx - ix; ay = fy - iy
    def g(i, j):
        ok = (i >= 0) & (i < W) & (j >= 0) & (j < H)
        return np.where(ok, tex[np.clip(j, 0, H - 1), np.clip(i, 0, W - 1)], 0)
    a = g(ix, iy) * (1 - ax) * (1 - ay) + g(ix + 1, iy) * ax * (1 - ay) + g(ix, iy + 1) * (1 - ax) * ay + g(ix + 1, iy + 1) * ax * ay
    full = np.zeros((int(720 * R), int(1280 * R)), np.float32); full[by0:by1, bx0:bx1] = a
    return full
if __name__ == '__main__':
    mode = sys.argv[1]
    ps = json.load(open('poses.json'))['p']
    if mode == 'jobs':
        jobs = [dict(name=f'book-{j:02d}', p=p, **{k: (v.tolist() if k == 'E' else v) for k, v in to_q(K_of(p)).items() if k in ('E', 'th', 'F', 'u0', 'v0')}) for j, p in enumerate(ps)]
        for jb in jobs: jb['eye'] = jb.pop('E'); jb['pitch'] = jb.pop('th')
        json.dump(jobs, open('work/jobs_book.json', 'w'), indent=1)
    else:
        verts = np.load('/home/hatch/workspace/section-zero/polish/b009-assets/tilt-book/raw/book_world_verts.npy')
        tex, origin = RT.shadow_texture(verts); boxes = {'book': {}, 'shadow': {}}
        for j, p in enumerate(ps):
            b = np.asarray(Image.open(f'raw/book-{j:02d}.png').convert('RGBA'))
            boxes['book'][j] = RT.crop_save(b, f'out/book/book-{j:02d}.webp')
            a = warp_q(tex, origin, to_q(K_of(p)))
            sh = np.zeros(a.shape + (4,), np.uint8); sh[..., 0], sh[..., 1], sh[..., 2] = RT.SHADOW_RGB
            sh[..., 3] = np.round(np.clip(a * RT.SHADOW_PEAK, 0, 1) * 255).astype(np.uint8)
            boxes['shadow'][j] = RT.crop_save(sh, f'out/book/book-shadow-{j:02d}.webp')
            print(j, boxes['book'][j], boxes['shadow'][j], flush=True)
        json.dump(boxes, open('out/book/boxes.json', 'w'), indent=1)
