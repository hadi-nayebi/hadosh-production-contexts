#!/usr/bin/env python3
"""Unit 9 desc_v3 (row 11642 remainder): retime desc_v1 to the LIVE audio layer and
re-measure keepout on the v3 real-3D panels.

Times: derived, never typed. Beat windows come from the compartment mirror
(work/compartments/wt, v99 live 2026-12-13 18:25) resolved by the player's own
scene_sequence resolver: unit-09 = film 676.003-755.000 s. desc t0/t1 are SPEECH
onset/end on the unit clock (beat start + lead_s .. beat end - tail_s; silent
B085.1 = its 3.0 s hold), with film_t0/film_t1 alongside. Panels sharing a beat
split the speech span at the v1 fraction. Narration is asserted byte-exact
against TRANSCRIPT_LOCKED.md via the compartment beats' written.narration.
Keepout: same content-mask method as keepouts_v1.py, measured on panels_v3
lettered images with balloon_boxes from panels_v3.json masked out; asserts
keepout non-empty 15/15 and 0 keepout/balloon overlaps.
usage: make_desc_v3.py  (writes desc_v3.json)"""
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter

H = os.path.dirname(os.path.abspath(__file__))
WT = os.path.normpath(os.path.join(H, '..', '..', '..', '..', 'work', 'compartments', 'wt'))
sys.path.insert(0, os.path.join(WT, 'system', 'capture'))
import scene_include  # noqa: E402

COLS, ROWS = 8, 5


def mask(img):
    L = img.convert('L')
    a = np.asarray(L, float)
    e = np.asarray(L.filter(ImageFilter.FIND_EDGES), float)
    m0 = ((a > 75) | (e > 60)).astype('uint8') * 255
    d = np.asarray(Image.fromarray(m0).filter(ImageFilter.BoxBlur(4)), float) / 255
    return d > 0.10


def overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def keepout_for(meta):
    img = Image.open(os.path.join(H, 'panels_v3', meta['img']))
    W, Hh = img.size
    m = mask(img)
    bbs = [b['box'] for b in meta['balloon_boxes']]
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


MOVES_FIX = [
    ("Opens where Unit 8 ended (English beam tagged): camera settles in English local space at the beam tip",
     "Opens where Unit 8 ended (English direction tagged): camera settles in English local space at the tip of the thick gold English tube arrow"),
    ("beams settle into loose families", "directions settle into loose families"),
    ("a glowing paper page", "a bent paper slab with thickness, lit in three strips"),
    ("both local spaces (English left, Spanish right) glow on their directions",
     "both local spaces (English left, Spanish right) sit at the tips of their lit tube directions"),
]


def main():
    spec = scene_include.load(os.path.join(
        WT, 'system', 'scenes', 'section-zero-b001-035.final.json'))
    beats = {b['id']: b for b in spec['beats']}
    unit = [u for u in spec['units'] if u['id'] == 'unit-09'][0]
    u0 = unit['start']
    D = json.load(open(os.path.join(H, 'desc_v1.json')))
    locked = open(os.path.join(H, 'TRANSCRIPT_LOCKED.md')).read()
    out_beats = {}
    for bid, v in D['beats'].items():
        b = beats[bid]
        narr = (b.get('written') or {}).get('narration', '')
        if v['syl']:
            assert narr == v['text'] and narr in locked, (bid, narr)
            t0, t1 = b['start'] + b['timing']['lead_s'], b['end'] - b['timing']['tail_s']
        else:
            t0, t1 = b['start'], b['end']
        out_beats[bid] = dict(text=v['text'], t0=round(t0 - u0, 3), t1=round(t1 - u0, 3),
                              film_t0=round(t0, 3), film_t1=round(t1, 3),
                              beat_start=round(b['start'], 3), beat_end=round(b['end'], 3),
                              syl=v['syl'], line=v['line'])
    meta = {p['panel']: p for p in
            json.load(open(os.path.join(H, 'panels_v3.json')))['panels']}
    panels = []
    for p in D['panels']:
        q = dict(p)
        ob, vb = out_beats[p['beat']], D['beats'][p['beat']]
        frac0 = (p['t0'] - vb['t0']) / (vb['t1'] - vb['t0'])
        frac1 = (p['t1'] - vb['t0']) / (vb['t1'] - vb['t0'])
        q['t0'] = round(ob['t0'] + frac0 * (ob['t1'] - ob['t0']), 3)
        q['t1'] = round(ob['t0'] + frac1 * (ob['t1'] - ob['t0']), 3)
        q['film_t0'] = round(ob['film_t0'] + frac0 * (ob['film_t1'] - ob['film_t0']), 3)
        q['film_t1'] = round(ob['film_t0'] + frac1 * (ob['film_t1'] - ob['film_t0']), 3)
        q['frame_t'] = round((q['t0'] + q['t1']) / 2, 3)
        for a, bb in MOVES_FIX:
            q['moves'] = q['moves'].replace(a, bb)
        boxes, bbs = keepout_for(meta[p['panel']])
        assert boxes, f"P{p['panel']}: no keepout measured"
        assert not any(overlap(k, bb) for k in boxes for bb in bbs), \
            f"P{p['panel']}: keepout overlaps a balloon box"
        q['keepout'] = boxes
        q['balloon_boxes'] = bbs
        q['keepout_src'] = ('make_desc_v3.py: content-mask boxes from panels_v3/'
                            + meta[p['panel']]['img']
                            + ', balloon_boxes masked out (panels_v3.json)')
        panels.append(q)
    out = dict(
        version='v3',
        clock=('unit clock = live audio layer (compartment mirror v99, resolved by '
               'scene_sequence): unit-09 film %.3f-%.3f s; t0/t1 = speech onset/end '
               '(lead_s/tail_s values), film_t0/film_t1 alongside; row 11236 takes'
               % (u0, unit['end'])),
        panels=panels, beats=out_beats,
        keepout_method=('content boxes balloons must not cover, measured by '
                        'make_desc_v3.py from panels_v3 lettered balloon placement; '
                        '0 overlaps with balloon_boxes'))
    json.dump(out, open(os.path.join(H, 'desc_v3.json'), 'w'),
              indent=1, ensure_ascii=False)
    print('unit film', u0, unit['end'], 'total', round(unit['end'] - u0, 3))
    for bid, v in out_beats.items():
        print(bid, v['t0'], v['t1'], 'film', v['film_t0'], v['film_t1'])
    print('keepout non-empty', sum(1 for p in panels if p['keepout']), '/', len(panels),
          'boxes/panel', [len(p['keepout']) for p in panels])


if __name__ == '__main__':
    main()
