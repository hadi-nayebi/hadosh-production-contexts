#!/usr/bin/env python3
"""80% GATE = ACTUAL VISUALS (Hadi 2026-12-13 00:23, plans/playbooks/UNIT.md § 80% GATE). Executable, not prose.
A unit PDF may score >= 80 only if EVERY panel has an actual visual:
  - p['visual'] must be 'frame' (a frame from our player, comic-restyled) or 'new' (NEW VISUAL panel created in the
    unit's established style, labelled "NEW VISUAL (not yet in film)");
  - the panel image must not be a black card / empty void: luminance spread and edge content are measured;
  - every comic image appears ONCE in the PDF: no two panels may use byte-identical or pixel-identical images
    (Hadi 23:02 / 00:10 one-copy rule);
  - a panel whose only picture is a proposal (p['visual'] == 'proposal' or missing) fails.
Any failure caps the unit score at 79.
usage: visual_gate.py --test   (planted bad cases must fail, good case must pass)
       from visual_gate import gate; ok, report = gate(panels, panels_dir)
"""
import os, sys, hashlib
import numpy as np
from PIL import Image, ImageFilter

def stats(path):
    a = np.asarray(Image.open(path).convert('L').resize((640, 360)), float)
    e = np.asarray(Image.open(path).convert('L').resize((640, 360)).filter(ImageFilter.FIND_EDGES), float)
    return a.mean(), a.std(), float((e > 40).mean())

def is_empty(path):
    """black card / empty void: almost no structure. Thresholds measured on our own panels:
    Unit 5 v1 black cards std<3, edge<0.001; empty void std~6, edge<0.002; real void panels with arrows edge>0.006."""
    m, s, e = stats(path)
    return (e < 0.004 and s < 12), dict(mean=round(m, 1), std=round(s, 1), edge=round(e, 4))

def pixhash(path):
    return hashlib.sha1(np.asarray(Image.open(path).convert('RGB').resize((320, 180))).tobytes()).hexdigest()

def gate(panels, panels_dir):
    fails, rows, seen = [], [], {}
    for p in panels:
        f = os.path.join(panels_dir, p['img']); n = p['panel']
        v = p.get('visual')
        empty, st = is_empty(f)
        h = pixhash(f)
        why = []
        if v not in ('frame', 'new'): why.append(f'no actual visual (visual={v})')
        if empty: why.append(f'black/empty picture {st}')
        if h in seen: why.append(f'duplicate image of P{seen[h]} (one-copy rule)')
        seen.setdefault(h, n)
        rows.append((n, v, st, why))
        if why: fails.append((n, why))
    return (not fails), {'rows': rows, 'fails': fails}

def capped(score, ok):
    return score if ok else min(score, 79.0)

if __name__ == '__main__' and '--test' in sys.argv:
    import tempfile
    t = tempfile.mkdtemp()
    good = Image.new('RGB', (1280, 720), (10, 14, 24))
    from PIL import ImageDraw
    d = ImageDraw.Draw(good)
    for k in range(13): d.line([640, 360, 640 + 300 * np.cos(k / 2), 360 + 200 * np.sin(k / 2)], fill=(200, 120 + 9 * k, 160), width=4)
    good.save(os.path.join(t, 'good.jpg'))
    Image.new('RGB', (1280, 720), (0, 0, 0)).save(os.path.join(t, 'black.jpg'))
    v = Image.new('RGB', (1280, 720), (8, 11, 18)); ImageDraw.Draw(v).rectangle([0, 400, 1280, 470], fill=(14, 18, 26)); v.save(os.path.join(t, 'void.jpg'))
    good.save(os.path.join(t, 'dup.jpg'))
    ok1, _ = gate([{'panel': 1, 'img': 'good.jpg', 'visual': 'frame'}], t)
    ok2, r2 = gate([{'panel': 1, 'img': 'good.jpg', 'visual': 'frame'}, {'panel': 2, 'img': 'black.jpg', 'visual': 'frame'}], t)
    ok3, r3 = gate([{'panel': 1, 'img': 'void.jpg', 'visual': 'frame'}], t)
    ok4, r4 = gate([{'panel': 1, 'img': 'good.jpg', 'visual': 'proposal'}], t)
    ok5, r5 = gate([{'panel': 1, 'img': 'good.jpg', 'visual': 'new'}, {'panel': 2, 'img': 'dup.jpg', 'visual': 'new'}], t)
    res = dict(good_passes=ok1, black_card_fails=not ok2, empty_void_fails=not ok3, proposal_only_fails=not ok4, duplicate_fails=not ok5,
               cap=capped(87.3, False) == 79.0)
    print(res); sys.exit(0 if all(res.values()) else 1)
