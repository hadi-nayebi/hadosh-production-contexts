#!/usr/bin/env python3
"""Authoring tool (run once, locally; provenance only): gather and make the ASSETS for Beats 026-030
(2:37.967-3:13.733). Writes files under system/scenes/assets/opening/. No decisions about placement or
timing live here: those are all in the scene JSON (written by assemble_b026_030.py).

1. ChatGPT package art, copied unchanged (read as data):
   Ceramic-Direction-Editable.zip (extracted to polish/src/ceramic-direction):
     assets/atlas/kayak.png, kayak-shadow.png, canoe-shadow.png   the ceramic kayak the cut shows (it matches the
                                                                  cut at uniform scale 0.335, NCC 0.99) and shadows
   Cost-and-Phrase-Source.zip: cont-takes/30.wav  ChatGPT's cloned-voice take of line 30 ("With one number ...");
     the cut speaks exactly this take (NCC 0.998); unzipped to assets/opening/cost-and-phrase-source/cont-takes/.
2. Muse-made assets (described in the manifest):
   canoe-hull.webp: the top 53 rows of ChatGPT's camera-canoe-76.webp (the tilt-end canoe still), i.e. the hull
     without the still's own solid pin and shadow (the cut shows this canoe with a dashed leader instead).
     Pixels unchanged, crop only.
   score-bed-b026-030.wav: STAND-IN music bed = the review cut's soundtrack for 157.967-193.733 s minus the
     placed voice (written by polish/scratch-b6/afit_b6.py, least-squares fit of the voice clips). Replace
     when the real score is placed (pending Hadi).
"""
import json, pathlib, shutil, hashlib
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SC = ROOT / 'system' / 'scenes'
OUT = SC / 'assets' / 'opening'
POLISH = ROOT.parent.parent.parent
CER = POLISH / 'src' / 'ceramic-direction'
AT = OUT / 'ceramic-direction' / 'assets' / 'atlas'
MD = OUT / 'muse-derived' / 'b026-030'
MD.mkdir(parents=True, exist_ok=True)

copied = {}
for n in ['kayak', 'kayak-shadow', 'canoe-shadow']:
    shutil.copyfile(CER / 'assets' / 'atlas' / (n + '.png'), AT / (n + '.png'))
    copied['atlas-' + n] = 'assets/opening/ceramic-direction/assets/atlas/%s.png' % n

src = Image.open(AT / 'camera-canoe-76.webp').convert('RGBA')
hull = src.crop((0, 0, src.size[0], 53))
hull.save(MD / 'canoe-hull.webp', lossless=True, quality=100)

take = OUT / 'cost-and-phrase-source' / 'cont-takes' / '30.wav'
bed = OUT / 'muse-derived' / 'score-bed-b026-030.wav'
assert take.exists() and bed.exists(), 'run the unzip and scratch-b6/afit_b6.py first'

meta = {'copied': copied,
        'canoe_hull': {'src': 'assets/opening/muse-derived/b026-030/canoe-hull.webp', 'size': list(hull.size)},
        'kayak_size': list(Image.open(AT / 'kayak.png').size),
        'shadow_size': list(Image.open(AT / 'kayak-shadow.png').size),
        'take30': 'assets/opening/cost-and-phrase-source/cont-takes/30.wav',
        'bed': 'assets/opening/muse-derived/score-bed-b026-030.wav'}
(ROOT / 'tools' / 'assets_b026_030.meta.json').write_text(json.dumps(meta, indent=1))
print(json.dumps(meta, indent=1))
