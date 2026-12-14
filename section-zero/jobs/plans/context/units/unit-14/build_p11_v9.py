#!/usr/bin/env python3
"""UPDF-FIX3-U14P11-1214 (row 40131): re-centre P11 page over speech icon/track end.
Base = p11_v8.jpg (Drive 1zD5VucE0NZIei3LSfcNICtKrr1YbHurM, 917113B,
sha256 c13ddd8a...): seamless ghost patch, glow trail, icon all kept.
Old page 150x84 cx1788 cy748 sat right of computer, disconnected from
track end. Fix: restore background behind old page from p11_v3 (same
2096x1184 frame, clean floor/desk there; feathered mask, sliver area
y>900 untouched so v8 seamless patch stays), then perspective-warp the
SAME parchment page texture to a smaller quad centred over the icon:
bbox x1692-1802 (cx1747, icon cx~1745), y774-833, top below computer
base bottom (~765), left edge diagonal clearing keyboard right tip
(~1698,810), bottom above icon top (~837)."""
import os, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

H = os.path.dirname(os.path.abspath(__file__))
v8 = Image.open(os.path.join(H, 'v9work/p11_v8.jpg')).convert('RGB')
v3 = Image.open(os.path.join(H, 'panels_v4/p11_v3.jpg')).convert('RGB')
W, Hh = v8.size
assert v3.size == v8.size == (2096, 1184)

# --- extract old page texture before erasing it
page_tex = v8.crop((1709, 709, 1855, 788))  # 146x79 parchment + wavy lines

# --- erase old page: feathered polygon mask, donor = v3 same-frame background
img = v8.copy()
mask = Image.new('L', (W, Hh), 0)
ImageDraw.Draw(mask).polygon(
    [(1696, 698), (1868, 698), (1872, 796), (1698, 798)], fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(5))
img = Image.composite(v3, img, mask)

# --- warm halo behind new page (clipped clear of icon top / keyboard)
halo = Image.new('RGBA', (W, Hh), (0, 0, 0, 0))
ImageDraw.Draw(halo).ellipse([1662, 752, 1832, 842], fill=(255, 196, 92, 46))
halo = halo.filter(ImageFilter.GaussianBlur(26))
hd = ImageDraw.Draw(halo)
hd.rectangle([0, 834, W, Hh], fill=(0, 0, 0, 0))     # icon intact
hd.rectangle([0, 0, 1686, Hh], fill=(0, 0, 0, 0))    # keyboard/computer intact
img = Image.alpha_composite(img.convert('RGBA'), halo)

# --- perspective-warp page texture onto target quad
quad = [(1692, 776), (1802, 774), (1800, 831), (1714, 833)]  # TL TR BR BL
# solve perspective coefficients mapping output -> source
def find_coeffs(target, source):
    matrix = []
    for (x, y), (u, v) in zip(target, source):
        matrix.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        matrix.append([0, 0, 0, x, y, 1, -v * x, -v * y])
    A = np.array(matrix, float)
    B = np.array(source, float).reshape(8)
    return np.linalg.solve(A, B)

tw, th = page_tex.size
coeffs = find_coeffs(quad, [(0, 0), (tw, 0), (tw, th), (0, th)])
warped = page_tex.transform((W, Hh), Image.PERSPECTIVE, coeffs,
                            Image.BICUBIC).convert('RGBA')
pmask = Image.new('L', (W, Hh), 0)
ImageDraw.Draw(pmask).polygon(quad, fill=255)
pmask = pmask.filter(ImageFilter.GaussianBlur(1.2))

# soft shadow first (offset quad, desk only)
shadow = Image.new('RGBA', (W, Hh), (0, 0, 0, 0))
ImageDraw.Draw(shadow).polygon(
    [(x + 5, y + 7) for x, y in quad], fill=(28, 16, 6, 95))
shadow = shadow.filter(ImageFilter.GaussianBlur(6))
sd = ImageDraw.Draw(shadow)
sd.rectangle([0, 836, W, Hh], fill=(0, 0, 0, 0))
img = Image.alpha_composite(img, shadow)
img.paste(warped, (0, 0), pmask)
# ink edge on page quad
ImageDraw.Draw(img, 'RGBA').line(quad + [quad[0]], fill=(74, 52, 32, 190), width=3)

out = os.path.join(H, 'panels_v9/p11_v9.jpg')
os.makedirs(os.path.dirname(out), exist_ok=True)
img.convert('RGB').save(out, quality=92)
b = open(out, 'rb').read()
print(out, len(b), hashlib.sha256(b).hexdigest())
print('page bbox x1692-1802 cx1747 y774-833; icon cx~1745 top~837')
# frozen checks vs v8: balloon, icon interior, markers/track, sliver patch area
a = np.asarray(v8, float); c = np.asarray(Image.open(out).convert('RGB'), float)
for name, (x0, y0, x1, y1) in {
        'balloon': (60, 40, 1300, 170), 'icon_interior': (1680, 865, 1810, 965),
        'words': (380, 850, 760, 960), 'sliver_patch': (1845, 930, 1980, 1030),
        'llm_screen': (1350, 560, 1620, 700)}.items():
    print(name, 'meanabsdiff', round(float(abs(a[y0:y1, x0:x1] - c[y0:y1, x0:x1]).mean()), 3))
diff = (abs(a - c).max(axis=2) > 28)
ys, xs = np.where(diff)
print('changed bbox x', xs.min(), xs.max(), 'y', ys.min(), ys.max(), 'px', int(diff.sum()))
