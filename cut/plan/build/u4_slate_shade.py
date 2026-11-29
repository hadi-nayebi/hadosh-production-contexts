"""Unit 4: the slate with the window light's lift reduced where the chalk is written (gate 3e, STANDARDS T6/R5).

The sun shafts in U4-classroom cross the left half of the slate. Chalk written across them measured 1.8-2.9:1 (R5), against
T6's 4.5:1 (3:1 for the T3 title). This writes a derived plate, U4-slate-shade.png: the slate's writing area cut from the
same photograph, with the light's lift above the unlit slate scaled by KEEP in linear light. The shafts stay visible on the
slate (weaker), and unchanged on the wall, frame and rail. Mounted by build_u4.py over the classroom plate, under the chalk.

Method: linear-light luminance, a wide Gaussian (sigma SIGMA u) as the illumination field I; the unlit slate level B is the
BASE_Q quantile of I over the area; every pixel is multiplied by (B + KEEP (I - B)) / I where I > B. Edges are feathered
by the builder (edgeFade), so the layer meets the untouched plate without a seam.
"""
import sys, pathlib
import numpy as np
from PIL import Image
from scipy import ndimage

CUT = pathlib.Path(__file__).resolve().parents[2]
SRC = CUT / 'units/04-board/assets/img/U4-classroom.jpg'
OUT = CUT / 'units/04-board/assets/img/U4-slate-shade.png'
AREA = (268.0, 53.0, 750.0, 271.0)     # world (= plate) units: the slate down to its lower edge (272); the promises row's descenders reach it
KEEP, SIGMA, BASE_Q = 0.25, 12.0, 0.20


def to_lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def to_srgb(c): return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055)


def main(keep=KEEP):
    im = Image.open(SRC).convert('RGB'); s = im.width / 1000
    box = tuple(int(round(v * s)) for v in AREA)
    rgb = to_lin(np.asarray(im.crop(box), dtype=np.float64) / 255)
    L = rgb @ np.array([0.2126, 0.7152, 0.0722])
    I = ndimage.gaussian_filter(L, SIGMA * s)
    B = np.quantile(I, BASE_Q)
    g = np.where(I > B, (B + keep * (I - B)) / np.maximum(I, 1e-6), 1.0)
    out = to_srgb(np.clip(rgb * g[..., None], 0, 1))
    Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(OUT)
    print(f'{OUT.name}: {box[2] - box[0]}x{box[3] - box[1]} px, unlit slate L {B:.4f}, lift kept {keep:.0%}, '
          f'brightest field L {I.max():.4f} -> {B + keep * (I.max() - B):.4f}')


if __name__ == '__main__':
    main(float(sys.argv[1]) if len(sys.argv) > 1 else KEEP)
