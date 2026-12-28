"""Sheet composer (PIL): panels of our own renders with captions, swatches and notes, on a warm paper ground.
Used for the reference board, the model sheets and the colour script."""
import os
from PIL import Image, ImageDraw, ImageFont

LORA = '/home/claude/q4/wt/assets/fonts/Lora-SemiBold.ttf'
SANS = '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'
SANSB = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
PAPER = (236, 230, 220)
INK = (58, 46, 38)
MUTED = (110, 98, 90)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    words = text.split()
    lines, cur = [], ''
    for w in words:
        t = (cur+' '+w).strip()
        if draw.textlength(t, font=fnt) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def sheet(path, title, subtitle, panels, cols, panel_w, gap=28, margin=48, cap_size=21, title_size=46, extra_h=0, ground=PAPER):
    """panels: list of dict(img=path|PIL, caption=str, span=1, h=None)"""
    rows = []
    row, used = [], 0
    for p in panels:
        s = p.get('span', 1)
        if used + s > cols:
            rows.append(row); row, used = [], 0
        row.append(p); used += s
    if row:
        rows.append(row)
    tmp = Image.new('RGB', (10, 10))
    d = ImageDraw.Draw(tmp)
    fc = font(SANS, cap_size)
    # layout heights
    layout = []
    W = margin*2 + cols*panel_w + (cols-1)*gap
    fs = font(SANS, cap_size+2)
    sub_lines = wrap(d, subtitle, fs, W-2*margin) if subtitle else []
    y = margin + title_size + 16 + len(sub_lines)*(cap_size+8) + 20
    for row in rows:
        x = margin
        rh = 0
        items = []
        for p in row:
            s = p.get('span', 1)
            w = s*panel_w + (s-1)*gap
            im = p['img'] if isinstance(p['img'], Image.Image) else Image.open(p['img']).convert('RGB')
            h = p.get('h') or int(im.height*w/im.width)
            im = im.resize((w, h), Image.LANCZOS)
            lines = wrap(d, p.get('caption', ''), fc, w)
            ch = len(lines)*(cap_size+6)+10
            items.append((x, im, lines, w, h))
            rh = max(rh, h+ch)
            x += w+gap
        layout.append((y, items))
        y += rh + gap
    H = y + margin + extra_h
    out = Image.new('RGB', (W, H), ground)
    dr = ImageDraw.Draw(out)
    dr.text((margin, margin), title, font=font(LORA, title_size), fill=INK)
    for k, ln in enumerate(sub_lines):
        dr.text((margin, margin+title_size+14+k*(cap_size+8)), ln, font=fs, fill=MUTED)
    for (yy, items) in layout:
        for (x, im, lines, w, h) in items:
            out.paste(im, (x, yy))
            ty = yy+h+8
            for ln in lines:
                dr.text((x, ty), ln, font=fc, fill=INK)
                ty += cap_size+6
    out.save(path, quality=90)
    return out, H-margin-extra_h


def swatches(entries, w=1800, sw=150, sh=90, cols=10, size=18, ground=PAPER, title=None):
    """entries: [(name, hex, note)]"""
    rows = (len(entries)+cols-1)//cols
    th = 40 if title else 0
    H = th + rows*(sh+62) + 10
    im = Image.new('RGB', (w, H), ground)
    d = ImageDraw.Draw(im)
    f = font(SANS, size); fb = font(SANSB, size)
    if title:
        d.text((0, 4), title, font=font(LORA, 26), fill=INK)
    gap = (w - cols*sw)//max(cols-1, 1)
    for i, (n, hx, note) in enumerate(entries):
        r, c = divmod(i, cols)
        x, y = c*(sw+gap), th + r*(sh+62)
        rgb = tuple(int(hx[k:k+2], 16) for k in (1, 3, 5))
        d.rounded_rectangle((x, y, x+sw, y+sh), radius=10, fill=rgb)
        d.text((x, y+sh+4), n, font=fb, fill=INK)
        d.text((x, y+sh+4+size+3), hx + ('  '+note if note else ''), font=f, fill=MUTED)
    return im
