"""Balloon lettering for unit PDFs (plans/context/units/LETTERING_STANDARD.md).
Noema's handwritten dyslexia-friendly method (her build_pdf.py + dyslexic-typography-spec.md), toned down
per Hadi 2026-12-12 13:49. Markup: **keyword** (Kalam Bold, ~1.15x), ~function word~ (Patrick Hand ~0.92x,
never italic), plain = Patrick Hand. Sentence case, left-ragged, cream cloud, brown-black ink.
All randomness is seeded from the balloon text, so a rebuild draws the same letters.
"""
import os, re, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
HANDS = {'main': 'PatrickHand-Regular.ttf', 'key': 'Kalam-Bold.ttf', 'alt': 'Kalam-Regular.ttf'}
INK = (38, 28, 20)                 # dark brown-black
CREAM = (255, 248, 231); CLOUD_A = 235   # 0.92 alpha (Noema v2: >=0.90)
B_MAIN = 50                        # px at 300 dpi = 12 pt
PT10 = 42                          # 10 pt at 300 dpi = 41.7 px
KEY_X, FUNC_X = 1.15, 0.92
LINE_H, TRACK, WORD_GAP = 1.45, 0.04, 0.40
ROT_MAX, BASE_J, SIZE_J, SWITCH_MAX = 1.5, 0.02, 0.03, 0.10
_c = {}
def font(hand, size):
    k = (hand, int(round(size)))
    if k not in _c: _c[k] = ImageFont.truetype(os.path.join(FONTS, HANDS[hand]), k[1])
    return _c[k]

def tokens(text):
    out = []
    for raw in text.split():
        m = re.match(r'^(\W*)\*\*(.+?)\*\*(\W*)$', raw) or None
        if raw.startswith('**') or (m and '**' in raw):
            out.append((raw.replace('**', ''), 'key'))
        elif '~' in raw: out.append((raw.replace('~', ''), 'func'))
        else: out.append((raw, 'main'))
    return out

def size_of(cls, B=B_MAIN):
    if cls == 'key': return B * KEY_X
    if cls == 'func': return max(B * FUNC_X, B * 0.9, PT10)
    return B

def layout(text, maxw, B=B_MAIN):
    toks = tokens(text); r = random.Random('lay-' + text)
    words = []
    for w, cls in toks:
        s = size_of(cls, B); f = font('key' if cls == 'key' else 'main', s)
        words.append(dict(w=w, cls=cls, s=s, width=sum(f.getlength(ch) + TRACK * s for ch in w)))
    lines, cur, cw = [], [], 0
    for wd in words:
        gap = WORD_GAP * B if cur else 0
        if cur and cw + gap + wd['width'] > maxw: lines.append((cur, cw)); cur, cw, gap = [], 0, 0
        cur.append(dict(wd, gap=gap)); cw += gap + wd['width']
    if cur: lines.append((cur, cw))
    padx, pady = int(0.9 * B), int(0.55 * B)
    w = int(max(c for _, c in lines) + 2 * padx); h = int(len(lines) * LINE_H * B + 2 * pady)
    return dict(lines=lines, w=w, h=h, padx=padx, pady=pady, B=B, text=text,
                keywords=sum(1 for x in words if x['cls'] == 'key'), nwords=len(words),
                min_size=min(x['s'] for x in words))

def _cloud_mask(size, w, h, x, y):
    m = Image.new('L', size, 0); d = ImageDraw.Draw(m); r = 30
    nx = max(1, int((w - 2 * r) / (r * 1.6))); ny = max(1, int((h - 2 * r) / (r * 1.6)))
    for i in range(nx + 1):
        cx = x + r + i * (w - 2 * r) / nx
        for cy in (y + r * 0.7, y + h - r * 0.7): d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    for j in range(ny + 1):
        cy = y + r + j * (h - 2 * r) / ny
        for cx in (x + r * 0.7, x + w - r * 0.7): d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    d.rounded_rectangle([x + 10, y + 10, x + w - 10, y + h - 10], radius=34, fill=255)
    return m

