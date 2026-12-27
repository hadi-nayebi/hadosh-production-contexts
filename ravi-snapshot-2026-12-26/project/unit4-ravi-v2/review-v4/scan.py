#!/usr/bin/env python3
"""Review v4 scan: one ffmpeg decode at a time (-threads 2). Saves selected full-res frames
and computes per-frame v3-vs-v4 and consecutive-frame diffs on a 640x360 gray proxy."""
import subprocess, numpy as np, json, os, sys
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__))
U = os.path.dirname(D)
W, H = 1280, 720
sel = set(int(x) for x in open(f"{D}/frames.txt").read().split())

def decode(path, tag):
    os.makedirs(f"{D}/fr{tag}", exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "2", "-i", path, "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, bufsize=W*H*3)
    n = 0
    while True:
        b = p.stdout.read(W*H*3)
        if len(b) < W*H*3: break
        n += 1
        a = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        if n in sel:
            Image.fromarray(a).save(f"{D}/fr{tag}/f{n:04d}.png")
        g = a.astype(np.float32).mean(2)
        g = g.reshape(360, 2, 640, 2).mean((1, 3))
        yield n, g.astype(np.float32)
    p.wait()

v3 = {}
for n, g in decode(f"{U}/deliver/Unit-04-Ravi-v3.mp4", "3"):
    v3[n] = g.astype(np.float16)
print("v3 frames", len(v3), flush=True)
out = {}
prev = None
diffmax = np.zeros((360, 640), np.float32)   # max |v4-v3| outside-time map
for n, g in decode(f"{U}/deliver/Unit-04-Ravi-v4.mp4", "4"):
    d = np.abs(g - v3[n].astype(np.float32))
    if 77 <= n <= 1802:
        np.maximum(diffmax, d, out=diffmax)
    rec = {"v34_mean": float(d.mean()), "v34_p999": float(np.percentile(d, 99.9)), "v34_max": float(d.max())}
    if prev is not None:
        c = np.abs(g - prev)
        rec["consec4_mean"] = float(c.mean())
    if n - 1 in v3:
        rec["consec3_mean"] = float(np.abs(v3[n].astype(np.float32) - v3[n-1].astype(np.float32)).mean())
    out[n] = rec
    prev = g
print("v4 frames", len(out), flush=True)
np.save(f"{D}/diffmax.npy", diffmax)
json.dump(out, open(f"{D}/framediff.json", "w"))
