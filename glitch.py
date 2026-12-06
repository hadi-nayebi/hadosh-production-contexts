"""Find frames that differ sharply from both neighbours (partially painted frames, black tiles). Usage: glitch.py seg.mp4"""
import sys, subprocess, numpy as np
f = sys.argv[1]
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-vf', 'scale=96:54', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
a = np.frombuffer(raw, np.uint8).reshape(-1, 54, 96).astype(float)
# fraction of 4x4 blocks that went (near) black while both neighbours are lit
bad = []
for i in range(1, len(a) - 1):
    d = (a[i] < 6) & (a[i - 1] > 20) & (a[i + 1] > 20)
    if d.mean() > 0.01: bad.append(i)
print(f, len(a), 'bad', len(bad), bad[:20])
# temporal spikes: frame i unlike both neighbours while the neighbours agree (stale or torn tiles)
sp = []
for i in range(1, len(a) - 1):
    d1 = np.abs(a[i] - a[i - 1]).reshape(6, 9, 9, 10).mean(axis=(1, 3)) if False else np.abs(a[i] - a[i - 1])
    d2 = np.abs(a[i] - a[i + 1]); d0 = np.abs(a[i - 1] - a[i + 1])
    blk = lambda d: d.reshape(9, 6, 12, 8).mean(axis=(1, 3))
    s = np.minimum(blk(d1), blk(d2)) - blk(d0)
    if s.max() > 12: sp.append(i)
print('spikes', len(sp), sp[:20])
