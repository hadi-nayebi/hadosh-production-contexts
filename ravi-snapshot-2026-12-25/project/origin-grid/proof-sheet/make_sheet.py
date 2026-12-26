#!/usr/bin/env python3
"""Large-print proof sheet for Hadi: grid fade before/after. No markers drawn on frames.
Usage: python3 make_sheet.py  -> writes PNG + PDF into goal files/."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender/origin-grid')
OUT = os.path.expanduser('~/workspace/goals/section-zero-blender-film/files')
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
W = 1800          # page width
M = 50            # margin
BG = (250, 247, 240); INK = (30, 25, 20); MUTED = (95, 88, 80); RULE = (200, 190, 175)

def font(sz, b=False):
    return ImageFont.truetype(FB if b else F, sz)

def wrap(d, text, f, width):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def load(p, w):
    im = Image.open(p).convert('RGB')
    h = round(im.height * w / im.width)
    return im.resize((w, h), Image.LANCZOS)

# sections: list of dicts {title, rows:[{kind:'pair', before, after, caption} | {kind:'single', img, caption}]}
cfg = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'proof-sheet', 'sheet.json')))

blocks = []   # list of (height, draw_fn)
scratch = Image.new('RGB', (10, 10)); sd = ImageDraw.Draw(scratch)

def text_block(text, sz, b=False, color=INK, gap=10):
    f = font(sz, b); lines = wrap(sd, text, f, W - 2 * M)
    lh = int(sz * 1.3); h = lh * len(lines) + gap
    def draw(page, y):
        d = ImageDraw.Draw(page)
        for i, l in enumerate(lines):
            d.text((M, y + i * lh), l, font=f, fill=color)
    return h, draw

def img_row(ims, labels):
    gap = 24; n = len(ims); w = (W - 2 * M - gap * (n - 1)) // n
    tiles = [load(p, w) for p in ims]
    lh = 46; h = lh + max(t.height for t in tiles) + 14
    def draw(page, y):
        d = ImageDraw.Draw(page)
        for i, (t, lab) in enumerate(zip(tiles, labels)):
            x = M + i * (w + gap)
            d.text((x, y), lab, font=font(34, True), fill=INK)
            page.paste(t, (x, y + lh))
    return h, draw

def rule():
    def draw(page, y):
        ImageDraw.Draw(page).line((M, y + 15, W - M, y + 15), fill=RULE, width=4)
    return 40, draw

blocks.append(text_block(cfg['title'], 60, True, gap=16))
for l in cfg.get('intro', []):
    blocks.append(text_block(l, 36, color=INK, gap=8))
blocks.append(rule())
for sec in cfg['sections']:
    blocks.append(text_block(sec['title'], 48, True, gap=12))
    for r in sec['rows']:
        if r['kind'] == 'pair':
            blocks.append(img_row([r['before'], r['after']], [r.get('lb', 'Before'), r.get('la', 'After')]))
        else:
            blocks.append(img_row([r['img']], [r.get('label', '')]))
        blocks.append(text_block(r['caption'], 36, color=MUTED, gap=30))
    blocks.append(rule())
for l in cfg.get('decisions', []):
    blocks.append(text_block(l, 36, b=False, gap=12))

H = sum(h for h, _ in blocks) + 2 * M
page = Image.new('RGB', (W, H), BG)
y = M; cuts = [0]
PH = 2546
for h, dr in blocks:
    if y + h - cuts[-1] > PH and y > cuts[-1] + 200:
        cuts.append(y - 10)
    dr(page, y); y += h
cuts.append(H)
name = cfg['out']
page.save(os.path.join(OUT, name + '.png'), optimize=True)
pages = [page.crop((0, a, W, b)) for a, b in zip(cuts, cuts[1:])]
pages[0].save(os.path.join(OUT, name + '.pdf'), save_all=True, append_images=pages[1:], resolution=150)
print(os.path.join(OUT, name + '.png'), page.size, len(pages), 'pdf pages')
