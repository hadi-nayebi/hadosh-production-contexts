#!/usr/bin/env python3
"""80% GATE = ACTUAL VISUALS (Hadi 2026-12-13 00:23, plans/playbooks/UNIT.md § 80% GATE). Executable, not prose.
A unit PDF may score >= 80 only if EVERY panel has an actual visual:
  - p['visual'] must be 'frame' (a frame from our player, comic-restyled) or 'new' (NEW VISUAL panel created in the
    unit's established style, labelled "NEW VISUAL (not yet in film)");
  - the panel image must not be a black card / empty void: luminance spread and edge content are measured;
  - every comic image appears ONCE in the PDF: no two panels may use byte-identical or pixel-identical images
    (Hadi 23:02 / 00:10 one-copy rule);
  - a panel whose only picture is a proposal (p['visual'] == 'proposal' or missing) fails.
  - FRESH CHECK DECIDES CORRECTNESS (2026-12-13 01:45, Unit 5 v2 lesson): existence is not correctness. A panel the
    latest fresh check marks OFF / MISSING / REDO counts as NO visual; a NEW VISUAL panel with no CONFIRMED verdict in that
    check is unverified and also fails. Pass fresh=<path to fresh_check_*.md> (or a dict panel->verdict).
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

import re
def parse_fresh(src):
    """fresh_check_*.md -> {panel: 'CONFIRMED'|'OFF'|'MISSING'|...}. Layouts read (later rows override earlier):
    '| P3 | B049 | OFF ... |' (verdict 3rd cell), '| P12 (B086.4) | OFF |' (no beat cell),
    '| 01 | OFF (minor) | ... |' (Unit 6 v1: bare number, verdict 2nd cell),
    '| P10 | 2 | ... | CONFIRMED |' (Unit 6 v2: verdict LAST cell). The old regex read only the first two
    layouts, so Unit 6 v1+v2 returned {} and gate_v2.txt needed a local regex (row 8534)."""
    if src is None: return None
    if isinstance(src, dict): return {int(k): str(v).upper() for k, v in src.items()}
    out = {}
    for line in open(src, encoding='utf-8'):
        cells = [c.strip().strip('*').strip() for c in line.strip().strip('|').split('|')]
        if len(cells) < 2: continue
        m = re.match(r'P?(\d+)(?:\s*\([^)]*\))?$', cells[0])
        if not m: continue
        for c in cells[1:]:  # verdict = first cell that IS a verdict (counts/prose cells never start with one)
            v = c.upper()
            if re.match(r'(CONFIRMED|OFF|MISSING|REDO|OK)(\b|\s|\()', v):
                out[int(m.group(1))] = re.match(r'(CONFIRMED|OFF|MISSING|REDO|OK)', v).group(1); break
    return out
BAD = ('OFF', 'MISSING', 'REDO')

def gate(panels, panels_dir, fresh=None):
    fails, rows, seen = [], [], {}
    FV = parse_fresh(fresh)
    for p in panels:
        f = os.path.join(panels_dir, p['img']); n = p['panel']
        v = p.get('visual')
        empty, st = is_empty(f)
        h = pixhash(f)
        why = []
        if v not in ('frame', 'new'): why.append(f'no actual visual (visual={v})')
        if empty: why.append(f'black/empty picture {st}')
        if h in seen: why.append(f'duplicate image of P{seen[h]} (one-copy rule)')
        if FV is not None:
            fv = FV.get(n)
            if fv and fv.startswith(BAD): why.append(f'fresh check {fv}: OFF = no visual')
            elif v == 'new' and not (fv and fv.startswith(('CONFIRMED', 'OK'))): why.append('NEW VISUAL not CONFIRMED by the fresh check (unverified = no visual)')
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
    # planted bad case (Unit 5 v2, 2026-12-13): a real, non-empty picture that the fresh check marked OFF must FAIL
    fc = os.path.join(t, 'fresh.md')
    open(fc, 'w').write('| Panel | Beat | Verdict |\n|---|---|---|\n| P1 | B049 | CONFIRMED | ok |\n| P2 | B049.1 | OFF | arrows on 11 bases |\n| P3 | B055 | OFF (minor) | ness unlit |\n')
    g2 = Image.new('RGB', (1280, 720), (10, 14, 24)); d2 = ImageDraw.Draw(g2)
    for k in range(13): d2.line([600, 300, 600 + 280 * np.cos(k / 1.7), 300 + 220 * np.sin(k / 1.7)], fill=(120 + 8 * k, 200, 160), width=4)
    g2.save(os.path.join(t, 'g2.jpg'))
    g3 = Image.new('RGB', (1280, 720), (12, 10, 30)); d3 = ImageDraw.Draw(g3)
    for k in range(9): d3.line([300, 500, 1100, 200 + 40 * k], fill=(230, 220 - 10 * k, 120), width=3)
    g3.save(os.path.join(t, 'g3.jpg'))
    g4 = Image.new('RGB', (1280, 720), (20, 10, 10)); d4 = ImageDraw.Draw(g4)
    for k in range(9): d4.line([100, 100 + 50 * k, 1200, 600], fill=(120, 220, 240), width=3)
    g4.save(os.path.join(t, 'g4.jpg'))
    PL = [{'panel': 1, 'img': 'good.jpg', 'visual': 'new'}, {'panel': 2, 'img': 'g2.jpg', 'visual': 'new'}, {'panel': 3, 'img': 'g3.jpg', 'visual': 'new'}]
    ok6, r6 = gate(PL, t)                    # without the fresh check the old gate passes it: that was the hole
    ok7, r7 = gate(PL, t, fresh=fc)          # with it, P2 and P3 fail
    ok8, _ = gate([{'panel': 1, 'img': 'good.jpg', 'visual': 'new'}], t, fresh=fc)        # CONFIRMED passes
    ok9, _ = gate([{'panel': 4, 'img': 'g4.jpg', 'visual': 'new'}], t, fresh=fc)          # new panel never checked fails
    ok10, _ = gate([{'panel': 4, 'img': 'g4.jpg', 'visual': 'frame'}], t, fresh=fc)       # frame panel w/o verdict passes
    _u6 = os.path.join(t, 'u6.md')
    open(_u6, 'w').write('| 01 | OFF (minor) | smudge |\n| P10 | 2 | arrows | CONFIRMED |\n| P11 | 2 | haze | OFF — stub |\n| Panel | Verdict |\n')
    res = dict(off_passed_old_gate=ok6, off_fails_with_fresh=(not ok7 and sorted(n for n, _ in r7['fails']) == [2, 3]),
               confirmed_passes=ok8, unchecked_new_fails=not ok9, unverdicted_frame_passes=ok10,
               parse=parse_fresh(fc) == {1: 'CONFIRMED', 2: 'OFF', 3: 'OFF'},
               parse_u6_layouts=parse_fresh(_u6) == {1: 'OFF', 10: 'CONFIRMED', 11: 'OFF'})
    res.update(good_passes=ok1, black_card_fails=not ok2, empty_void_fails=not ok3, proposal_only_fails=not ok4, duplicate_fails=not ok5,
               cap=capped(87.3, False) == 79.0)
    print(res); sys.exit(0 if all(res.values()) else 1)
