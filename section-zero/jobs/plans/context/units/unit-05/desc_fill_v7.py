#!/usr/bin/env python3
"""Unit 5 desc_v7 moves/keepout fill (row 66023 CTX-U05-DESC-MOVES-2312).

Measured first (2026-12-14 23:45 EST): 53 panels, moves empty 26/53
(the TARGET panels), keepout empty 48/53 (22 v5 panels with
keepout=[] + 26 TARGET panels with no keepout key); jobstats flags a
panel when `not moves or not keepout`, hence 48/53. Only empty fields
are filled; the 4 hand-set keepouts (P1, P9, P10, P11) and existing
moves are untouched. (On the 23:48 run the 26 moves had just been
filled by a concurrent worker, so this script filled keepout 48/48
and moves 0; it fills whichever field is empty.)

moves: verbatim body of the panel's `## P<n>` block in
VISUAL_NARRATION_v7.md (the written visual description the v7 PDF
prints beside the panel) -- sourced, no invented motion. moves_src
cites the block.

keepout: picture-content boxes a balloon must not cover, Unit 9/11
pattern (keepouts_v1.py there): content mask luminance>60 or edge>50,
density-blurred >0.06, summarised on an 8x5 grid (cell counts when
>2% content), horizontal runs merged. Main panels are measured on the
un-lettered panels_v5/pNN.jpg; their balloon_boxes are measured as
the connected components of the lettered-vs-unlettered diff
(out/lettered/pNN.jpg resized to the raw size, max channel diff >40)
and masked out (+0.01 pad, cells intersecting a balloon box excluded)
so no keepout box overlaps a placed balloon. TARGET panels carry no
balloons: measured on img_v6, balloon_boxes=[].
Asserts: moves+keepout non-empty 53/53, zero keepout/balloon overlaps.
usage: desc_fill_v7.py  (rewrites desc_v7.json in place)
"""
import json, os, re
import numpy as np
from PIL import Image, ImageFilter

H = os.path.dirname(os.path.abspath(__file__))
COLS, ROWS = 8, 5


def mask(img):
    L = img.convert('L')
    a = np.asarray(L, float)
    e = np.asarray(L.filter(ImageFilter.FIND_EDGES), float)
    m0 = ((a > 60) | (e > 50)).astype('uint8') * 255
    d = np.asarray(Image.fromarray(m0).filter(ImageFilter.BoxBlur(4)),
                   float) / 255
    return d > 0.06


def overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def balloon_boxes(panel):
    """Lettered-vs-unlettered diff components (main panels only)."""
    if not panel.get('balloons'):
        return []
    raw = Image.open(os.path.join(H, 'panels_v5', panel['img'])).convert('RGB')
    let = Image.open(os.path.join(H, panel['img_v6'])).convert('RGB') \
        .resize(raw.size)
    d = np.abs(np.asarray(raw, float) - np.asarray(let, float)).max(2) > 40
    # downscale 4x for component labelling; balloons are large blobs
    small = d.reshape(d.shape[0] // 4, 4, d.shape[1] // 4, 4).mean((1, 3)) > 0.25
    seen = np.zeros_like(small)
    boxes = []
    for y in range(small.shape[0]):
        for x in range(small.shape[1]):
            if not small[y, x] or seen[y, x]:
                continue
            stack, cells = [(y, x)], []
            seen[y, x] = True
            while stack:
                cy, cx = stack.pop()
                cells.append((cy, cx))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < small.shape[0] and 0 <= nx < small.shape[1] \
                            and small[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
            if len(cells) < 20:  # <0.14% of frame: resize/JPEG noise
                continue
            ys = [c[0] for c in cells]; xs = [c[1] for c in cells]
            boxes.append([round(min(xs) / small.shape[1], 3),
                          round(min(ys) / small.shape[0], 3),
                          round((max(xs) + 1) / small.shape[1], 3),
                          round((max(ys) + 1) / small.shape[0], 3)])
    # merge overlapping boxes (balloon + its tail/text can split)
    merged = True
    while merged:
        merged = False
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                if overlap(boxes[i], boxes[j]):
                    boxes[i] = [min(boxes[i][0], boxes[j][0]),
                                min(boxes[i][1], boxes[j][1]),
                                max(boxes[i][2], boxes[j][2]),
                                max(boxes[i][3], boxes[j][3])]
                    del boxes[j]
                    merged = True
                    break
            if merged:
                break
    return sorted(boxes)


def keepout_for(panel, bbs):
    src = os.path.join(H, 'panels_v5', panel['img']) if panel.get('img') \
        else os.path.join(H, panel['img_v6'])
    img = Image.open(src)
    W, Hh = img.size
    m = mask(img)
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
    return boxes, os.path.relpath(src, H)


if __name__ == '__main__':
    D = json.load(open(os.path.join(H, 'desc_v7.json')))
    md = open(os.path.join(H, 'VISUAL_NARRATION_v7.md'),
              encoding='utf-8').read()
    blocks = {int(m.group(1)): m.group(3).strip() for m in re.finditer(
        r'(?ms)^## P(\d+)\s*—\s*([^\n]*)\n(.*?)(?=^#{1,2} |\Z)', md)}
    filled_moves = filled_keepout = 0
    for p in D['panels']:
        if not p.get('moves'):
            assert p['panel'] in blocks, f"P{p['panel']}: no narration block"
            p['moves'] = blocks[p['panel']]
            p['moves_src'] = ('VISUAL_NARRATION_v7.md ## P%d block '
                              '(verbatim)' % p['panel'])
            filled_moves += 1
        if not p.get('keepout'):
            bbs = balloon_boxes(p)
            boxes, src = keepout_for(p, bbs)
            assert boxes, f"P{p['panel']}: no keepout measured from {src}"
            assert not any(overlap(k, bb) for k in boxes for bb in bbs), \
                f"P{p['panel']}: keepout overlaps a balloon box"
            p['keepout'] = boxes
            p['balloon_boxes'] = bbs
            p['keepout_src'] = ('desc_fill_v7.py: content-mask boxes from '
                                + src + ', balloon_boxes (lettered-vs-raw '
                                'diff) masked out' if bbs else
                                'desc_fill_v7.py: content-mask boxes from '
                                + src + ', no balloons on panel')
            filled_keepout += 1
    bad = [p['panel'] for p in D['panels']
           if not p.get('moves') or not p.get('keepout')]
    assert not bad, f'still empty: {bad}'
    D['keepout_method'] = ('content boxes balloons must not cover; '
                           'hand-set on P1/P9/P10/P11, the rest measured by '
                           'desc_fill_v7.py (Unit 9/11 pattern, balloon '
                           'boxes masked, 0 overlaps)')
    json.dump(D, open(os.path.join(H, 'desc_v7.json'), 'w'),
              indent=1, ensure_ascii=False)
    print(f"filled moves {filled_moves}, keepout {filled_keepout}; "
          f"moves+keepout non-empty {len(D['panels'])}/{len(D['panels'])}; "
          f"boxes per panel {[len(p['keepout']) for p in D['panels']]}")
