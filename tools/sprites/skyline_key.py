"""Skyline plate: key the flat render sky to transparent so the film's own sky (a JSON gradient) shows above the roofs.
Usage: python3 tools/sprites/skyline_key.py render/horizon/horizon.png assets/world/skyline.webp
Sky colour of the render is (19,26,42) (tools/blender/horizon.py world colour); rows below 700 of 1280 stay opaque."""
import sys
import numpy as np
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
d = np.sqrt(((a - np.array([19, 26, 42], np.float32)) ** 2).sum(-1))
alpha = np.clip((d - 4) / 14, 0, 1)
H = a.shape[0]
rows = np.arange(H)[:, None]
alpha = np.where(rows >= 700, 1.0, alpha)
alpha = np.where(rows < 560, 0.0, alpha)          # nothing of the city reaches above row 560
out = np.dstack([a, alpha * 255]).astype(np.uint8)
Image.fromarray(out, 'RGBA').save(dst, quality=92, method=6)
print(dst, out.shape)
