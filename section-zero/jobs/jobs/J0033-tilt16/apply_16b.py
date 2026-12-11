#!/usr/bin/env python3
"""#16 part b: the room still (two-workshop, ChatGPT's soft-focus plate) dissolves in over the 1D room photo while the camera holds
(local 125.867-126.167, the same 0.3 s as the hand-off fade), instead of replacing it in one frame (-4.7 luma at 128.03)."""
import json, sys
FP = sys.argv[1] + '/system/scenes/section-zero/b021-025.json'; f = json.load(open(FP)); idx = {}
def walk(n):
    idx[n['id']] = n
    for c in n.get('children', []) or []: walk(c)
for v in f['nodes'].values():
    for s in v: walk(s)
w = idx['two-workshop']; assert 'opacity' not in w['tracks']
w['tracks']['opacity'] = [[125.866667, 0], [126.166667, 1, 'smooth']]
open(FP, 'w').write(json.dumps(f, ensure_ascii=False, indent=1) + '\n'); print('ok')
