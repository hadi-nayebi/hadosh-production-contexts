#!/usr/bin/env python3
"""ASSET-U04-TRAY-AXES (row 13168): handwritten teal tray-floor axis labels +
bracket, code-lettered with vendored OFL hand fonts, transparent PNG.
Acceptance: plans/context/units/unit-04/panels_v5/p14.jpg, p15.jpg, p16.jpg.
No plaque, no background: placement/timing/motion stay in JSON (APPLY rows)."""
import math, os, random
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.expanduser("~/workspace/section-zero/polish/plans/context/units/unit-01/fonts")
OUT = os.environ.get("AXES_OUT", os.path.join(HERE, "out"))
os.makedirs(OUT, exist_ok=True)

TEAL = (18, 138, 122, 255)       # Size/History ink in P14
TEAL_DARK = (10, 105, 92, 255)   # SPEED ink in P15
INK = (24, 62, 52, 255)          # bracket dark green in P14-P16
ORANGE = (232, 116, 28, 255)     # question mark in P16

def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)

def lettered(parts, size=220, font_name="Kalam-Bold.ttf", pad=40, tracking=0.02):
    """parts: list of (text, colour). Per-letter rotation/baseline/size jitter,
    seeded from the text so rebuilds are identical (LETTERING_STANDARD)."""
    rng = random.Random("".join(t for t, _ in parts))
    glyphs = []  # (char, colour, font, w, dy, rot)
    for text, colour in parts:
        for ch in text:
            s = int(size * rng.uniform(0.97, 1.03))
            f = font(font_name, s)
            w = ImageDraw.Draw(Image.new("RGBA", (8, 8))).textlength(ch, font=f)
            glyphs.append((ch, colour, f, w, rng.uniform(-0.02, 0.02) * size,
                           rng.uniform(-1.5, 1.5)))
    total_w = sum(g[3] for g in glyphs) + tracking * size * (len(glyphs) - 1)
    H = int(size * 1.9)
    img = Image.new("RGBA", (int(total_w) + 2 * pad, H), (0, 0, 0, 0))
    x = pad
    base_y = H // 2
    for ch, colour, f, w, dy, rot in glyphs:
        cell = Image.new("RGBA", (int(w) + 60, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(cell)
        d.text((30, base_y + dy), ch, font=f, fill=colour, anchor="lm")
        cell = cell.rotate(rot, resample=Image.BICUBIC, center=(30 + w / 2, base_y))
        img.alpha_composite(cell, (int(x) - 30, 0))
        x += w + tracking * size
    return img.crop(img.getbbox())

def arrow(length=1100, angle_deg=0, colour=TEAL, width=16, seed="arrow"):
    """Hand-drawn-feel axis arrow: slight wobble, round caps, open arrowhead.
    angle_deg: 0 = pointing right, -90 = up, -145 = back (up-left, as P14)."""
    rng = random.Random(seed)
    S = length + 240
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = cy = S / 2
    a = math.radians(angle_deg)
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy, ux
    pts = []
    for i in range(41):
        t = i / 40
        wob = math.sin(t * math.pi * 2.2) * 5 + rng.uniform(-2, 2)
        pts.append((cx + ux * (t - 0.5) * length + px * wob,
                    cy + uy * (t - 0.5) * length + py * wob))
    d.line(pts, fill=colour, width=width, joint="curve")
    tip = pts[-1]
    for sgn in (1, -1):
        ha = a + sgn * math.radians(152)
        end = (tip[0] + math.cos(ha) * 95, tip[1] + math.sin(ha) * 95)
        mid = (tip[0] + math.cos(ha) * 48 + px * sgn * 4,
               tip[1] + math.sin(ha) * 48 + py * sgn * 4)
        d.line([tip, mid, end], fill=colour, width=width, joint="curve")
    for p in (pts[0], tip):
        d.ellipse([p[0] - width / 2, p[1] - width / 2,
                   p[0] + width / 2, p[1] + width / 2], fill=colour)
    return img.crop(img.getbbox())

def save(img, name):
    img.save(os.path.join(OUT, name))
    print(name, img.size, img.mode)

save(lettered([("Size", TEAL)]), "label-size.png")
save(lettered([("History", TEAL)]), "label-history.png")
# SPEED with up arrow at its left, as P15
speed = lettered([("SPEED", TEAL_DARK)], size=200)
up = arrow(length=300, angle_deg=-90, colour=TEAL_DARK, width=18, seed="speed-up")
combo = Image.new("RGBA", (up.width + 30 + speed.width,
                           max(up.height, speed.height)), (0, 0, 0, 0))
combo.alpha_composite(up, (0, (combo.height - up.height) // 2))
combo.alpha_composite(speed, (up.width + 30, (combo.height - speed.height) // 2))
save(combo, "label-speed-up.png")
save(lettered([("[ size, history, speed ]", INK)], size=190,
              font_name="PatrickHand-Regular.ttf"), "bracket-3.png")
save(lettered([("[ size, history, speed, ", INK), ("?", ORANGE), (" ]", INK)],
              size=190, font_name="PatrickHand-Regular.ttf"), "bracket-4.png")
save(arrow(angle_deg=0, seed="size-axis"), "axis-arrow-right.png")
save(arrow(angle_deg=-145, seed="history-axis"), "axis-arrow-back.png")
save(arrow(angle_deg=-90, colour=TEAL_DARK, seed="speed-axis"), "axis-arrow-up.png")
