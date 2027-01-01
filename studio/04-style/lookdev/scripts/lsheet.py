"""Compose the look-dev sheets (PIL): panels with captions, a 390 px row at true size, 1:1 crops, render times."""
import os
import json
from PIL import Image, ImageDraw, ImageFont

LOOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(LOOK, 'renders')
FB = '/home/claude/q4/wt/assets/fonts/IBMPlexSans-SemiBold.ttf'
FM = '/home/claude/q4/wt/assets/fonts/IBMPlexSans-Medium.ttf'
BG = (34, 32, 42)
INK = (236, 230, 220)
DIM = (170, 164, 176)


def font(p, s):
    return ImageFont.truetype(p, s)


def times():
    p = os.path.join(R, 'times.json')
    return json.load(open(p)) if os.path.exists(p) else {}


def sheet(path, title, subtitle, rows, W=2400, notes=()):
    """rows: list of dicts {kind: 'panels', items: [(png, caption)], h: panel height} | {kind: '390', items: [...]} |
    {kind: 'crops', items: [(png, box, caption)], size: px} | {kind: 'text', lines: [...]}"""
    blocks = []
    y = 0
    f1, f2, f3 = font(FB, 44), font(FM, 24), font(FM, 20)
    # header
    hdr = Image.new('RGB', (W, 130), BG)
    d = ImageDraw.Draw(hdr)
    d.text((40, 26), title, font=f1, fill=INK)
    d.text((40, 84), subtitle, font=f2, fill=DIM)
    blocks.append(hdr)
    for row in rows:
        k = row['kind']
        if k == 'panels':
            n = len(row['items'])
            gap = 16
            pw = (W - 80 - gap * (n - 1)) // n
            ph = int(pw * 9 / 16)
            im = Image.new('RGB', (W, ph + 70), BG)
            d = ImageDraw.Draw(im)
            for i, (png, cap) in enumerate(row['items']):
                x = 40 + i * (pw + gap)
                if png and os.path.exists(png):
                    im.paste(Image.open(png).convert('RGB').resize((pw, ph), Image.LANCZOS), (x, 0))
                d.text((x, ph + 10), cap, font=f3, fill=INK)
            if row.get('label'):
                pass
            blocks.append(im)
        elif k == '390':
            items = row['items']
            im = Image.new('RGB', (W, 219 + 90), BG)
            d = ImageDraw.Draw(im)
            d.text((40, 6), row.get('label', 'At phone size: each panel scaled to 390 px wide (true size, no upscaling)'), font=f2, fill=INK)
            x = 40
            for (png, cap) in items:
                if png and os.path.exists(png):
                    a = Image.open(png).convert('RGB')
                    a = a.resize((390, int(390 * a.size[1] / a.size[0])), Image.LANCZOS)
                    im.paste(a, (x, 44))
                d.text((x, 44 + 222), cap, font=f3, fill=DIM)
                x += 390 + 12
                if x + 390 > W:
                    break
            blocks.append(im)
        elif k == 'crops':
            s = row.get('size', 560)
            n = len(row['items'])
            im = Image.new('RGB', (W, s + 90), BG)
            d = ImageDraw.Draw(im)
            d.text((40, 6), row.get('label', 'Full-size crops (1:1 pixels of the 1920x1080 renders)'), font=f2, fill=INK)
            x = 40
            for (png, box, cap) in row['items']:
                if os.path.exists(png):
                    a = Image.open(png).convert('RGB').crop(box)
                    if a.size != (s, s):
                        a = a.resize((s, int(s * a.size[1] / a.size[0])), Image.NEAREST)
                    im.paste(a, (x, 44))
                d.text((x, 44 + s + 8), cap, font=f3, fill=DIM)
                x += s + 16
            blocks.append(im)
        elif k == 'text':
            lines = row['lines']
            im = Image.new('RGB', (W, 30 + 32 * len(lines)), BG)
            d = ImageDraw.Draw(im)
            for i, t in enumerate(lines):
                d.text((40, 12 + 32 * i), t, font=f3, fill=INK if i == 0 else DIM)
            blocks.append(im)
    H = sum(b.size[1] for b in blocks)
    out = Image.new('RGB', (W, H), BG)
    y = 0
    for b in blocks:
        out.paste(b, (0, y)); y += b.size[1]
    out.save(path, quality=90)
    return path
