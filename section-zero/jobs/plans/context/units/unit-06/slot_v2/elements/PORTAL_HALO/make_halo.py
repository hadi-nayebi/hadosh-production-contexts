#!/usr/bin/env python3
"""SLOT-PORTAL-HALO-U06 (row 58946) attempt 6: soft portal halo asset.

Hadi 2026-12-14 19:20 item 6: we stay in the void, 'imagining' the slot
machine -- a soft halo / portal look around it, its own transparent
asset; placement/timing in scene JSON only.

Attempt history (CRITIQUE.md): 1:6/10 egg outline, 2:7, 3:7 (grey egg
backdrop card, traceable inner ellipse, top-left peak merging with the
chrome lid), 4:6 and 5: diffuse veil (pure-glow redesigns, worse --
do not repeat). Reviewers' named next direction: kill the interior
fill's traceable edge without losing the portal read, top-left peak
below the chrome lid, break the egg geometry, bottom arc fully faded,
lever crossing faded.

Attempt 6 design, answering that direction point by point:
- NO interior fill/wash disc at all. Alpha is one continuous, very wide
  Gaussian falloff around a ring (sigma 0.28 of radius inward, 0.20
  outward), so there is no boundary anywhere to trace -- inside, the
  alpha dies smoothly toward a dark centre; outside, into the void.
- Peak alpha 0.30 (attempt 3 peaked ~0.61): the halo's brightest
  passage composites far below the chrome lid's brightness.
- Egg geometry broken: ring radius wobbles +-7% with angle (2/3/5-lobe
  terms) and brightness is lobed (top-left gathering strongest, left
  next, right faint, bottom ~zero, lever gap upper-right), so no
  single ellipse describes it and the perimeter is incomplete.
- A faint outer echo strand (alpha <=0.06, top-left/left only) gives
  portal depth without a second traceable ring.
- One boundary-free interior cloud (alpha <=0.035, off-centre) so the
  imagined space is not a dead hole; it has no edge and is mostly
  hidden behind the cabinet.
- Cool desaturated colour (188,210,230), warming slightly only in the
  top-left core. Alpha is exactly 0 at every canvas edge.
- Large-scale mist modulation +-10% only (attempt-6a smoke noise read
  dirty and was discarded before review).

Proof: halo composited over the CAMERA attempt3 final frame (row
57495, done+reviewed), drawn 1060x1458 centred (1465,535) in
1920x1080. In the scene the halo layer sits behind the machine; the
proof composites over the flattened frame, so judge the spill around
the cabinet (the interior cloud is the only part over the cabinet and
it is <=0.035 alpha).
"""
import hashlib
import os

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1408
CX, CY = W / 2, H / 2
RX, RY = 362.0, 512.0


def noise_field(seed=11, scale=24):
    rng = np.random.default_rng(seed)
    small = rng.random((scale, int(scale * W / H) + 1)).astype(np.float32)
    im = (Image.fromarray((small * 255).astype(np.uint8))
          .resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(30)))
    a = np.asarray(im).astype(np.float64) / 255.0
    return (a - a.mean()) / (a.std() + 1e-9)


def make_halo():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    dx, dy = (xx - CX) / RX, (yy - CY) / RY
    r = np.sqrt(dx * dx + dy * dy)
    th = np.arctan2(dy, dx)
    # Broken egg: radius varies +-7% around the perimeter.
    wobble = (0.040 * np.sin(2 * th + 0.7) + 0.030 * np.sin(3 * th - 1.4)
              + 0.018 * np.sin(5 * th + 2.1))
    rr = r - wobble
    mist = np.clip(1 + 0.10 * noise_field(), 0.7, 1.3)

    def lobe(c, w):
        d = np.arctan2(np.sin(th - c), np.cos(th - c))
        return np.exp(-(d / w) ** 2)

    # Lobed envelope: top-left gathering, left, lower-left, faint right.
    env = (0.20 + 0.58 * lobe(-2.30, 0.95) + 0.40 * lobe(3.00, 0.85)
           + 0.26 * lobe(2.30, 0.75) + 0.55 * lobe(-0.10, 0.90)
           + 0.24 * lobe(-1.20, 0.80))
    sin_t = np.where(r > 1e-6, dy / np.maximum(r, 1e-6), 0.0)
    env *= 1 - 0.97 * np.clip((sin_t - 0.20) / 0.80, 0, 1) ** 1.4  # bottom dies
    env *= 1 - 0.60 * lobe(-0.80, 0.36)                            # lever gap
    # One continuous wide falloff: no interior fill, no edge anywhere.
    sigma = np.where(rr < 1.0, 0.28, 0.20)
    alpha = 0.30 * np.exp(-((rr - 1.0) / sigma) ** 2) * env * mist
    # Faint outer echo strand, top-left/left only (portal depth).
    alpha += (0.06 * np.exp(-((rr - 1.17) / 0.13) ** 2)
              * (0.7 * lobe(-2.30, 1.0) + 0.4 * lobe(3.00, 0.9)) * mist)
    # Boundary-free interior cloud, off-centre, alpha <= 0.035.
    alpha += 0.035 * np.exp(-(((dx + 0.25) / 0.60) ** 2
                              + ((dy + 0.28) / 0.66) ** 2)) * mist
    alpha *= np.clip((1.34 - rr) / 0.20, 0, 1)   # transparent canvas edge
    alpha = np.clip(alpha, 0, 0.34)
    warm = lobe(-2.30, 0.95) * np.exp(-((rr - 1.0) / 0.28) ** 2)
    base = np.array([188, 210, 230.0])
    warmc = np.array([238, 230, 212.0])
    f = np.clip(warm * 0.45, 0, 1)[..., None]
    rgb = base * (1 - f) + warmc * f
    img = Image.fromarray(np.dstack([rgb, alpha * 255]).astype(np.uint8), "RGBA")
    return img, alpha


def main():
    halo, alpha = make_halo()
    halo_path = os.path.join(HERE, "slot_portal_halo.png")
    halo.save(halo_path)
    void = Image.new("RGB", (W, H), (11, 15, 22))
    void.paste(halo, (0, 0), halo)
    void.save(os.path.join(HERE, "halo_on_void.png"))
    base_path = os.path.join(HERE, "..", "CAMERA", "attempt3", "final",
                             "frame_1_rest.png")
    proof = Image.open(base_path).convert("RGB")
    dw, dh, cx, cy = 1060, 1458, 1465, 535
    layer = halo.resize((dw, dh), Image.LANCZOS)
    proof.paste(layer, (cx - dw // 2, cy - dh // 2), layer)
    proof.save(os.path.join(HERE, "proof_frame_halo.png"))
    proof.resize((390, 219), Image.LANCZOS).save(
        os.path.join(HERE, "proof_frame_halo_390.png"))
    edge = max(alpha[0].max(), alpha[-1].max(),
               alpha[:, 0].max(), alpha[:, -1].max())
    print("slot_portal_halo.png", W, H, "alpha max", round(float(alpha.max()), 3),
          "alpha mean", round(float(alpha.mean()), 4),
          "edge alpha max", round(float(edge), 4),
          "sha256", hashlib.sha256(open(halo_path, "rb").read()).hexdigest()[:12])
    print("proof: halo", dw, "x", dh, "centre", cx, cy, "over", base_path)


if __name__ == "__main__":
    main()
