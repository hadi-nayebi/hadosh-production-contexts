"""Sheet composer for the environment team (PIL only). A sheet is a title, rows of captioned panels, and a block of
notes. Each row: dict(h=panel height px, items=[(image path or PIL image, caption, crop box or None)], label=str).
Saved as JPEG quality 90 at 2400 px wide."""
from PIL import Image, ImageDraw, ImageFont

FB = '/home/claude/q4/wt/assets/fonts/IBMPlexSans-SemiBold.ttf'
FM = '/home/claude/q4/wt/assets/fonts/IBMPlexSans-Medium.ttf'
BG, INK, DIM = (30, 29, 38), (238, 234, 228), (170, 166, 180)
W = 2400
PAD = 36


def font(p, s):
    return ImageFont.truetype(p, s)


def wrap(d, text, f, width):
    out = []
    for para in text.split('\n'):
        line = ''
        for w in para.split(' '):
            t = (line + ' ' + w).strip()
            if d.textlength(t, font=f) > width and line:
                out.append(line)
                line = w
            else:
                line = t
        out.append(line)
    return out


def sheet(path, title, subtitle, rows, notes=''):
    f1, f2, f3, f4 = font(FB, 44), font(FM, 24), font(FM, 21), font(FM, 21)
    tmp = Image.new('RGB', (W, 100))
    dd = ImageDraw.Draw(tmp)
    blocks = []
    y = 130
    for row in rows:
        items = row['items']
        n = len(items)
        gap = 18
        pw = (W - 2 * PAD - gap * (n - 1)) // n
        ims = []
        for (src, cap, crop) in items:
            im = Image.open(src).convert('RGB') if isinstance(src, str) else src.convert('RGB')
            if crop:
                im = im.crop(crop)
            if row.get('native'):
                ph_ = im.size[1]
            ims.append((im, cap))
        ph = row.get('h') or int(pw * ims[0][0].size[1] / ims[0][0].size[0])
        caplines = max(len(wrap(dd, c, f3, pw)) for _, c in ims) if any(c for _, c in ims) else 0
        lab_h = 40 if row.get('label') else 0
        blocks.append((y, row, ims, pw, ph, gap, lab_h))
        y += lab_h + ph + 10 + caplines * 27 + 26
    nl = wrap(dd, notes, f4, W - 2 * PAD) if notes else []
    H = y + len(nl) * 28 + 40
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((PAD, 26), title, font=f1, fill=INK)
    d.text((PAD, 84), subtitle, font=f2, fill=DIM)
    for (y0, row, ims, pw, ph, gap, lab_h) in blocks:
        if lab_h:
            d.text((PAD, y0 + 4), row['label'], font=f2, fill=INK)
        x = PAD
        for im, cap in ims:
            if row.get('native'):
                w_, h_ = im.size
                img.paste(im, (x, y0 + lab_h))
            else:
                s = min(pw / im.size[0], ph / im.size[1])
                im2 = im.resize((max(1, int(im.size[0] * s)), max(1, int(im.size[1] * s))), Image.LANCZOS)
                img.paste(im2, (x, y0 + lab_h))
            yy = y0 + lab_h + ph + 8
            for ln in wrap(d, cap, f3, pw):
                d.text((x, yy), ln, font=f3, fill=DIM)
                yy += 27
            x += pw + gap
    yy = blocks[-1][0] + blocks[-1][6] + blocks[-1][4] + 10 + 27 * 3 + 20 if blocks else 130
    yy = y + 4
    for ln in nl:
        d.text((PAD, yy), ln, font=f4, fill=INK if ln.startswith('*') else DIM)
        yy += 28
    img.save(path, quality=90)
    print('sheet', path, img.size)
    return path
