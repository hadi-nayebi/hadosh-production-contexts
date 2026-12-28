"""Quadrillion stage 3: measurements on the style-frame renders.

ring  python3 measure.py ring <render.png> <mask.png> [--encoded]
      the glyph mask comes from a Workbench render of the text alone from the same camera (sflib.render_mask), so the
      glyphs are known exactly. Core = median luminance of the glyph pixels eroded by 1 px; ring = pixels 2-6 px out
      from the glyphs (and 3-7 px, reported beside it), its 95th percentile (the shot plan's G4 measure, revision 8.2);
      ratio = (Lmax+0.05)/(Lmin+0.05). --encoded measures the delivered path too: the frame encoded to H.264 at 720p
      (CRF 23 by default, the reviewer's path; SF_CRF overrides, yuv420p), decoded and scaled back to 1080p bicubic.
      Also reports the glyph box, the em from the cap height of the mask (by the font's cap/em ratio given), and
      whether the ring is darker than the frame's same-rows surround beyond 2-7 em (the patch check: a dark halo or
      clear zone shows as ring mean / surround mean < 0.97).
views python3 measure.py views <render.png>   writes the 480x270 and phone-width (390 px) copies beside it
"""
import sys
import os
import subprocess
import json
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, binary_erosion, label


def lin(c):
    return np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)


def lum_img(im):
    c = lin(np.asarray(im.convert('RGB')).astype(np.float32)/255.0)
    return 0.2126*c[..., 0]+0.7152*c[..., 1]+0.0722*c[..., 2]


def encoded(path):
    tmp = '/tmp/_enc'
    os.makedirs(tmp, exist_ok=True)
    mp4 = f'{tmp}/e.mp4'
    out = f'{tmp}/d.png'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-loop', '1', '-i', path, '-t', '0.5', '-r', '30', '-vf',
                    'scale=1280:720:flags=bicubic,format=yuv420p', '-c:v', 'libx264', '-crf', os.environ.get('SF_CRF', '23'), mp4], check=True)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', '0.2', '-i', mp4, '-frames:v', '1', '-vf',
                    'scale=1920:1080:flags=bicubic', out], check=True)
    return Image.open(out)


def ring(render, mask, box=None):
    L = lum_img(render)
    M = np.asarray(Image.open(mask).convert('L')).astype(np.float32)/255.0
    g = M > 0.5
    if box is not None:
        x0, y0, x1, y1 = box
        bb = np.zeros_like(g); bb[y0:y1, x0:x1] = True; g &= bb
    core = np.median(L[binary_erosion(g, iterations=1)])
    d2 = binary_dilation(g, iterations=2); d6 = binary_dilation(g, iterations=6)
    d3 = binary_dilation(g, iterations=3); d7 = binary_dilation(g, iterations=7)
    r26 = d6 & ~d2
    r37 = d7 & ~d3
    light = core > float(np.median(L[r26]))
    q = 0.95 if light else 0.05          # the worst ring pixels: the brightest behind light text, the darkest behind dark text
    p26 = float(np.quantile(L[r26], q)); p37 = float(np.quantile(L[r37], q))
    ratio = lambda a, b: (max(a, b)+0.05)/(min(a, b)+0.05)
    ys, xs = np.where(g)
    out = dict(text='light' if light else 'dark', core=round(float(core), 4), ring26_q=round(p26, 4), ring37_q=round(p37, 4),
               ratio26=round(ratio(core, p26), 2), ratio37=round(ratio(core, p37), 2),
               box=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())])
    # patch check: ring mean vs the same rows 2-7 em away (em ~ box height / 1.1 for one line)
    hgt = ys.max()-ys.min()
    em = hgt/1.05
    near = binary_dilation(g, iterations=max(2, int(0.6*em))) & ~d2
    far = binary_dilation(g, iterations=int(4*em)) & ~binary_dilation(g, iterations=int(2*em))
    rows = np.zeros_like(g); rows[max(0, ys.min()-int(em)):ys.max()+int(em), :] = True
    nm, fm = L[near & rows], L[far & rows]
    out['near_over_far'] = round(float(nm.mean())/max(float(fm.mean()), 1e-6), 3)
    out['ring_inside_title_safe'] = bool(xs.min() >= 96 and xs.max() <= 1824 and ys.min() >= 54 and ys.max() <= 1026)
    return out


def views(path):
    im = Image.open(path).convert('RGB')
    base = os.path.splitext(path)[0]
    im.resize((480, 270), Image.LANCZOS).save(base+'_480.png')
    im.resize((390, 219), Image.LANCZOS).save(base+'_390.png')
    return base+'_480.png', base+'_390.png'


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'ring':
        r = Image.open(sys.argv[2])
        box = None
        if '--box' in sys.argv:
            i = sys.argv.index('--box'); box = [int(v) for v in sys.argv[i+1:i+5]]
        out = dict(render=ring(r, sys.argv[3], box))
        if '--encoded' in sys.argv:
            out['encoded'] = ring(encoded(sys.argv[2]), sys.argv[3], box)
        print(json.dumps(out, default=float))
    elif cmd == 'views':
        print(views(sys.argv[2]))


def em_from_mask(mask, text, font_path):
    """the em on screen from the rendered glyphs: the mask's ink height over the text's ink height in em (fontTools
    glyph bounds); valid for text facing the camera"""
    from fontTools.ttLib import TTFont
    from fontTools.pens.boundsPen import BoundsPen
    f = TTFont(font_path); gs = f.getGlyphSet(); cm = f.getBestCmap(); upm = f['head'].unitsPerEm
    lo, hi = 1e9, -1e9
    for ch in text:
        if ch == ' ' or ord(ch) not in cm:
            continue
        bp = BoundsPen(gs); gs[cm[ord(ch)]].draw(bp)
        if bp.bounds:
            lo = min(lo, bp.bounds[1]); hi = max(hi, bp.bounds[3])
    M = np.asarray(Image.open(mask).convert('L')) > 127
    ys = np.where(M.any(1))[0]
    return float((ys.max()-ys.min()+1)/((hi-lo)/upm))
