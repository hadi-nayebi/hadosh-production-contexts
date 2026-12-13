#!/usr/bin/env python3
"""Unit 6: groundtruth/v1/pNN.jpg (+ nocap/pNN.jpg) from the raw renders, INDEX.csv, contact sheet. usage: gt_index_u05.py [nocap]"""
import json, os, sys, csv
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(H, 'groundtruth', 'v1')
P = json.load(open(os.path.join(H, 'panels_v1.json')))
sub = sys.argv[1] if len(sys.argv) > 1 else 'raw'
src = os.path.join(G, sub); dst = G if sub == 'raw' else os.path.join(G, 'nocap_p')
os.makedirs(dst, exist_ok=True)
rows = []
sheet = Image.new('RGB', (480 * 4, 270 * 5), 'white'); d = ImageDraw.Draw(sheet)
for i, p in enumerate(P):
    im = Image.open(os.path.join(src, f"{p['frame']:05d}.png")).convert('RGB')
    im.save(os.path.join(dst, f"p{p['panel']:02d}.jpg"), quality=94)
    rows.append([f"p{p['panel']:02d}.jpg", p['panel'], p['beat'], p['frame_t'], p['frame'], p['status'],
                 'work/u04-staging/system/scenes/section-zero-b001-035.final.json (+fragments b056-060/b061-065, blob-exact muse/sz-next fc85c6d)' + ('' if sub == 'raw' else ' minus skel-cap-b057..b065 nodes (work/u06-pdf/nocap)')])
    sheet.paste(im.resize((480, 270)), ((i % 4) * 480, (i // 4) * 270)); d.text(((i % 4) * 480 + 5, (i // 4) * 270 + 5), f"P{p['panel']} {p['beat']} {p['frame_t']}s", fill=(255, 60, 60))
with open(os.path.join(dst, 'INDEX.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['file', 'panel', 'beat', 'time_s', 'frame', 'status', 'json_path']); w.writerows(rows)
sheet.save(os.path.expanduser(f'~/workspace/section-zero/polish/work/u06-pdf/sheet_{sub}.jpg'), quality=85)
print(len(rows))
