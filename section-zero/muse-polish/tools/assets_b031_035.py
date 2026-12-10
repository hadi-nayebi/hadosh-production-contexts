#!/usr/bin/env python3
"""Authoring tool (run once, locally; provenance only): make the ASSETS for Beats 031-035.
Writes files under system/scenes/assets/opening/muse-derived/b031-035/. No placement or timing lives here:
that is all in the scene JSON (assemble_b031_035.py).

No ChatGPT package carries the chip-style word map of B031-B035 (Complete-2D-Editable-Update.zip is an older
Dec-3 flat map without coracle/hovercraft; ceramic-and-opening.zip's flat/names.py stamps chips onto a missing
flat.mp4 - data only, not run). So:
  STAND-IN word chips (12 vessel words, plus the teal "houseboat" and amber "speedboat" glazes of B034):
    lifted from the review cut (polish/scratch-b7/cutpng, frames decoded from review-cut-2e35928.mp4):
    frame 6520 (every chip fully shown, static, before the glazes) and frame 6700 (glazes settled, before the
    speedboat slides). Each crop is the chip plus a small margin for its drop shadow.
    Replace with real chip art when Hadi supplies it.
The rays, pins, leaders, highlights, guides, flash, the print's frame and every move are JSON paths/keys.
The print's picture (snapshot-6258) is made later by snapshot_b031_035.py from the SYSTEM's own render.
"""
import json, pathlib
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SC = ROOT / 'system' / 'scenes'
POLISH = ROOT.parent.parent.parent
CUT = POLISH / 'scratch-b7' / 'cutpng'
MD = SC / 'assets' / 'opening' / 'muse-derived' / 'b031-035' / 'standin'
MD.mkdir(parents=True, exist_ok=True)
# chip boxes [x, y, w, h] = the bright chip face on the cut (threshold > 200 on frame 6520), margins l/t/r/b
CHIPS = {'carrack': (796, 259, 115, 35), 'longship': (560, 293, 133, 34), 'trireme': (711, 297, 117, 35),
         'galleon': (908, 311, 116, 35), 'coracle': (308, 313, 113, 35), 'canoe': (490, 357, 98, 35),
         'kayak': (349, 363, 95, 35), 'yacht': (954, 517, 90, 35), 'runabout': (332, 519, 142, 35),
         'speedboat': (558, 531, 158, 35), 'hovercraft': (932, 563, 154, 35), 'houseboat': (746, 573, 160, 34)}
MARGIN = {k: (2, 2, 4, 5) for k in CHIPS}
MARGIN['houseboat'] = (2, 0, 4, 5)     # the pins/rays end just above its top edge
out = {}
def crop(name, frame, key):
    x, y, w, h = CHIPS[key]; l, t, r, b = MARGIN[key]
    box = (x - l, y - t, x + w + r, y + h + b)
    im = Image.open(CUT / ('%05d.png' % frame)).convert('RGB').crop(box)
    rel = 'assets/opening/muse-derived/b031-035/standin/chip-%s.webp' % name
    im.save(SC / rel, lossless=True)
    out[name] = {'src': rel, 'box': [box[0], box[1], box[2] - box[0], box[3] - box[1]], 'frame': frame}
for k in CHIPS:
    crop(k, 6520, k)
crop('houseboat-teal', 6700, 'houseboat')
crop('speedboat-amber', 6700, 'speedboat')
(ROOT / 'tools' / 'assets_b031_035.meta.json').write_text(json.dumps({'chips': out, 'chip_face': CHIPS}, indent=1))
print(len(out), 'chips')