def _glyph(img, ch, hand, size, x, base, rot):
    f = font(hand, size); asc, desc = f.getmetrics(); pad = 10
    tw = int(f.getlength(ch)) + 2 * pad + 4
    tile = Image.new('RGBA', (tw, asc + desc + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(tile).text((pad, pad), ch, font=f, fill=INK + (255,))
    if abs(rot) > 0.05: tile = tile.rotate(rot, expand=True, resample=Image.BICUBIC)
    ox = int(x - pad - (tile.width - tw) / 2); oy = int(base - asc - pad - (tile.height - (asc + desc + 2 * pad)) / 2)
    img.alpha_composite(tile, (ox, oy))

def draw(img, L, x, y):
    """draw laid-out balloon L with top-left (x,y) onto RGBA/RGB image in place; returns stats"""
    rgba = img.convert('RGBA') if img.mode != 'RGBA' else img
    mask = _cloud_mask(rgba.size, L['w'], L['h'], x, y)
    rgba.paste(Image.new('RGBA', rgba.size, CREAM + (255,)), (0, 0), mask.point(lambda a: a * CLOUD_A // 255))
    ring = ImageChops.subtract(mask.filter(ImageFilter.MaxFilter(9)), mask)
    rgba.paste(Image.new('RGBA', rgba.size, INK + (255,)), (0, 0), ring)
    B = L['B']; r = random.Random('ink-' + L['text']); nlet = sum(len(wd['w']) for ln, _ in L['lines'] for wd in ln)
    switches, maxsw, seen = 0, int(SWITCH_MAX * nlet), set()
    base = y + L['pady'] + B * 1.05
    for ln, _ in L['lines']:
        gx = x + L['padx']
        for wd in ln:
            gx += wd['gap']
            for ch in wd['w']:
                hand = 'key' if wd['cls'] == 'key' else 'main'
                if hand == 'main' and ch.isalpha() and ch.lower() in seen and switches < maxsw and r.random() < 0.08:
                    hand = 'alt'; switches += 1
                seen.add(ch.lower())
                s = wd['s'] * r.uniform(1 - SIZE_J, 1 + SIZE_J)
                if wd['cls'] == 'func': s = max(s, B * 0.9, PT10)
                _glyph(rgba, ch, hand, s, gx, base + r.uniform(-BASE_J, BASE_J) * wd['s'], r.uniform(-ROT_MAX, ROT_MAX))
                gx += font(hand, s).getlength(ch) + TRACK * wd['s']
        base += LINE_H * B
    if rgba is not img: img.paste(rgba.convert(img.mode))
    return dict(switches=switches, letters=nlet)

def overlap(a, b): return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])

def place(img, balloons, keepout, band=0.27, maxfrac=0.74, area_max=0.20, start_y=0.035):
    """place up to 2 balloons (reading order left->right, second may step down) inside the still top band,
    never over a keep-out box (panel fractions) nor each other; returns log list. Raises if impossible."""
    assert len(balloons) <= 2
    iw, ih = img.size; placed, log = [], []
    for bi, text in enumerate(balloons):
        ok = False
        for B in (B_MAIN, 48, 46):
            for mw in (0.62, 0.70, 0.78, 0.52, 0.44, 0.36):
                L = layout(text, mw * iw, B)
                if L['w'] > maxfrac * iw or (L['h'] + start_y * ih) > band * ih * (1.0 if bi == 0 else 1.25): continue
                ys = [int(start_y * ih)] + ([int(start_y * ih + 0.05 * ih)] if bi else [])
                xs = [int(f * iw) for f in [0.03 + 0.015 * k for k in range(64)] if f * iw + L['w'] <= 0.97 * iw]
                if bi and placed: xs = [x for x in xs if x >= placed[-1][0]] + [x for x in xs if x < placed[-1][0]]
                for yy in ys:
                    for xx in xs:
                        fb = (xx / iw, yy / ih, (xx + L['w']) / iw, (yy + L['h']) / ih)
                        if any(overlap(fb, k) for k in keepout): continue
                        if any(overlap((xx - 12, yy - 12, xx + L['w'] + 12, yy + L['h'] + 12), p[2]) for p in placed): continue
                        placed.append((xx, yy, (xx, yy, xx + L['w'], yy + L['h']), L)); ok = True; break
                    if ok: break
                if ok: break
            if ok: break
        if not ok: raise SystemExit(f'no clear balloon spot for: {text}')
    area = sum(p[3]['w'] * p[3]['h'] for p in placed) / (iw * ih)
    assert area <= area_max, f'balloon area {area:.0%} > {area_max:.0%}'
    for xx, yy, box, L in placed:
        st = draw(img, L, xx, yy)
        log.append(f"B {L['B']}px, min {L['min_size']:.0f}px, keywords {L['keywords']}, words {L['nwords']}, "
                   f"box {tuple(round(v / s, 2) for v, s in zip(box, (iw, ih, iw, ih)))}, hand-switch {st['switches']}/{st['letters']}")
    log.append(f'area {area:.0%}, keep-outs clear')
    return log, [p[2] for p in placed]
