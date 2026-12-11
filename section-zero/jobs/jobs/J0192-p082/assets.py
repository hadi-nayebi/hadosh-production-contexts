"""J0192/P082: word chips (same plate as live B031 chips, J0177/P035 recipe) + ink tags (no plate)."""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
SRC = pathlib.Path.home()/'workspace/section-zero/polish/pipeline/jobs/J0079-p057/system/scenes/proto/assets/chip-canoe.webp'
base = Image.open(SRC).convert('RGBA'); H = base.height
L = base.crop((0, 0, 36, H)); MID = base.crop((16, 0, 36, H)); R = base.crop((282, 0, base.width, H))
font = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf', 88)
def chip(text, name):
    x0, y0, x1, y1 = ImageDraw.Draw(Image.new('RGBA', (10, 10))).textbbox((0, 0), text, font=font); tw = x1 - x0
    W = max(L.width + R.width + 32, tw + 88)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); im.alpha_composite(L, (0, 0))
    im.alpha_composite(MID.resize((W - L.width - R.width, H), Image.BICUBIC), (L.width, 0)); im.alpha_composite(R, (W - R.width, 0))
    asc = font.getmetrics()[0]
    ImageDraw.Draw(im).text(((W - 30) / 2 - tw / 2 - x0 + 4, 89 - asc), text, font=font, fill=(39, 42, 21, 255))
    im.save(OUT / f'J0192-chip-{name}.webp', quality=92); print(name, im.size)
def ink(text, name, col=(58, 42, 24, 255)):
    f = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf', 56)
    x0, y0, x1, y1 = ImageDraw.Draw(Image.new('RGBA', (8, 8))).textbbox((0, 0), text, font=f)
    im = Image.new('RGBA', (x1 - x0 + 24, 84), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((12 - x0, 12 - y0 + 4), text, font=f, fill=col)
    im.save(OUT / f'J0192-tag-{name}.webp', quality=92); print(name, im.size)
TEAL = (24, 58, 60, 255)
for w in ('vessel', 'made', 'water', 'store', 'boat', 'container', 'boats', 'houses', 'tools', 'canoe', 'yacht', 'galleon'): chip(w, w)
chip('travel on', 'travel-on')
for t, n in (('things people make', 'make'), ('nature', 'nature'), ('things people do', 'do'), ('qualities', 'qualities'),
             ('people', 'people'), ('time & places', 'time-places'), ('a sketch', 'sketch'), ('own starting point', 'own-start'),
             ('one shared origin', 'one-origin')):
    ink(t, n)
ink('text calculator', 'text-calculator', TEAL)
