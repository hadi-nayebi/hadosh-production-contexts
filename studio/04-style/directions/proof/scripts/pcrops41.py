"""renders/v41_crops.jpg: review-proof-v4's six kit fixes on crops, v4 (left) against v4.1 (right) at the same pixels,
each with its measured result. usage: python3 pcrops41.py"""
import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont

P = '/home/claude/q4/wt/studio/04-style/directions/proof'
f1 = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 20)
f2 = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf', 16)
M = 14
R = json.load(open(f'{P}/renders/v41_results.json'))


def im(tag, k):
    return Image.open(f'{P}/v4/P_KF{k}.png' if tag == 'v4' else f'{P}/renders/P_KF{k}.png').convert('RGB')


def pair(k, box, s, rs=Image.LANCZOS, scale390=False):
    out = []
    for tag in ('v4', 'v41'):
        a = im(tag, k)
        if scale390:
            a = a.resize((390, 219), Image.LANCZOS)
        c = a.crop(box)
        out.append(c.resize((int(c.width * s), int(c.height * s)), rs))
    return out


def frame_pair(f, box, s):
    out = []
    for d in ('kf20_v4', 'kf20'):
        c = Image.open(f'{P}/frames/{d}/f{f:03d}.png').convert('RGB').crop(box)
        out.append(c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS))
    return out


def enc390(mp4, f):
    tmp = f'/tmp/pf/enc390_{os.path.basename(os.path.dirname(mp4))}_{f}.png'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', mp4, '-vf', f"select=eq(n\\,{f - 1}),scale=390:-2:flags=lanczos", '-vframes', '1', tmp], check=True)
    return Image.open(tmp).convert('RGB')


rows = [
    ('1  Screen-lit skin (KF01 face, 2x)', pair('01', (800, 590, 1000, 790), 2), R['1']),
    ('1  Skin blotches (KF12 face, 2x)', pair('12', (1110, 480, 1330, 700), 1.8), R['1b']),
    ('2  Cloud lobe edges and light (KF02)', pair('02', (330, 70, 980, 560), 0.62), R['2']),
    ('3  Voice tokens clear of the face, arc (KF12)', pair('12', (330, 280, 1400, 760), 0.38), R['3']),
    ('4  KF20 cloud over the city (390 px frame, 4x)', pair('20', (270, 85, 360, 135), 4.0, scale390=True), R['4']),
    ('5  KF20 lines and towns at 390 px (whole frame)', pair('20', (0, 0, 390, 219), 1.0, scale390=True), R['5']),
    ('5  KF20 lines and towns at 1080 (crop)', pair('20', (150, 480, 900, 830), 0.55), R['5b']),
    ('6  KF20 far headland (3x)', pair('20', (1180, 360, 1350, 470), 2.2), R['6']),
]
if os.path.exists(f'{P}/frames/kf20/f056.png'):
    rows.append(('6  Left plume top in the dive (move frame 56, 2x)', frame_pair(56, *R['6b_box']), R['6b']))
if os.path.exists(f'{P}/renders/moving_test_kf20_720p.mp4'):
    rows.append(('5  The wave at phone size: 720p encode at 390 px, frame 24', [enc390(f'{P}/v4/moving_test_kf20_720p.mp4', 24), enc390(f'{P}/renders/moving_test_kf20_720p.mp4', 24)], R['5c']))
W = M + max(a.width + b.width + 3 * M for _, (a, b), _ in rows) + 520
H = 50 + sum(max(a.height, 80) + 2 * M + 8 for _, (a, b), _ in rows)
sh = Image.new('RGB', (W, H), (22, 22, 28)); d = ImageDraw.Draw(sh)
d.text((M, 12), 'Proof v4.1: review-proof-v4 kit fixes on crops. Left v4, right v4.1 (same pixels).', font=f1, fill=(240, 232, 214))
y = 50
for name, (a, b), txt in rows:
    d.text((M, y), name, font=f1, fill=(242, 190, 110))
    y += 26
    sh.paste(a, (M, y)); sh.paste(b, (2 * M + a.width, y))
    tx = 3 * M + a.width + b.width + M
    yy = y
    for line in txt:
        d.text((tx, yy), line, font=f2, fill=(170, 205, 170)); yy += 21
    y += max(a.height, 80) + M
sh = sh.crop((0, 0, W, y + M))
sh.save(f'{P}/renders/v41_crops.jpg', quality=90)
print('crops', sh.size)
