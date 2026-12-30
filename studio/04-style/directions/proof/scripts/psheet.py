"""proof-sheet.jpg (v2): the four proof frames (KF01, KF02, KF12, KF20) at 960 px each in a 2x2 grid with their line,
render time and key measures; a 480 and a 390 px row (as a phone shows them); the one cloud at three sizes (KF02's
crop at full size, at 390-px-frame scale, and 64 px wide) beside KF20's night cloud at its native size; the KF20
moving test's frames 1, 20, 40, 60 with its timing. usage: python3 psheet.py"""
import json
import os
from PIL import Image, ImageDraw, ImageFont

P = '/home/claude/q4/wt/studio/04-style/directions/proof'
T = json.load(open(f'{P}/renders/timings.json'))
MV = json.load(open(f'{P}/renders/moving_test_kf20.json'))['summary'] if os.path.exists(f'{P}/renders/moving_test_kf20.json') else None
FR = [('01', 'KF01 0:00.8  her at her window (face frame)'), ('02', 'KF02 0:05.6  "Three point two quadrillion tokens..."'),
      ('12', 'KF12 0:46.0  "A voice becomes text;"'), ('20', 'KF20 1:16.4  "If the industrial revolution multiplied..."')]
TW, TH, M, LH = 960, 540, 16, 30
f1 = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 21)
f2 = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf', 17)
ft = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 27)
W = M + 2 * (TW + M)
rows_small = 270 + M + 219 + M
CLH = 300
H = 64 + 2 * (TH + 2 * LH + M) + LH + rows_small + LH + CLH + M + LH + 270 + 2 * LH + M
sh = Image.new('RGB', (W, H), (22, 22, 28))
d = ImageDraw.Draw(sh)
d.text((M, 18), 'Quadrillion, Direction A hybrid: proof v2 (review-proof-v1 fixes; 1920x1080 Cycles, 4 CPU cores, no denoiser)', font=ft, fill=(240, 232, 214))
y = 64
for i, (k, name) in enumerate(FR):
    x = M + (i % 2) * (TW + M)
    yy = y + (i // 2) * (TH + 2 * LH + M)
    p = f'{P}/renders/P_KF{k}.png'
    if os.path.exists(p):
        sh.paste(Image.open(p).convert('RGB').resize((TW, TH), Image.LANCZOS), (x, yy))
    t = T.get(f'P_KF{k}', {})
    d.text((x, yy + TH + 4), name, font=f1, fill=(232, 222, 236))
    extra = ''
    if 'sea_fraction' in t:
        extra = f"   sea {round(100 * t['sea_fraction'])} %   cloud {t['cloud_width_px']} px wide   stations at x {t['stations_px'][1][0]} and {t['stations_px'][0][0]}"
    if 'text_em_px' in t:
        extra = f"   em {t['text_em_px']} px"
    if 'n_streams' in t:
        extra += f"   {t['n_streams']} streams, no crossings"
    d.text((x, yy + TH + 4 + LH), f"render {t.get('render', {}).get('cold', '?')} s at {t.get('spp', '?')} spp{extra}", font=f2, fill=(170, 205, 170))
y += 2 * (TH + 2 * LH + M)
d.text((M, y + 4), 'At 480 px and 390 px (phone width)', font=f1, fill=(242, 190, 110))
y += LH
x = M
for k, _ in FR:
    p = f'{P}/renders/P_KF{k}_480.png'
    if os.path.exists(p):
        sh.paste(Image.open(p), (x, y))
        sh.paste(Image.open(p.replace('_480', '_390')), (x, y + 270 + M))
    x += 480 + M
y += rows_small
d.text((M, y + 4), 'The one cloud (v3, the same cached mesh): KF02 at full size, at a 390 px frame\'s scale, 64 px wide; KF20 at night, native size', font=f1, fill=(242, 190, 110))
y += LH
cb = json.load(open(f'{P}/renders/cloud_box.json')) if os.path.exists(f'{P}/renders/cloud_box.json') else None
if cb and os.path.exists(f'{P}/renders/P_KF02.png'):
    im = Image.open(f'{P}/renders/P_KF02.png').convert('RGB')
    c = im.crop(tuple(cb['kf02']))
    s = CLH / c.height
    big = c.resize((int(c.width * s), CLH), Image.LANCZOS)
    sh.paste(big, (M, y))
    x = M + big.width + M
    k390 = 390 / 1920
    small = c.resize((max(1, int(c.width * k390)), max(1, int(c.height * k390))), Image.LANCZOS)
    sh.paste(small, (x, y + CLH - small.height))
    x += small.width + M
    t64 = c.resize((64, max(1, int(64 * c.height / c.width))), Image.LANCZOS)
    sh.paste(t64, (x, y + CLH - t64.height))
    x += 64 + 3 * M
    if os.path.exists(f'{P}/renders/P_KF20.png'):
        c2 = Image.open(f'{P}/renders/P_KF20.png').convert('RGB').crop(tuple(cb['kf20']))
        sh.paste(c2, (x, y + CLH - c2.height))
        s2 = min(3, CLH / c2.height)
        c2b = c2.resize((int(c2.width * s2), int(c2.height * s2)), Image.NEAREST)
        sh.paste(c2b, (x + c2.width + M, y + CLH - c2b.height))
y += CLH + M
d.text((M, y + 4), 'Moving test 2, KF20 dolly in depth, the web\'s wave on "multiplied": frames 1, 20, 40, 60 (film 75.40, 76.03, 76.70, 77.37 s)', font=f1, fill=(242, 190, 110))
y += LH
x = M
for f in (1, 20, 40, 60):
    p = f'{P}/frames/kf20/f{f:03d}.png'
    if os.path.exists(p):
        sh.paste(Image.open(p).convert('RGB').resize((480, 270), Image.LANCZOS), (x, y))
    x += 480 + M
y += 270 + 4
if MV:
    r = MV['render_s']
    d.text((M, y), f"60 frames, motion blur, no denoiser: mean {r['mean']} s, max {r['max']} s a frame (budget 25 s).  Sky change {MV['sky_change_levels']['mean']} levels/frame;  "
                   f"speck energy step {round(100 * MV['speck_energy_rel_step']['mean'], 1)} % mean, far points {round(100 * MV['far_points_rel_step']['mean'], 1)} % mean.", font=f2, fill=(170, 205, 170))
sh.save(f'{P}/proof-sheet.jpg', quality=90)
print('sheet', sh.size)
