#!/usr/bin/env python3
"""Unit 10 keepout boxes (row 65863 CTX-U10-DESC-MOVES-2312).

desc_v2 panels already carry sourced `moves` text 25/25; jobstats
unit_desc_empty_moves still listed unit-10/desc_v2.json:25/25 because
its count is `not moves or not keepout` and no panel had keepout.

keepout = picture-content boxes a balloon must not cover. Measured from
the lettered panels_v2 images with the same content mask
panels_u10_v2.py used to place the balloons (luminance >60 or edge >50,
density-blurred >0.08), with the lettered balloon_boxes from
panels_v2.json masked out (+0.01 pad) so no keepout box can overlap a
placed balloon. Content is summarised on an 8x5 grid: a cell counts when
>2% of it is content and it does not intersect a balloon box; horizontal
runs of cells merge into one box. Silent panels included. Asserts:
keepout non-empty 25/25, moves non-empty 25/25, and zero
keepout/balloon-box overlaps.
usage: keepouts_v2.py  (rewrites desc_v2.json in place)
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
    return d > 0.08


def overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def keepout_for(panel_meta):
    img = Image.open(os.path.join(H, 'panels_v2', panel_meta['img']))
    W, Hh = img.size
    m = mask(img)
    bbs = panel_meta['balloon_boxes']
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
    return boxes, bbs


def apply(desc_panels, panels_meta):
    meta = {p['panel']: p for p in panels_meta}
    for p in desc_panels:
        assert p.get('moves'), f"P{p['panel']}: moves empty"
        boxes, bbs = keepout_for(meta[p['panel']])
        assert boxes, f"P{p['panel']}: no keepout measured"
        assert not any(overlap(k, bb) for k in boxes for bb in bbs), \
            f"P{p['panel']}: keepout overlaps a balloon box"
        p['keepout'] = boxes
        p['balloon_boxes'] = bbs
        p['keepout_src'] = ('keepouts_v2.py: content-mask boxes from '
                            'panels_v2/' + meta[p['panel']]['img'] +
                            ', balloon_boxes masked out (panels_v2.json)')
    return desc_panels


if __name__ == '__main__':
    D = json.load(open(os.path.join(H, 'desc_v2.json')))
    PV = json.load(open(os.path.join(H, 'panels_v2.json')))['panels']
    apply(D['panels'], PV)
    D['keepout_method'] = ('content boxes balloons must not cover, measured '
                           'by keepouts_v2.py from panels_v2 lettered '
                           'balloon placement; 0 overlaps with balloon_boxes')
    json.dump(D, open(os.path.join(H, 'desc_v2.json'), 'w'),
              indent=1, ensure_ascii=False)
    n = sum(1 for p in D['panels'] if p.get('keepout'))
    mv = sum(1 for p in D['panels'] if p.get('moves'))
    print(f"moves non-empty {mv}/{len(D['panels'])}; "
          f"keepout non-empty {n}/{len(D['panels'])} panels; "
          f"boxes per panel {[len(p['keepout']) for p in D['panels']]}")
