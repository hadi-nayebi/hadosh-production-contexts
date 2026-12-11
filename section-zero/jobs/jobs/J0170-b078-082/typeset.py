#!/usr/bin/env python3
"""J0170 (P077): word chips (same plate look as the live B031 chips, via J0079's chip-canoe plate) and ink category tags
(no plate) for B078-B082. Writes into the job worktree asset dir. Text only; our own typesetting, no ChatGPT pixels."""
import pathlib, sys
from PIL import Image, ImageDraw, ImageFont
J = pathlib.Path(__file__).resolve().parent
OUT = J / 'wt/system/scenes/assets/opening/muse/b078-082'
OUT.mkdir(parents=True, exist_ok=True)
SRC = pathlib.Path.home() / 'workspace/section-zero/polish/pipeline/jobs/J0079-p057/system/scenes/proto/assets'
base = Image.open(SRC / 'chip-canoe.webp').convert('RGBA'); H = base.height
L = base.crop((0, 0, 36, H)); MID = base.crop((16, 0, 36, H)); R = base.crop((282, 0, base.width, H))
fchip = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf', 88)
ftag = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf', 56)

def chip(text):
    x0, y0, x1, y1 = ImageDraw.Draw(Image.new('RGBA', (10, 10))).textbbox((0, 0), text, font=fchip); tw = x1 - x0
    W = max(L.width + R.width + 32, tw + 2 * 44)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    im.alpha_composite(L, (0, 0)); im.alpha_composite(MID.resize((W - L.width - R.width, H), Image.BICUBIC), (L.width, 0))
    im.alpha_composite(R, (W - R.width, 0))
    asc = fchip.getmetrics()[0]
    ImageDraw.Draw(im).text(((W - 30) / 2 - tw / 2 - x0 + 4, 89 - asc), text, font=fchip, fill=(39, 42, 21, 255))
    im.save(OUT / f'J0170-chip-{text.replace(" ", "-")}.webp', quality=92)

def tag(text):
    x0, y0, x1, y1 = ImageDraw.Draw(Image.new('RGBA', (8, 8))).textbbox((0, 0), text, font=ftag)
    im = Image.new('RGBA', (x1 - x0 + 24, 84), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((12 - x0, 12 - y0 + 4), text, font=ftag, fill=(58, 42, 24, 255))
    im.save(OUT / f'J0170-tag-{text.replace(" ", "-")}.webp', quality=92)

CHIPS = ['hut', 'cottage', 'mansion', 'boat', 'house', 'sail', 'king', 'wood', 'stone', 'houses', 'bricks', 'size', 'speed',
         'patrol', 'sport', 'transport']
TAGS = ['size', 'age', 'location', 'speed', 'concept space', 'floor area', 'material cost', 'nature', 'things people make',
        'qualities', 'things people do']
if __name__ == '__main__':
    for c in CHIPS: chip(c)
    for t in TAGS: tag(t)
    print(len(CHIPS), 'chips', len(TAGS), 'tags ->', OUT)
