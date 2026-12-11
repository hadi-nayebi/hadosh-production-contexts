"""J0189/P081: word chips (B031 chip plate, J0177 recipe), ink words/tags (no plate), and the 12,000-directions bar panel."""
import sys, pathlib, random, shutil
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
    ImageDraw.Draw(im).text((W / 2 - tw / 2 - x0, 89 - asc), text, font=font, fill=(39, 42, 21, 255))
    im.save(OUT / f'J0189-chip-{name}.webp', quality=92); print(name, im.size)
INK = (58, 42, 24, 255); TEAL = (24, 58, 60, 255)
def ink(text, name, col=INK, size=56):
    f = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf', size)
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    # fixed vertical metrics so separate word images share one baseline
    asc, desc = f.getmetrics(); x0, _, x1, _ = d.textbbox((0, 0), text, font=f)
    im = Image.new('RGBA', (x1 - x0 + 24, asc + desc + 16), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((12 - x0, 8), text, font=f, fill=col)
    im.save(OUT / f'J0189-tag-{name}.webp', quality=92); print(name, im.size)
for w in ('vessel', 'made', 'travel', 'water', 'ship', 'craft'): chip(w, w)
chip('a vessel made to travel on water', 'definition')
chip('a building people live in', 'house-def')
for w in ('a', 'vessel', 'made', 'to', 'travel', 'on', 'water'): ink(w, f'w-{w}')
ink('?', 'question')
ink('about 12,000 directions', 'twelve-k', TEAL)
# bar panel: two rows of 64 coordinates (seeded), second row = first + small noise; ink labels, no plate on text
rng = random.Random(92)
n = 64; vals = [rng.gauss(0, 1) for _ in range(n)]; vals2 = [v + rng.gauss(0, 0.16) for v in vals]
PW, PH = 1840, 520; im = Image.new('RGBA', (PW, PH), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
dr.rounded_rectangle((0, 0, PW - 1, PH - 1), 28, fill=(236, 228, 208, 235), outline=(110, 92, 64, 255), width=4)
fl = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf', 100)  # J0200: 64 -> 100, panel row label cap 17 -> ~27 px at 720p
for row, (lab, vv, col) in enumerate((('boatness', vals, (95, 62, 22, 255)), ('definition', vals2, (31, 84, 88, 255)))):
    cy = 120 + row * 200
    dr.text((40, cy - 104), lab, font=fl, fill=col)
    x0 = 600; bw = (PW - x0 - 50) / n
    dr.line((x0, cy, PW - 40, cy), fill=(140, 124, 96, 255), width=2)
    for i, v in enumerate(vv):
        hgt = max(-1, min(1, v / 2.2)) * 80
        x = x0 + i * bw
        dr.rectangle((x + 3, min(cy, cy - hgt), x + bw - 4, max(cy, cy - hgt)), fill=col)
dr.text((600, PH - 128), 'first 64 of about 12,000', font=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf', 96), fill=(70, 58, 40, 255))
im.save(OUT / 'J0189-bars.webp', quality=92); print('bars', im.size)
J = pathlib.Path.home()/'workspace/section-zero/polish/plans/jobs/J0177-p080/src'
for k in ('chip-boat', 'chip-house', 'chip-boatness'):
    shutil.copyfile(J / f'J0177-{k}.webp', OUT / f'J0189-{k}.webp')
def ink2(lines, name, col=TEAL, size=56):
    f = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf', size)
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); asc, desc = f.getmetrics(); lh = asc + desc
    ws = [d.textlength(t, font=f) for t in lines]
    im = Image.new('RGBA', (int(max(ws)) + 24, lh * len(lines) + 16), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    for i, (t, w) in enumerate(zip(lines, ws)): dr.text((12 + (max(ws) - w) / 2, 8 + i * lh), t, font=f, fill=col)
    im.save(OUT / f'J0189-tag-{name}.webp', quality=92); print(name, im.size)
ink2(['a vessel made', 'to travel on water'], 'definition')
ink2(['a building', 'people live in'], 'house-def')
