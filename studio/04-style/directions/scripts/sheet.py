"""directions-sheet.jpg: the nine frames in a 3x3 grid (rows: directions A, B, C; columns: KF02, KF12, KF20), each tile
labelled with the frame, its line and its measured render time; plus a 480-px review grid (/tmp) for the 480 judge.
usage: python3 sheet.py"""
import json
import os
from PIL import Image, ImageDraw, ImageFont

DIR = '/home/claude/q4/wt/studio/04-style/directions'
T = json.load(open(f'{DIR}/renders/timings.json'))
ROWS = [('A', 'A  Afterglow: light, silhouette and air (pre-lit emission, one glossy bounce)'),
        ('B', 'B  Grains: the world made of the tokens\' grains (A\'s set resampled to screen-even grains)'),
        ('C', 'C  Miniature: a lit model set, macro lens (physical light, 2 bounces, tilt-shift)')]
COLS = [('02', 'KF02 0:05.6  "Three point two quadrillion tokens..."'), ('12', 'KF12 0:46.0  "A voice becomes text;"'),
        ('20', 'KF20 1:16.4  "If the industrial revolution multiplied..."')]
TW, TH = 800, 450
M = 14
LH = 34
font = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 22)
fsm = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf', 18)
ftitle = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 28)
W = M + 3 * (TW + M)
H = 60 + 3 * (LH + TH + 2 * LH + M) + M
sheet = Image.new('RGB', (W, H), (24, 24, 30))
d = ImageDraw.Draw(sheet)
d.text((M, 16), 'Quadrillion: three visual directions on the same three hard frames (1920x1080 Cycles, CPU 4 cores; time = measured render, build not included)', font=ftitle, fill=(240, 232, 214))
y = 60
grid = Image.new('RGB', (3 * 480, 3 * 270))
for ri, (r, rname) in enumerate(ROWS):
    d.text((M, y + 6), rname, font=font, fill=(242, 190, 110))
    y += LH
    for ci, (c, cname) in enumerate(COLS):
        p = f'{DIR}/renders/{r}_KF{c}.png'
        x = M + ci * (TW + M)
        if os.path.exists(p):
            im = Image.open(p).convert('RGB')
            sheet.paste(im.resize((TW, TH), Image.LANCZOS), (x, y))
            grid.paste(im.resize((480, 270), Image.LANCZOS), (ci * 480, ri * 270))
        k = f'{r}_KF{c}'
        t = T.get(k, {})
        rt = t.get('render', {}).get('cold', '?')
        extra = ''
        if t.get('grains'):
            extra = f'   {t["grains"] / 1e6:.1f} M grains, made in {t.get("convert_s")} s'
        d.text((x, y + TH + 6), cname, font=fsm, fill=(210, 206, 220))
        d.text((x, y + TH + 6 + 26), f'render {rt} s @ {t.get("spp", "?")} spp{extra}', font=fsm, fill=(170, 200, 170))
    y += TH + 2 * LH + M
sheet.save(f'{DIR}/directions-sheet.jpg', quality=90)
grid.save('/tmp/dirs/grid480.png')
print('sheet', sheet.size)
