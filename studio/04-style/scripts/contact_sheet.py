"""Quadrillion stage 3: the style-frame contact sheet (04-style/style-frames-sheet.jpg)."""
import json
import os
from PIL import Image, ImageDraw, ImageFont

OUT = '/home/claude/q4/wt/studio/04-style'
FR = [('sf1_0003', '0:03.0', 'Hero line under the lit cloud base', 'C1, 35 mm'),
      ('sf6_0025', '0:25.0', 'The wall: face, strip and cliff base', 'C3, 1.1 km, 24 mm'),
      ('sf7_0045', '0:45.0', 'Her window: the answer; room 2 speaking', 'C5, 13.5 m, 45 mm'),
      ('sf2_0112', '1:12.5', 'Above the deck: a honey glow over lit land', 'C8, 3.3 km, 20.5 mm'),
      ('sf3_0120', '1:21.0', '"Cognitive": honey inside the electric lights', 'C10, 3.2 km, 22.6 mm'),
      ('sf5_0150', '1:50.6', 'The 2017 board: attention, "cup"', 'C11, 5.5 m, 65 mm'),
      ('sf4_0205', '2:05.3', 'Act 4: clumps of small cloud, first rain', 'C13, 900 m, 24 mm')]
W, Hh = 760, 428
pad, lab = 24, 74
font = ImageFont.truetype('/home/claude/q4/wt/assets/fonts/Lora-SemiBold.ttf', 22)
small = ImageFont.truetype('/home/claude/q4/wt/assets/fonts/IBMPlexSans-Medium.ttf', 16)
NC = 4
sheet = Image.new('RGB', (NC*W+(NC+1)*pad, 2*(Hh+lab)+3*pad+50), (34, 31, 36))
d = ImageDraw.Draw(sheet)
d.text((pad, 16), 'Quadrillion - stage 3 style frames v3 (Cycles, 1920x1080, emission-only stage; times at shot settings: 16 spp, no denoiser)', font=font, fill=(243, 230, 200))
SHOT = json.load(open(f'{OUT}/frames/shot_settings_times_v3.json')) if os.path.exists(f'{OUT}/frames/shot_settings_times_v3.json') else {}
for i, (tag, t, what, cam) in enumerate(FR):
    r, c = divmod(i, NC)
    x = pad+c*(W+pad); y = 60+pad+r*(Hh+lab+pad)
    im = Image.open(f'{OUT}/frames/{tag}.png').convert('RGB').resize((W, Hh), Image.LANCZOS)
    sheet.paste(im, (x, y))
    info = json.load(open(f'{OUT}/frames/{tag}.json'))
    rt = SHOT.get(tag, info['render'])
    d.text((x, y+Hh+8), f'{t}  {what}', font=font, fill=(243, 230, 200))
    d.text((x, y+Hh+40), f'{cam}  |  render {rt["warm"]:.1f} s warm, {rt["cold"]:.1f} s cold  |  {tag}.blend {info["blend_mb"]} MB',
           font=small, fill=(200, 190, 175))
# the sixth cell: the palette
x = pad+3*(W+pad); y = 60+pad+(Hh+lab+pad)
pal = [('cream light', '#FCF3E0'), ('cream', '#F3E6C8'), ('honey', '#E8A94A'), ('honey deep', '#8A5A14'), ('ink honey', '#6A481B'),
       ('arc', '#B9772A'), ('warm white', '#FFF4E0'), ('electric', '#CFE0F2'), ('ink', '#3A2E26'), ('under core', '#3E3239'),
       ('under seam', '#86591A'), ('under far', '#6E5560'), ('glow shell', '#A28E9C'), ('clump shade', '#8C7686'),
       ('under belly', '#7A5A3C'), ('afterglow', '#E9C3A2'), ('sky low', '#B5AAC0'), ('sky top', '#6F6B92'),
       ('night land', '#25262C'), ('face foot', '#6E5C68'), ('face top', '#E2D0CC'), ('stone eye', '#544E49'), ('board', '#F2F0EA'),
       ('lamp', '#F4D8A8')]
d.text((x, y-2), 'Palette (hex; one meaning per colour)', font=small, fill=(243, 230, 200))
sw, sh = 120, 50
for k, (n, hx) in enumerate(pal):
    cx = x+(k % 6)*(sw+6); cy = y+24+(k//6)*(sh+44)
    rgb = tuple(int(hx[j:j+2], 16) for j in (1, 3, 5))
    d.rectangle([cx, cy, cx+sw, cy+sh], fill=rgb)
    d.text((cx, cy+sh+3), n, font=small, fill=(220, 210, 195))
    d.text((cx, cy+sh+20), hx, font=small, fill=(170, 160, 150))
sheet.save(f'{OUT}/style-frames-sheet.jpg', quality=90)
print(sheet.size)
