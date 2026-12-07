#!/usr/bin/env python3
"""Glaze a window plate: make its glass panes transparent so a room placed behind it shows through (gate 4ba).

The library window photograph (U2-library-window) shows its own interior, a pale arched hall, through the glass; the push
through that glass then landed in a different room (Unit 3's reading room). This writes a twin of the plate with alpha:
the frame, the glazing bars and the stone stay opaque; the panes are transparent, so the reading room, mounted behind the
window in depth, is what the glass shows all through the push, and the landing is that same room.

Pane geometry (pixels of the 3840x2160 plate, measured on the median column and row luma profiles, see the gate row 4ba):
  - the rectangular lights lie between the bars measured below (frame and bar edges at the luma's half-way crossing);
  - the fanlight above the transom is found from the image: pixels brighter than the bars (luma ramp FAN_LO..FAN_HI)
    inside the arch, components touching the transom, holes filled. Bars there are radial, so geometry is not used.
Edges are feathered by FEATHER px (Gaussian) so the bars keep an anti-aliased edge at every zoom of the push.

Usage: python3 tools/glaze.py SRC.jpg OUT.png [--preview OUT_PREVIEW.jpg]
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

X0, Y0 = 1640, 280                     # crop origin of the measurements below (window bbox in the plate)
# vertical edges of the glass (inner frame and bars), crop px: left frame inner edge, bar 1, bar 2 (middle), bar 3, right frame
COLS = [(0, 50), (193, 211), (364, 374), (528, 546), (684, 740)]
# horizontal: transom (top of the rectangular lights), two bars, the sill
ROWS = [(344, 395), (660, 674), (909, 920), (1243, 1300)]
FAN_LO, FAN_HI = 45, 80                # luma: <= LO is bar/frame (opaque), >= HI is glass (transparent)
FAN_TOP = 40                           # the fanlight's glass starts below this row (crop px)
INSET = 1.0                            # px the pane edge sits inside the measured half-way line, so no interior fringe survives
FEATHER = 1.2                          # px, Gaussian sigma of the edge
ISLAND = 400                           # px: opaque islands smaller than this inside the glass are old-interior detail
CORE_INSET = 2                         # px
BAND = 9                               # px ring round each pane where lit bleed counts as glass


def matte(lum):
    """Return glass coverage (1 = clear glass) for the window crop (luma array, crop px)."""
    h, w = lum.shape
    g = np.zeros((h, w), float)
    # rectangular lights: every cell between consecutive bars
    for (c0, c1), (c2, c3) in zip(COLS, COLS[1:]):
        for (r0, r1), (r2, r3) in zip(ROWS, ROWS[1:]):
            g[int(r1 + INSET):int(r2 - INSET), int(c1 + INSET):int(c2 - INSET)] = 1
    # fanlight: bright components inside the arch, above the transom
    fan = lum[:ROWS[0][0]] >= (FAN_LO + FAN_HI) / 2
    fan[:FAN_TOP] = False
    fan[:, :COLS[0][1]] = False; fan[:, COLS[-1][0]:] = False
    lab, n = ndimage.label(fan)
    keep = np.zeros_like(fan)
    for i in range(1, n + 1):
        m = lab == i
        ys, xs = np.nonzero(m)
        if m.sum() > 4000:                                 # a pane, not a highlight on the frame or the stone
            keep |= ndimage.binary_fill_holes(m)
    soft = np.clip((lum[:ROWS[0][0]] - FAN_LO) / (FAN_HI - FAN_LO), 0, 1)
    # inside a kept pane, coverage follows the luma ramp only near its edge (one feather-width band), so dark detail in the
    # glass (the ceiling's coffers) never reads as a bar
    core = ndimage.binary_erosion(keep, iterations=3)
    g[:ROWS[0][0]] = np.where(core, 1.0, np.where(keep, soft, 0.0))
    # the interior's light bleeds a few px onto the bars and the frame in the photograph (lens softness), so a hard pane
    # edge left a thin warm fringe of the old room (first try). In a BAND px ring round every pane, coverage follows the
    # luma ramp: lit pixels are glass, dark ones bar.
    pane = g > 0.5
    ring = ndimage.binary_dilation(pane, iterations=BAND) & ~pane
    ramp = np.clip((lum - FAN_LO) / (FAN_HI - FAN_LO), 0, 1)
    g = np.where(ring, np.maximum(g, ramp), g)
    # dark detail of the old interior right at a pane edge (book spines) stays as small opaque islands in the ring: an
    # island of fewer than ISLAND px not joined to the bars is glass
    lab, n = ndimage.label(g <= 0.5)
    sizes = ndimage.sum(np.ones_like(g), lab, range(1, n + 1))
    small = np.isin(lab, 1 + np.nonzero(sizes < ISLAND)[0])
    g[small] = 1.0
    # the bars of the rectangular lights keep a solid core (the chandelier lights the middle bar to glass brightness, so
    # the ramp alone ate it, second try): the measured bar less CORE_INSET px each side is always opaque
    top, bot = ROWS[0][1], ROWS[-1][0]
    for c0, c1 in COLS[1:-1]:
        g[top:bot, int(c0 + CORE_INSET):int(c1 - CORE_INSET)] = 0
    for r0, r1 in ROWS[1:-1]:
        g[int(r0 + CORE_INSET):int(r1 - CORE_INSET), COLS[0][1]:COLS[-1][0]] = 0
    return ndimage.gaussian_filter(g, FEATHER)


def main():
    a = sys.argv[1:]
    src, out = a[0], a[1]
    prev = a[a.index('--preview') + 1] if '--preview' in a else None
    im = Image.open(src).convert('RGB')
    rgb = np.asarray(im)
    lum = np.asarray(im.convert('L')).astype(float)
    crop = lum[Y0:Y0 + 1300, X0:X0 + 740]
    glass = matte(crop)
    # the old interior's light on the bars (the chandelier's glare on the middle bar) has no source in the new room: in the
    # bar zones of the rectangular lights, lit bar pixels take the bars' own median colour
    rgb = rgb.copy()
    bz = np.zeros(crop.shape, bool); top, bot = ROWS[0][1], ROWS[-1][0]
    for c0, c1 in COLS[1:-1]: bz[top:bot, c0:c1] = True
    for r0, r1 in ROWS[1:-1]: bz[r0:r1, COLS[0][1]:COLS[-1][0]] = True
    sub = rgb[Y0:Y0 + 1300, X0:X0 + 740]
    bar_col = np.median(sub[bz & (crop < 30)], axis=0)
    lit = bz & (glass < 0.5) & (crop > 40)
    k = np.clip((crop - 40) / 40, 0, 1)[..., None] * lit[..., None]
    sub[:] = np.round(sub * (1 - k) + bar_col * k).astype(np.uint8)
    alpha = np.full(lum.shape, 255, np.uint8)
    alpha[Y0:Y0 + 1300, X0:X0 + 740] = np.round(255 * (1 - glass)).astype(np.uint8)
    rgba = Image.fromarray(np.dstack([rgb, alpha]), 'RGBA')
    if out.endswith('.webp'): rgba.save(out, quality=92, alpha_quality=100, method=6)   # lossy colour, lossless alpha: 0.85 MB
    else: rgba.save(out, optimize=True)
    clear = (alpha[Y0:Y0 + 1300, X0:X0 + 740] < 8).sum()
    print(f'{out}: {im.size[0]}x{im.size[1]} RGBA; clear glass {clear} px ({clear / (1300 * 740):.1%} of the window box)')
    if prev:   # the plate over a magenta field, cropped to the window, to check the matte by eye
        c = np.asarray(Image.open(out))[Y0 - 40:Y0 + 1340, X0 - 40:X0 + 780].astype(float)
        k = c[..., 3:4] / 255
        Image.fromarray(np.uint8(c[..., :3] * k + np.array([230, 0, 200]) * (1 - k))).save(prev, quality=90)


if __name__ == '__main__':
    main()
