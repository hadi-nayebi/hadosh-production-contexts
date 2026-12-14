"""Word tiles without the baked floor shadow: the tile renders carry a black contact shadow on their left, which reads as a
black slab once the tile sits on a lit desk or a pale card. Keep only lit pixels (alpha falls to 0 where the pixel is black).
Usage: python3 tools/sprites/tile_clean.py assets/sprites/tile_resin.webp assets/sprites/wordtile_amber.webp"""
import sys
import numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert('RGBA')).astype(np.float32)
lum = a[..., :3].max(-1)
a[..., 3] *= np.clip((lum - 8) / 30, 0, 1)
ys, xs = np.where(a[..., 3] > 8)
a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
Image.fromarray(a.astype(np.uint8), 'RGBA').save(sys.argv[2], quality=95, method=6)
print(sys.argv[2], a.shape)
