# round 19 third review (B8: the plant's stacks read as slim towers, "no smoke"): a soft plume for a power station's stack, drawn in code.
# A column that leaves the stack's top narrow and dense, widens and thins as it rises and leans right (east, with the evening wind; the
# sky's glow is in the west), in the haze's own lilac grey so it reads as smoke at dusk, not as a cloud of tokens. Deterministic.
import numpy as np
from PIL import Image, ImageFilter
W, H = 512, 768   # the stack's top is at the bottom centre (x 0.5, y 0.96), so the plate centres on the stack's axis
a = np.zeros((H, W), np.float32)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
u = 0.0; k = 0
while u < 1.0:                                    # puffs placed 0.75 of their radius apart, so each billow reads on its own
    cx = W*(0.5 + 0.3*u**1.5); cy = H*(0.96 - 0.9*u)
    r = W*(0.03 + 0.15*u**0.85); dens = (1.0 - u)**1.1 + 0.2
    for j, (ox, oy, rs) in enumerate(((-0.5, 0.15, 0.7), (0.55, -0.1, 0.65), (0.0, 0.0, 0.95))):
        rr = r*rs*(0.75 + 0.25*np.sin(k*2.3 + j*1.9)) + 2
        a += dens*np.exp(-(((xx - cx - ox*r)/rr)**2 + ((yy - cy - oy*r)/(rr*0.85))**2))
    u += 0.75*r/(0.9*H); k += 1
a = a/a.max()
a = np.clip(a*1.3, 0, 1)**1.4*0.8
img = np.zeros((H, W, 4), np.uint8)
img[..., 0], img[..., 1], img[..., 2] = 150, 142, 160
img[..., 3] = (a*255).astype(np.uint8)
im = Image.fromarray(img, 'RGBA').filter(ImageFilter.GaussianBlur(4))
im.save('/home/claude/q4/wt/assets/world/smoke_plume.png')
print('ok', im.size)
