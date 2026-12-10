#!/usr/bin/env python3
"""Authoring tool (provenance only): make the picture on the B033 print from the SYSTEM's own render.
Input: polish/scratch-b7/t2/06258.png = capture2.py render of section-zero-b001-035.json (first pass) at frame 6258
(208.6 s, the last frame before the shutter flash). Output: the crop src_rect [86,145,1134,532] (measured on the cut:
what the print shows) as assets/opening/muse-derived/b031-035/snapshot-6258.webp. No picture is taken from the cut.
"""
import json, pathlib
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
M = json.loads((ROOT / 'tools' / 'data_b031_035_measured.json').read_text())
x, y, w, h = M['print']['src_rect']
src = ROOT.parent.parent.parent / 'scratch-b7' / 't2' / '06258.png'
out = ROOT / 'system' / 'scenes' / 'assets' / 'opening' / 'muse-derived' / 'b031-035' / 'snapshot-6258.webp'
Image.open(src).convert('RGB').crop((x, y, x + w, y + h)).save(out, quality=92)
print(out)
