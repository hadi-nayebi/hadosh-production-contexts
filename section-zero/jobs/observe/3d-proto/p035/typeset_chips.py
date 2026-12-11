#!/usr/bin/env python3
"""P035 (J0047): typeset extra word chips in the SAME look as the live B031 chips (chip-canoe plate:
cream face, bevel, drop shadow), so prototype labels match the video. Plate = left/right ends of
chip-canoe.webp + a tiled text-free middle strip; text = Noto Sans Regular, colour sampled (39,42,21),
size chosen so x-height = 47 px like 'canoe' (cap ~64 px on a 126 px chip). PROTOTYPE asset."""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / 'system/scenes/proto/assets/chip-canoe.webp'
OUT = HERE / 'system/scenes/proto/assets'
FONT = '/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf'
base = Image.open(SRC).convert('RGBA')
H = base.height
L = base.crop((0, 0, 36, H)); MID = base.crop((16, 0, 36, H)); R = base.crop((282, 0, base.width, H))
font = ImageFont.truetype(FONT, 88)
def chip(text, name):
    d0 = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    x0, y0, x1, y1 = d0.textbbox((0, 0), text, font=font)
    tw = x1 - x0
    W = max(L.width + R.width + 32, tw + 2 * 44)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    im.alpha_composite(L, (0, 0))
    im.alpha_composite(MID.resize((W - L.width - R.width, H), Image.BICUBIC), (L.width, 0))   # one stretched strip: no repeating seams
    im.alpha_composite(R, (W - R.width, 0))
    d = ImageDraw.Draw(im)
    # baseline of 'canoe' sits at y=89 in the source; Noto ascender offset -> place baseline at 89
    asc = font.getmetrics()[0]
    d.text(((W - 30) / 2 - tw / 2 - x0 + 4, 89 - asc), text, font=font, fill=(39, 42, 21, 255))
    im.save(OUT / f'chip-{name}.webp', quality=92)
    return W
for t in sys.argv[1:] or ['size', 'speed', 'age', 'cost', 'material', 'cargo', 'things people make']:
    print(t, chip(t, t.replace(' ', '-')))
