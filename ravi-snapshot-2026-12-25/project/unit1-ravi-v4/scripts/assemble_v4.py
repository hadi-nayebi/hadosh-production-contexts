"""Assemble Unit-01-Ravi-v4.mp4 from re-used Cut 13 frames + newly rendered frames, then verify.
Usage: python3 assemble_v4.py   (run from the unit1-ravi-v4 folder)"""
import json, os, subprocess, time, shutil
from PIL import Image, ImageChops, ImageDraw
import numpy as np
H = os.getcwd()
plan = json.load(open('work/plan.json'))
render = set(plan['render']); reuse = {int(k): v for k, v in plan['reuse'].items()}
seq = 'work/seq'; shutil.rmtree(seq, ignore_errors=True); os.makedirs(seq)
src = {}
for f in range(1, 1397):
    if f in render: src[f] = 'work/rendered/%04d.png' % f
    else:
        v = reuse[f]
        if isinstance(v, int): src[f] = 'work/orig/%04d.png' % v
        else: src[f] = 'work/rendered/%04d.png' % v[1] if v[1] in render else 'work/orig/%04d.png' % reuse[v[1]]
missing = [f for f, p in src.items() if not os.path.exists(p)]
assert not missing, missing[:10]
for f, p in src.items(): os.symlink(os.path.abspath(p), '%s/%04d.png' % (seq, f))
json.dump({str(k): v for k, v in src.items()}, open('logs/frame-sources.json', 'w'))
t0 = time.time()
cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', seq + '/%04d.png', '-i', 'work/mix-v4.wav',
       '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000',
       '-movflags', '+faststart', '-shortest', 'Unit-01-Ravi-v4.mp4']
subprocess.run(cmd, check=True)
print('encoded', round(time.time() - t0, 1), 's', os.path.getsize('Unit-01-Ravi-v4.mp4') / 1e6, 'MB')
print('sources: rendered', sum(1 for p in src.values() if 'rendered' in p), 'reused', sum(1 for p in src.values() if 'orig' in p))
