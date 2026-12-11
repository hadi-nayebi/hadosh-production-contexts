#!/usr/bin/env python3
# J0083 (P059 R5): crop every still to its alpha bbox, save webp q92 (alpha 100, method 6, same as J0041/RT.crop_save),
# record the rect [x, y, w, h] in 1280x720 frame px. Proxies (50 % renders) get rects x2, so they swap 1:1 with finals.
# Book: 145 % renders (book_bl.py) -> rect / 1.45; book shadows re-made by J0041's make_book16b recipe (warp_q).
# Writes out/<set>/<name>.webp and out/rects.json {set: {name: rect}}. Re-runnable (skips nothing; cheap).
import os, sys, json, glob, numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); J41 = os.path.join(os.path.dirname(H), 'J0041-tilt16b')

def crop(src, dst, scale):
    a = np.asarray(Image.open(src).convert('RGBA')); al = a[..., 3]; ys, xs = np.where(al > 0)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    Image.fromarray(a[y0:y1, x0:x1]).save(dst, quality=92, alpha_quality=100, method=6)
    x0, x1, y0, y1 = int(x0), int(x1), int(y0), int(y1)
    return [round(x0 * scale, 2), round(y0 * scale, 2), round((x1 - x0) * scale, 2), round((y1 - y0) * scale, 2)]

def src_tray(i):
    p = f'{H}/raw/tray-{i:02d}.png'
    return p if os.path.exists(p) else f'{J41}/raw/tray-{i:02d}.png'

if __name__ == '__main__':
    what = sys.argv[1:] or ['tray', 'pxtray', 'boats', 'pxboats', 'book']
    rp = f'{H}/out/rects.json'; R = json.load(open(rp)) if os.path.exists(rp) else {}
    if 'tray' in what:
        R['tray'] = {f'tray-{i:02d}': crop(src_tray(i), f'{H}/out/tray/tray-{i:02d}.webp', 1)
                     for i in range(41) if os.path.exists(src_tray(i))}
    if 'pxtray' in what:
        R['tray-px'] = {os.path.basename(f)[:-4]: crop(f, f'{H}/out/tray-px/{os.path.basename(f)[:-4]}.webp', 2)
                        for f in sorted(glob.glob(f'{H}/px/tray-*-px.png'))}
    if 'boats' in what:
        R['boats'] = {os.path.basename(f)[:-4]: crop(f, f'{H}/out/boats/{os.path.basename(f)[:-4]}.webp', 1)
                      for f in sorted(glob.glob(f'{H}/raw/boats/*.png'))}
    if 'pxboats' in what:
        R['boats-px'] = {os.path.basename(f)[:-4]: crop(f, f'{H}/out/boats-px/{os.path.basename(f)[:-4]}.webp', 2)
                         for f in sorted(glob.glob(f'{H}/px/boats/*.png'))}
    if 'book' in what:
        sys.path.insert(0, J41); cwd = os.getcwd(); os.chdir(J41)
        import make_book16b as MB
        from tiltcam16b import K_of, to_q
        RT = MB.RT; os.chdir(cwd)
        ps = json.load(open(f'{J41}/poses.json'))['p']
        verts = np.load('/home/hatch/workspace/section-zero/polish/b009-assets/tilt-book/raw/book_world_verts.npy')
        tex, origin = RT.shadow_texture(verts); R['book'] = {}; R['book-shadow'] = {}
        os.makedirs(f'{H}/out/book', exist_ok=True)
        for j, p in enumerate(ps):
            f = f'{H}/raw/book-{j:02d}.png'; f = f if os.path.exists(f) else f'{J41}/raw/book-{j:02d}.png'
            if not os.path.exists(f): continue
            b = np.asarray(Image.open(f).convert('RGBA'))
            R['book'][f'book-{j:02d}'] = RT.crop_save(b, f'{H}/out/book/book-{j:02d}.webp')
            a = MB.warp_q(tex, origin, to_q(K_of(p)))
            sh = np.zeros(a.shape + (4,), np.uint8); sh[..., 0], sh[..., 1], sh[..., 2] = RT.SHADOW_RGB
            sh[..., 3] = np.round(np.clip(a * RT.SHADOW_PEAK, 0, 1) * 255).astype(np.uint8)
            R['book-shadow'][f'book-shadow-{j:02d}'] = RT.crop_save(sh, f'{H}/out/book/book-shadow-{j:02d}.webp')
    json.dump(R, open(rp, 'w'), indent=1)
    print({k: len(v) for k, v in R.items()})
