"""J0069 / P054b+c word tags (p054bc: yacht moved off the size column, runabout moved below the runabout, clear of the canoe/kayak rise) (copy of J0065 make_ink.py; only LABELS, file prefix and json name changed). J0065 / P048: handwritten ink labels lying ON the tray plane.
Text is typeset in Kalam Bold (SIL OFL 1.1, google/fonts ofl/kalam), elongated along the tray's depth the way
pavement word markings are (MUTCD 2009 §3B.20: word markings elongated in the direction of view so they read
foreshortened), then projected through the tray-floor homography (fitted to the B021+ grid: square cells,
corners 302.94,244.81 / 1113.59,245.02 / 1220.02,620.04 / 209.78,620.41) so the ink keystones with the grid.
Ink: dark brown (34,24,13), no backing, slight pressure variation in opacity, soft 0.5 px edge. Output 4x webp."""
import json, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '.')
from homog import H, Hi, P, Pinv
FONT = '/home/hatch/workspace/section-zero/polish/assets-intake/fonts/ofl_kalam_Kalam-Bold.ttf'
INK = (34, 24, 13)
SS = 4            # output supersampling (asset = 4x display)
S = 700           # plane canvas px per grid cell
LABELS = [
  # id, text, screen x of left end, screen baseline y, cap px on screen, width factor q, rotation deg (in plane), seed
  ('galleon', 'galleon', 742, 300, 34, 1.00, -1.0, 4),
  ('yacht', 'yacht', 822, 470, 34, 1.00, 0.8, 5),
  ('runabout', 'runabout', 224, 598, 34, 0.95, -0.6, 6),
]
def local_scales(u, v):
    x0, y0 = P(u, v); x1, _ = P(u + 0.01, v); _, y1 = P(u, v + 0.01)
    return (x1 - x0) / 0.01, (y1 - y0) / 0.01
def make(lid, text, sx, sy, C, q, rot, seed):
    u0, v0 = Pinv(sx, sy)                     # baseline-left on the plane
    F = ImageFont.truetype(FONT, 400)
    capb = F.getbbox('H'); cap = capb[3] - capb[1]
    tb = F.getbbox(text)
    su, sv = local_scales(u0 + 1.5, v0)
    W_screen = (tb[2] - tb[0]) / cap * C * q
    cap_cells = C / sv; w_cells = W_screen / su
    # render natural text, baseline at known row
    pad = 60
    img = Image.new('L', (tb[2] - tb[0] + 2 * pad, 700), 0)
    d = ImageDraw.Draw(img); base = 500
    d.text((pad - tb[0], base), text, font=F, fill=255, anchor='ls')
    # resample to plane canvas: x scale, y scale (anisotropic = elongation along depth)
    kx = w_cells * S / (tb[2] - tb[0]); ky = cap_cells * S / cap
    img = img.resize((max(1, int(img.width * kx)), max(1, int(img.height * ky))), Image.LANCZOS)
    bx, by = pad * kx, base * ky              # baseline-left inside resized image
    img = img.rotate(rot, resample=Image.BICUBIC, expand=False, center=(bx, by))
    # pressure variation: low-frequency noise on opacity 0.93..1.0
    rng = np.random.default_rng(seed)
    n = rng.random((max(2, img.height // 90), max(2, img.width // 90)))
    n = Image.fromarray((n * 255).astype('uint8')).resize(img.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(40))
    a = np.asarray(img, dtype=np.float32) / 255 * (0.93 + 0.07 * np.asarray(n, dtype=np.float32) / 255)
    plane = Image.fromarray((a * 255).clip(0, 255).astype('uint8'))
    # canvas origin in plane cells
    cu, cv = u0 - bx / S, v0 - by / S
    # screen bbox of the canvas corners
    corners = [P(cu + x / S, cv + y / S) for x, y in [(0, 0), (plane.width, 0), (plane.width, plane.height), (0, plane.height)]]
    xs = [c[0] for c in corners]; ys = [c[1] for c in corners]
    ox, oy = int(np.floor(min(xs))) - 2, int(np.floor(min(ys))) - 2
    ow, oh = int(np.ceil(max(xs))) + 2 - ox, int(np.ceil(max(ys))) + 2 - oy
    # output px (X,Y) at 4x -> screen (X/SS+ox, Y/SS+oy) -> plane (u,v) -> canvas ((u-cu)*S, (v-cv)*S)
    B = np.array([[1 / SS, 0, ox], [0, 1 / SS, oy], [0, 0, 1]])
    A = np.array([[S, 0, -cu * S], [0, S, -cv * S], [0, 0, 1]])
    M = A @ Hi @ B; M = M / M[2, 2]
    out = plane.transform((ow * SS, oh * SS), Image.PERSPECTIVE, tuple(M.flatten()[:8]), Image.BICUBIC)
    out = out.filter(ImageFilter.GaussianBlur(0.5 * SS * 0.5))
    bb = out.getbbox(); out = out.crop(bb)
    rgba = Image.new('RGBA', out.size, INK + (0,)); rgba.putalpha(out)
    name = f'J0069-ink-{lid}.webp'
    rgba.save(name, lossless=True)
    box = [round(ox + bb[0] / SS, 2), round(oy + bb[1] / SS, 2), round(out.width / SS, 2), round(out.height / SS, 2)]
    # measured cap on screen at the first capital
    return dict(id=lid, file=name, box=box, cap_target=C, plane_anchor=[round(u0, 3), round(v0, 3)], su=round(su, 1), sv=round(sv, 1), elong=round((cap_cells / w_cells) / (cap / (tb[2] - tb[0])), 2))
if __name__ == '__main__':
    res = [make(*L) for L in LABELS]
    json.dump(res, open('ink_boxes_J0069.json', 'w'), indent=1); print(json.dumps(res, indent=1))
