"""Split the lit-window facade plate (assets/u3/win.webp, rendered by tools/blender/u3_desk.py) into two layers
so the camera can truly pass through the window in 3D (review r4, blocker 5):
  win_facade.webp  the facade with the glass cut out (alpha 0); frame, mullions and sill stay opaque; its borders
                   feather to transparent so it never reads as a floating rectangle
  win_room.webp    the lit room seen through the glass, mullions painted out, placed a little behind the facade
  python3 tools/assets/window_layers.py"""
import os
import numpy as np
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); os.chdir(ROOT)
im = np.asarray(Image.open('assets/u3/win.webp').convert('RGB')).astype(np.float32)
L = im.mean(2); H, W = L.shape
X0, X1, Y0, Y1 = 1230, 1650, 643, 994           # the glass inside the frame (measured on the plate)
VX0, VX1, HY0, HY1 = 1432, 1447, 808, 827        # the vertical and horizontal mullions
glass = np.zeros((H, W), bool); glass[Y0:Y1, X0:X1] = True; glass[:, VX0:VX1] = False; glass[HY0:HY1, :] = False
alpha = np.where(glass, 0, 255).astype(np.float32)
yy, xx = np.mgrid[0:H, 0:W]; edge = np.minimum.reduce([xx, W - 1 - xx, yy, H - 1 - yy]).astype(np.float32)
feather = np.clip(edge / 320, 0, 1); feather = feather * feather * (3 - 2 * feather)   # the plate melts into the dark city: no rectangle edge
alpha = alpha * feather
k = (alpha + np.roll(alpha, 1, 0) + np.roll(alpha, -1, 0) + np.roll(alpha, 1, 1) + np.roll(alpha, -1, 1)) / 5
Image.fromarray(np.dstack([im.astype(np.uint8), k.astype(np.uint8)]), 'RGBA').save('assets/u3/win_facade.webp', quality=92)
room = im[Y0:Y1, X0:X1].copy()
a0, a1 = VX0 - X0 - 4, VX1 - X0 + 3                 # paint the mullions out: interpolate across each band
for i in range(a0 + 1, a1): u = (i - a0) / (a1 - a0); room[:, i] = (1 - u) * room[:, a0] + u * room[:, a1]
b0, b1 = HY0 - Y0 - 5, HY1 - Y0 + 4
for j in range(b0 + 1, b1): u = (j - b0) / (b1 - b0); room[j] = (1 - u) * room[b0] + u * room[b1]
Image.fromarray(room.astype(np.uint8)).resize((840, 702), Image.LANCZOS).save('assets/u3/win_room.webp', quality=92)
print('glass px', int(glass.sum()), 'room', room.shape)
