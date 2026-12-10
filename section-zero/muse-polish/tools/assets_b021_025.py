#!/usr/bin/env python3
"""Authoring tool (run once, locally; provenance only): gather and make the ASSETS for Beats 021-025.
Writes files under system/scenes/assets/opening/. No decisions about placement or timing live here:
those are all in the scene JSON (written by assemble_b021_025.py).

1. ChatGPT package art, copied unchanged (read as data):
   Ceramic-Direction-Editable.zip (extracted to polish/src/ceramic-direction):
     assets/two-numbers/<layer>/NNN.webp  registered camera stills of the workshop, tray, books, guide,
                                          size rail and era tag along the tray tilt (poses 8-76 used)
     assets/atlas/camera-canoe-NN.webp, camera-galleon-NN.webp  the ceramic canoe / galleon along the tilt
     assets/atlas/b21-canoe/galleon frames are not used (they carry the old serif plaques)
     assets/atlas/speedboat.png, yacht-shadow.png, speedboat-shadow.png
   3D-continuation.zip: yacht.png (the motor yacht the cut shows), cropped to the hull (no repaint)
2. Muse-made assets (made here, described in the manifest):
   badge pieces: the coordinate tag "[8, -5]" split into plate body, plate cap and three text pieces, drawn
     to ChatGPT's measured badge design (DejaVu Sans 38, plate (248,239,216,250), rim (111,96,71,230) 2 px,
     radius 7; navy (36,54,52) brackets/number, brown (145,69,32) suffix). The JSON animates them.
   STAND-IN label decals "Size", "Longer history", "More recent designs": lifted from the review cut
     (frame 4739, where all three are fully shown and static). No package carries this label art
     (the labelswork package draws a different, dark-green style). Replace when Hadi supplies label art.
"""
import json, pathlib, shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
SC = ROOT / 'system' / 'scenes'
OUT = SC / 'assets' / 'opening'
POLISH = ROOT.parent.parent.parent          # ~/workspace/section-zero/polish
CER = POLISH / 'src' / 'ceramic-direction'
CUT = POLISH / 'scratch-b5' / 'cutpng'
YACHT = POLISH / 'scratch-b5' / 'cand' / 'yacht.png'   # 3D-continuation.zip yacht.png (unzipped copy)
MD = OUT / 'muse-derived' / 'b021-025'
MD.mkdir(parents=True, exist_ok=True)
(MD / 'standin').mkdir(exist_ok=True)

T = json.loads((CER / 'timeline.json').read_text())
A = T['assets']
unit = [n for n in T['root']['children'] if n['id'] == 'unit-two-numbers'][0]
L = {c['id']: c for c in unit['children']}
P0, P1 = 8, 76
copied = {}
for lid in ['two-workshop', 'two-dictionary', 'two-cover', 'two-tray-shadow', 'two-tray', 'two-guide',
            'two-size-rail', 'two-era', 'two-canoe', 'two-galleon']:
    for p in range(P0, P1 + 1):
        aid = L[lid]['views'][p][0]
        src = CER / A[aid]['src']
        dst = OUT / 'ceramic-direction' / A[aid]['src']
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists():
            shutil.copyfile(src, dst)
        copied[aid] = str(dst.relative_to(SC))
for f in ['speedboat.png', 'yacht-shadow.png', 'speedboat-shadow.png']:
    dst = OUT / 'ceramic-direction' / 'assets' / 'atlas' / f
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(CER / 'assets' / 'atlas' / f, dst)
    copied['atlas-' + f[:-4]] = str(dst.relative_to(SC))

# motor yacht: 3D-continuation yacht.png cropped to the hull bounds (pixels unchanged)
y = Image.open(YACHT).convert('RGBA').crop((47, 74, 785, 366))
y.save(MD / 'motor-yacht.webp', lossless=True, quality=100)

# ---- coordinate badge pieces (layer 238 x 60, same frame of reference as the measured design)
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 38)
W, H = 238, 60
navy, brown = (36, 54, 52), (145, 69, 32)
probe = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
adv = lambda s: probe.textlength(s, font=font)
a, sx, cb = adv('[8'), adv(', \u22125'), adv(']')
right = 13 + a + sx + cb + 10            # plate right edge when fully opened
plate = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(plate)
d.rounded_rectangle((2, 3, right, 55), radius=7, fill=(248, 239, 216, 250), outline=(111, 96, 71, 230), width=2)
CAPW = 14                                  # right cap: last 14 px of the opened plate (rounded end + rim)
cx0 = int(right) + 1 - CAPW
plate.crop((0, 0, cx0 + 1, H)).save(MD / 'badge-plate-body.webp', lossless=True)
plate.crop((cx0, 0, cx0 + CAPW + 1, H)).save(MD / 'badge-plate-cap.webp', lossless=True)
for name, txt, x, col in [('badge-open', '[8', 12, navy), ('badge-suffix', ', \u22125', 12 + a, brown), ('badge-close', ']', 12 + a + sx, navy)]:
    im = Image.new('RGBA', (W, H)); ImageDraw.Draw(im).text((x, 29), txt, font=font, fill=col, anchor='lm')
    im.save(MD / (name + '.webp'), lossless=True)

# ---- STAND-IN label decals lifted from the review cut (frame 4739)
labels = {'size': (1065, 446, 1150, 489), 'longer-history': (294, 262, 524, 314), 'more-recent': (290, 548, 599, 601)}
fr = Image.open(CUT / '04739.png').convert('RGB')
for k, b in labels.items():
    fr.crop(b).save(MD / 'standin' / ('label-' + k + '.webp'), lossless=True)

meta = {'badge': {'adv_open': a, 'adv_suffix': sx, 'adv_close': cb, 'right_open': right, 'cap_x': cx0, 'cap_w': CAPW + 1,
                  'body_w': cx0 + 1, 'layer': [W, H]},
        'labels': labels, 'copied': copied, 'yacht_crop': [47, 74, 785, 366], 'yacht_size': list(y.size)}
(ROOT / 'tools' / 'assets_b021_025.meta.json').write_text(json.dumps(meta, indent=1))
print('ok', len(copied), 'package stills;', meta['badge'])
