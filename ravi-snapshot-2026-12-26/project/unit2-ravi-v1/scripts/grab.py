"""Grab exact frames from a video by sequential decode.
python3 grab.py VIDEO OFFSET_FRAMES OUTDIR W f1 f2 ...   (f = local frame, 1-based; video frame index = OFFSET+f-1)"""
import sys, subprocess as sp, numpy as np, os
from PIL import Image
v, off, outd, W = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4])
fs = sorted({int(x) for x in sys.argv[5:]})
os.makedirs(outd, exist_ok=True)
H = W * 9 // 16
first, last = off + fs[0] - 1, off + fs[-1] - 1
cmd = ['ffmpeg', '-v', 'error', '-ss', '%.5f' % (first / 30), '-i', v, '-frames:v', str(last - first + 1),
       '-vf', 'scale=%d:%d' % (W, H), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
p = sp.Popen(cmd, stdout=sp.PIPE)
want = set(fs); i = first; n = W * H * 3
while i <= last:
    b = p.stdout.read(n)
    if len(b) < n: break
    f = i - off + 1
    if f in want:
        Image.frombytes('RGB', (W, H), b).save(os.path.join(outd, 'f%04d.png' % f))
    i += 1
p.stdout.close(); p.wait()
print('grabbed', len([f for f in fs if os.path.exists(os.path.join(outd, 'f%04d.png' % f))]), 'of', len(fs))
