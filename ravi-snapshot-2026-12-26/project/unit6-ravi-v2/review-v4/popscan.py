#!/usr/bin/env python3
"""One-frame pop scan: decode once (ffmpeg -threads 1, gray), flag frames n where
n differs from both neighbours but n-1 ~ n+1 (a one-frame size/shape pop).
Usage: popscan.py FILM OUT.json"""
import json, subprocess, sys
import numpy as np
from scipy import ndimage
W, H = 1280, 720
film, out = sys.argv[1], sys.argv[2]
p = subprocess.Popen(["ffmpeg", "-threads", "1", "-v", "error", "-i", film, "-f", "rawvideo",
                      "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
buf = []
pops = []
n = 0
T = 12
while True:
    b = p.stdout.read(W * H)
    if len(b) < W * H:
        break
    n += 1
    buf.append(np.frombuffer(b, np.uint8).reshape(H, W).astype(np.int16))
    if len(buf) > 3:
        buf.pop(0)
    if len(buf) == 3:
        a, c, d = buf
        m1 = np.abs(c - a) > T
        m2 = np.abs(c - d) > T
        m0 = np.abs(d - a) > T
        pop = m1 & m2 & ~m0          # pixels that change at n and change back at n+1
        k = int(pop.sum())
        if k >= 25:
            lab, nl = ndimage.label(ndimage.binary_dilation(pop, iterations=2))
            sizes = ndimage.sum(pop, lab, range(1, nl + 1))
            i = int(np.argmax(sizes)) + 1
            sl = ndimage.find_objects(lab == i)[0]
            pops.append(dict(frame=n - 1, pop_px=k, biggest=int(sizes.max()),
                             bbox=[sl[1].start, sl[0].start, sl[1].stop, sl[0].stop],
                             changed_prev=int(m1.sum()), changed_next=int(m2.sum())))
p.wait()
json.dump(dict(film=film, frames=n, threshold=T, pops=pops), open(out, "w"), indent=1)
print("frames", n, "pop frames (>=25 px)", len(pops))
for q in sorted(pops, key=lambda q: -q["biggest"])[:15]:
    print(q)
