#!/usr/bin/env python3
"""Unit 14 keepout boxes (row 65983 CTX-U14-DESC-MOVES-2312).

jobstats unit_desc_empty_moves flagged desc_v4.json 13/13, but measured:
moves filled 13/13 (sourced, untouched), keepout missing 13/13. This
fills keepout only, Unit 9/11 pattern: keepout = picture-content boxes
a balloon must not cover, measured from the panels_v5 images desc_v4
pairs with (build_pdf_u14_v5.py) using the same content mask
(luminance >60 or edge >50, density-blurred >0.06), with each panel's
own balloon_boxes from desc_v4 masked out (+0.01 pad) so no keepout
box can overlap a placed balloon. Content summarised on an 8x5 grid:
a cell counts when >2% of it is content and it does not intersect a
balloon box; horizontal runs merge into one box. Asserts: keepout
non-empty 13/13, moves still 13/13, zero keepout/balloon overlaps.
usage: keepouts_v4.py  (rewrites desc_v4.json in place)
"""
import json, os
import numpy as np
from PIL import Image, ImageFilter

H = os.path.dirname(os.path.abspath(__file__))
COLS, ROWS = 8, 5


def mask(img):
    L = img.convert('L')
    a = np.asarray(L, float)
    e = np.asarray(L.filter(ImageFilter.FIND_EDGES), float)
    m0 = ((a > 60) | (e > 50)).astype('uint8') * 255
    d = np.asarray(Image.fromarray(m0).filter(ImageFilter.BoxBlur(4)), float) / 255
    return d > 0.06


def overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def keepout_for(panel):
    img = Image.open(os.path.join(H, 'panels_v5', panel['img']))
    W, Hh = img.size
    m = mask(img)
    bbs = panel['balloon_boxes']
    for bb in bbs:
        m[int(max(0, bb[1] - 0.01) * Hh):int(min(1, bb[3] + 0.01) * Hh),
          int(max(0, bb[0] - 0.01) * W):int(min(1, bb[2] + 0.01) * W)] = False
    boxes = []
    for r in range(ROWS):
        run = None
        for c in range(COLS + 1):
            keep = False
            if c < COLS:
                cell = m[r * Hh // ROWS:(r + 1) * Hh // ROWS,
                         c * W // COLS:(c + 1) * W // COLS]
                box = [c / COLS, r / ROWS, (c + 1) / COLS, (r + 1) / ROWS]
                keep = cell.mean() > 0.02 and not any(
                    overlap(box, [bb[0] - 0.005, bb[1] - 0.005,
                                  bb[2] + 0.005, bb[3] + 0.005]) for bb in bbs)
            if keep and run is None:
                run = c
            if not keep and run is not None:
                boxes.append([round(run / COLS, 3), round(r / ROWS, 3),
                              round(c / COLS, 3), round((r + 1) / ROWS, 3)])
                run = None
    return boxes


if __name__ == '__main__':
    D = json.load(open(os.path.join(H, 'desc_v4.json')))
    for p in D['panels']:
        assert p.get('moves'), f"P{p['panel']}: moves empty (not this job)"
        boxes = keepout_for(p)
        assert boxes, f"P{p['panel']}: no keepout measured"
        assert not any(overlap(k, bb) for k in boxes
                       for bb in p['balloon_boxes']), \
            f"P{p['panel']}: keepout overlaps a balloon box"
        p['keepout'] = boxes
        p['keepout_src'] = ('keepouts_v4.py: content-mask boxes from '
                            'panels_v5/' + p['img'] +
                            ', balloon_boxes masked out (desc_v4.json)')
    D['keepout_method'] = ('content boxes balloons must not cover, measured '
                           'by keepouts_v4.py from panels_v5 images, '
                           'balloon_boxes masked out; 0 overlaps with '
                           'balloon_boxes (row 65983)')
    json.dump(D, open(os.path.join(H, 'desc_v4.json'), 'w'),
              indent=1, ensure_ascii=False)
    n = sum(1 for p in D['panels'] if p.get('keepout'))
    mv = sum(1 for p in D['panels'] if p.get('moves'))
    print(f"keepout non-empty {n}/{len(D['panels'])} panels, "
          f"moves {mv}/{len(D['panels'])}; "
          f"boxes per panel {[len(p['keepout']) for p in D['panels']]}")
