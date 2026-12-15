#!/usr/bin/env python3
"""SLOT-PORTAL-HALO-U06 (row 58946): soft portal halo, transparent asset.

Hadi 2026-12-14 19:20 item 6: we stay in the void, 'imagining' the slot
machine -- it sits in a soft halo / portal look. Separate asset; placement
and timing live in the scene JSON only, so this file is a plain RGBA PNG
whose scale/position the JSON decides. That decoupling is also why the
asset does not wait on the final camera angle (row 57495): a camera change
only rescales/repositions this layer in JSON.

Design: a tall elliptical ring of warm ivory light (core) cooling to pale
cyan at the outer falloff, with a very faint inner wash so the machine
reads as seen *through* the portal, and low-frequency angular modulation
so the ring is a soft breath of light, not a hard CG ellipse / neon tube.
Alpha is zero at the canvas edge (no visible rectangle in the void).
"""
import numpy as np
from PIL import Image

W, H = 1024, 1408          # tall canvas; machine is taller than wide
CX, CY = W / 2, H / 2
RX, RY = 392.0, 548.0      # ring radii; soft falloff stays inside canvas

yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
dx, dy = (xx - CX) / RX, (yy - CY) / RY
r = np.sqrt(dx * dx + dy * dy)          # 1.0 on the ring
theta = np.arctan2(dy, dx)

# Low-frequency angular unevenness: ring radius/brightness breathe a little.
wobble = (0.045 * np.sin(2 * theta + 0.7)
          + 0.030 * np.sin(3 * theta + 1.1)
          + 0.018 * np.sin(5 * theta - 0.6))
rr = r - wobble
# Strong perimeter variation (reviewer fix 1): brightness and width both
# breathe around the ring so no complete ellipse can be traced.
bright = (0.95 + 0.22 * np.cos(theta + 2.9) + 0.20 * np.sin(2 * theta - 0.4)
          + 0.14 * np.sin(3 * theta + 1.7))
width = 1.0 + 0.45 * np.sin(2 * theta + 0.9) + 0.25 * np.cos(3 * theta - 1.2)

# Ring: soft core + shoulder. The shoulder is asymmetric -- narrow inside
# the portal (the void inside stays dark, no tan disc), wide outside.
core_sigma = np.where(rr < 1.0, 0.17, 0.085) * width  # wide inner falloff
core = np.exp(-((rr - 1.0) / core_sigma) ** 2)
sigma = np.where(rr < 1.0, 0.15, 0.26) * width
shoulder = np.exp(-((rr - 1.0) / sigma) ** 2)
# Inner wash: barely-there inside the portal, fading to nothing at the
# centre so the machine itself is not veiled.
wash = np.clip(1.0 - rr, 0, 1) ** 1.6 * np.exp(-((rr - 0.86) / 0.30) ** 2)
# Faint uneven interior luminosity (fix 3): imagined space behind the
# cabinet, not a filled disc -- strongest off-centre, zero at the rim.
# Wash dies before the rim on the right side (attempt-2 fix 1): no
# complete inner ellipse can be traced.
cos_t = np.where(r > 1e-6, dx / np.maximum(r, 1e-6), 0.0)
interior = (np.exp(-(rr / 0.62) ** 2)
            * (0.65 + 0.35 * np.sin(theta + 0.8) * np.cos(2 * theta - 0.5))
            * np.clip(1.15 - 1.5 * np.clip(cos_t, 0, None), 0.08, 1.0))
outer = np.exp(-np.clip(rr - 1.0, 0, None) / 0.13) * (rr > 1.0)

# Peak alpha ~0.65: a halo you feel around the machine, not a neon tube.
# Attempt 4 redesign (reviews 6/7/7: ring+wash kept resolving as a grey
# egg backdrop card): a halo is light gathering, not a drawn ellipse.
# Main term is now a wide radial glow centred behind the cabinet, spilling
# unevenly around the silhouette; the rim survives only as a faint hint.
glow = np.exp(-((rr - 0.80) / 0.70) ** 2)  # single continuous falloff, no rim terms
alpha = 0.36 * glow * bright  # attempt 5: one term only, no traceable boundary
# Bottom arc fades almost out (fix 2): the base shadow sits in void,
# not on a lit spotlight-disc edge.
sin_t = np.where(r > 1e-6, dy / np.maximum(r, 1e-6), 0.0)
bottom = np.clip((sin_t - 0.30) / 0.70, 0, 1) ** 2
alpha *= 1.0 - 0.95 * bottom * np.clip((rr - 0.55) / 0.45, 0, 1)
# Top arc eased (attempt-2 fix 2): halo never outshines the chrome lid.
top = np.clip((-sin_t - 0.45) / 0.55, 0, 1) ** 2
alpha *= 1.0 - 0.45 * top * np.clip((rr - 0.6) / 0.4, 0, 1)
# Lever break-through (fix 4): rim fades at upper right (~-45 deg, where
# the lever ball crosses) so the crossing reads intentional.
dtheta = np.arctan2(np.sin(theta + np.pi / 4), np.cos(theta + np.pi / 4))
alpha *= 1.0 - 0.55 * np.exp(-(dtheta / 0.38) ** 2) * np.clip((rr - 0.6) / 0.4, 0, 1)
# guarantee a fully transparent canvas edge (no rectangle in the void)
alpha *= np.clip((1.30 - rr) / 0.14, 0, 1)
alpha = np.clip(alpha, 0, 1)

# Colour ramp by radius: warm ivory core -> pale gold -> cool cyan edge.
def ramp(t, stops):
    t = np.clip(t, 0, 1)
    out = np.zeros(t.shape + (3,))
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        m = (t >= t0) & (t <= t1)
        f = np.where(m, (t - t0) / max(t1 - t0, 1e-9), 0)[..., None]
        out = np.where(m[..., None], np.array(c0) * (1 - f) + np.array(c1) * f, out)
    return out

rgb = ramp((rr - 0.72) / 0.55, [
    (0.00, (255, 208, 145)),   # warm ivory inside
    (0.45, (255, 233, 192)),   # near-white warm core on the ring
    (0.72, (214, 232, 240)),   # cooling shoulder
    (1.00, (150, 198, 226)),   # pale cyan outer falloff
])

img = np.dstack([rgb, alpha * 255]).astype(np.uint8)
Image.fromarray(img, "RGBA").save("slot_portal_halo.png")
print("slot_portal_halo.png", W, H,
      "alpha max", int(alpha.max() * 255),
      "edge alpha max", int(max(alpha[0].max(), alpha[-1].max(),
                                alpha[:, 0].max(), alpha[:, -1].max()) * 255))
