#!/usr/bin/env python3
"""Authoring tool (provenance only): make the picture on the B033 print from the SYSTEM's own render.
Input: polish/scratch-b7/t2/06258.png = capture2.py render of section-zero-b001-035.json (first pass) at frame 6258
(208.6 s, the last frame before the shutter flash). Output: the crop src_rect [86,145,1134,532] (measured on the cut:
what the print shows) as assets/opening/muse-derived/b031-035/snapshot-6258.webp. No picture is taken from the cut.

Final round (2026-12-10): optional arguments
  python3 tools/snapshot_b031_035.py --src <render png> --out <asset path>
e.g. the final scene's frame 6322 (= batch-7 frame 6258 + the B007 shift of 64 frames), written as a NEW asset
assets/opening/muse/final/snapshot-6322.webp (the batch-7 file is not overwritten). Same crop, same quality.
"""
import argparse
import json, pathlib
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
M = json.loads((ROOT / 'tools' / 'data_b031_035_measured.json').read_text())
x, y, w, h = M['print']['src_rect']
ap = argparse.ArgumentParser(); ap.add_argument('--src'); ap.add_argument('--out'); ap.add_argument('--force', action='store_true'); a = ap.parse_args()
src = pathlib.Path(a.src) if a.src else ROOT.parent.parent.parent / 'scratch-b7' / 't2' / '06258.png'
out = pathlib.Path(a.out) if a.out else ROOT / 'system' / 'scenes' / 'assets' / 'opening' / 'muse-derived' / 'b031-035' / 'snapshot-6258.webp'
if a.out and out.exists() and not a.force: raise SystemExit(f'{out} exists (use --force to replace it)')
Image.open(src).convert('RGB').crop((x, y, x + w, y + h)).save(out, quality=92)
print(out)
