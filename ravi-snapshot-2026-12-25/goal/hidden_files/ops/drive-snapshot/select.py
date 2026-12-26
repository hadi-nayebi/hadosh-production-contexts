#!/usr/bin/env python3
"""DRIVE-SNAPSHOT-HEAVY: choose heavy/binary files for the Drive snapshot (Hadi 22:20 Dec 25, 2026).
Writes candidates.json: [{path, rel, size, tier, folder}] ; skipped.json with reasons/sizes."""
import os, json, glob, fnmatch
H = os.path.expanduser('~/workspace')
P = os.path.join(H, 'projects/section-zero-blender')
OUT = os.path.dirname(os.path.abspath(__file__))
MAXB = 300e6  # per-blend cap except explicitly named carriers

def files(root, pats, excl=()):
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in ('__pycache__', 'venv', '.git', 'scratch', 'frames')]
        for f in fn:
            p = os.path.join(dp, f)
            if any(fnmatch.fnmatch(f.lower(), x) for x in pats) and not any(x in p for x in excl):
                yield p

sel, skipped = [], []
def add(p, tier, folder):
    if os.path.isfile(p):
        sel.append({'path': p, 'rel': os.path.relpath(p, H), 'size': os.path.getsize(p), 'tier': tier, 'folder': folder})

B = ['*.blend']
# Tier 1a: current GEN pipeline blends + libraries
for p in files(os.path.join(P, 'kit'), B, ('/backup/',)): add(p, 1, 'blends/gen-pipeline')
for g in ['unit1-build/assets/*.blend', 'unit1-final/Atelier-Ravi-GEN.blend', 'unit2-build/Picture-02-GEN.blend',
          'unit2-build/assets/*.blend', 'unit3-build/assets/*.blend']:
    for p in glob.glob(os.path.join(P, g)): add(p, 1, 'blends/gen-pipeline')
# Tier 1b: fonts (dedupe later by hash)
for p in files(P, ['*.ttf', '*.otf']): add(p, 1, 'libraries-and-fonts/fonts')
# Tier 1c: unit source trees (Dec 24 versions, rebuild references)
for root in ['unit3-ravi-v3/work/project', 'unit4-ravi-v2/work/project', 'unit6-ravi-v2/work/project']:
    for p in files(os.path.join(P, root), B):
        (add if os.path.getsize(p) <= MAXB else lambda *a: skipped.append({'rel': os.path.relpath(p, H), 'size': os.path.getsize(p), 'why': 'over 300 MB intermediate'}))(p, 1, 'blends/unit-sources/' + root.split('/')[0])
for p in files(os.path.join(P, 'unit5-ravi-v2/project'), B, ('/u5-apply/',)):
    name = os.path.basename(p)
    if name == 'Direction-05-Ravi-v7-final.blend' or os.path.getsize(p) <= MAXB:
        add(p, 1, 'blends/unit-sources/unit5-ravi-v2')
    else:
        skipped.append({'rel': os.path.relpath(p, H), 'size': os.path.getsize(p), 'why': 'over 300 MB intermediate/proof (v7-final carrier kept)'})
for g in ['unit6-ravi-v2/v6/*.blend', 'unit6-ravi-v2/v5-prep/*-baked.blend', 'unit6-ravi-v2/v5-prep/Direction-06-Ravi-v5.blend']:
    for p in glob.glob(os.path.join(P, g)): add(p, 1, 'blends/unit-sources/unit6-ravi-v2')
# Tier 2: audio
A = ['*.wav', '*.flac', '*.mp3', '*.m4a', '*.ogg']
for root in ['clean-music', 'narration-find', 'unit3-ravi-v3/work/project/Audio', 'unit4-ravi-v2/work/project/Audio',
             'unit6-ravi-v2/work/audio', 'unit6-ravi-v2/music', 'unit2-build', 'unit3-build', 'kit']:
    for p in files(os.path.join(P, root), A, ('/work/tmp', '/takes-scratch/')): add(p, 2, 'audio/' + root.split('/')[0])
for p in glob.glob(os.path.join(H, 'your_files/unit*-gen/*.mp4')): add(p, 3, 'video/delivered-gen')
# Tier 3: delivered MP4s, latest per unit + joined
for g in ['unit3-ravi-v3/deliver/Unit-03-Ravi-v6.mp4', 'unit4-ravi-v2/deliver/Unit-04-Ravi-v5.mp4',
          'unit5-ravi-v2/deliver/Unit-05-Ravi-v7-*b.mp4', 'unit6-ravi-v2/deliver/Unit-06-Ravi-v5b.mp4',
          'watch-all/*.mp4', 'units-01-02-final/*.mp4', 'unit2-final/*.mp4']:
    for p in glob.glob(os.path.join(P, g)): add(p, 3, 'video/delivered-dec24-and-locked')
# Tier 4: reference dumps (compare pins)
for root in ['unit3-build/dump', 'unit2-build/dump']:
    for p in files(os.path.join(P, root), ['*.f32', '*.u8', '*.json', '*.npy', '*.npz']): add(p, 4, 'dumps/' + root.split('/')[0])
# dedupe by path
seen = set(); sel2 = []
for s in sel:
    if s['path'] not in seen: seen.add(s['path']); sel2.append(s)
json.dump(sel2, open(os.path.join(OUT, 'candidates.json'), 'w'), indent=1)
json.dump(skipped, open(os.path.join(OUT, 'skipped-large.json'), 'w'), indent=1)
import collections
t = collections.defaultdict(lambda: [0, 0])
for s in sel2: t[s['tier']][0] += 1; t[s['tier']][1] += s['size']
for k in sorted(t): print('tier', k, t[k][0], 'files', round(t[k][1] / 1e9, 2), 'GB')
print('skipped large', len(skipped), round(sum(x['size'] for x in skipped) / 1e9, 2), 'GB')
