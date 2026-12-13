"""Unit 5 v4 overlays: word tags / axis labels / boatness tag composited onto the Blender renders at the
projected 3D tip positions (p##.proj.json written by scene_u05_v4.py). Tags copy the B033 photograph's tag look
(cream card, dark sans text) so the viewer recognises the same words; axis labels are handwritten like the tray.
usage: overlay_u05_v4.py <render_dir> <out_dir>"""
import json, os, sys, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R, O = sys.argv[1], sys.argv[2]; os.makedirs(O, exist_ok=True)
def font(cands, size):
    for c in cands:
        if os.path.exists(c): return ImageFont.truetype(c, size)
    return ImageFont.load_default()
SANS = ['/usr/share/fonts/truetype/noto/NotoSans-Medium.ttf', '/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']
HAND = ['/home/hatch/workspace/section-zero/polish/plans/context/units/unit-01/fonts/Kalam-Regular.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf']
W, H = 1280, 720
def px(p): return (p[0] * W, (1 - p[1]) * H)

def tag(im, xy, text, size=22, alpha=1.0, dx=10, dy=-14, glow=False):
    f = font(SANS, size); d = ImageDraw.Draw(im, 'RGBA')
    tw = d.textlength(text, font=f); th = size * 1.25
    best = None
    for ox, oy in [(dx, dy), (dx, -dy), (-tw - 26, dy), (-tw - 26, -dy), (dx, dy - th - 4), (dx, -dy + th + 4), (-tw / 2, -th - 14), (-tw / 2, th + 6),
                   (dx, dy - 2 * th), (dx, -dy + 2 * th), (-tw - 26, dy - th - 4), (-tw - 26, -dy + th + 4)]:
        x, y = xy[0] + ox, xy[1] + oy - th / 2
        x = min(max(x, 8), W - tw - 24); y = min(max(y, 8), H - th - 8)
        b = (x - 3, y - 3, x + tw + 19, y + th + 5)
        if not any(b[0] < q[2] and q[0] < b[2] and b[1] < q[3] and q[1] < b[3] for q in PLACED): best = (x, y); break
    if best is None: x, y = xy[0] + dx, xy[1] + dy - th / 2; x = min(max(x, 8), W - tw - 24); y = min(max(y, 8), H - th - 8)
    else: x, y = best
    PLACED.append((x - 3, y - 3, x + tw + 19, y + th + 5))
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
    a = int(255 * alpha)
    if glow:
        g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.rounded_rectangle([x - 14, y - 10, x + tw + 30, y + th + 10], 10, fill=(255, 236, 170, 120))
        layer = Image.alpha_composite(layer, g.filter(ImageFilter.GaussianBlur(10))); ld = ImageDraw.Draw(layer)
    ld.rounded_rectangle([x, y, x + tw + 16, y + th + 2], 5, fill=(242, 236, 214, a), outline=(120, 110, 80, a), width=1)
    ld.text((x + 8, y + 1), text, font=f, fill=(48, 44, 36, a))
    im.alpha_composite(layer); return (x, y, x + tw + 16, y + th + 2)

def hand(im, xy, text, size=30, col=(236, 232, 218, 230)):
    f = font(HAND, size); d = ImageDraw.Draw(im, 'RGBA'); tw = d.textlength(text, font=f)
    x = min(max(xy[0], 8), W - tw - 10); y = min(max(xy[1], 8), H - size * 1.4 - 8)
    for oy in (0, -size * 1.3, size * 1.3, -2.6 * size, 2.6 * size):
        b = (x - 3, y + oy - 3, x + tw + 3, y + oy + size * 1.35)
        if not any(b[0] < q[2] and q[0] < b[2] and b[1] < q[3] and q[1] < b[3] for q in PLACED): y += oy; break
    PLACED.append((x - 3, y - 3, x + tw + 3, y + size * 1.35)); d.text((x, y), text, font=f, fill=col)

PLACED = []
SPEC = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'overlay_spec_u05_v4.json')))
for pth in sorted(glob.glob(os.path.join(R, 'p*.png'))):
    n = int(os.path.basename(pth)[1:3]); im = Image.open(pth).convert('RGBA')
    pj = os.path.join(R, 'p%02d.proj.json' % n); P = json.load(open(pj)) if os.path.exists(pj) else {}
    sp = SPEC.get(str(n), {}); PLACED.clear()
    for h in sp.get('hand', []):
        if 'key' in h and h['key'] in P:
            x, y = px(P[h['key']]); hand(im, (x + h.get('dx', 0), y + h.get('dy', 0)), h['text'], h.get('size', 30))
        elif 'xy' in h: hand(im, tuple(h['xy']), h['text'], h.get('size', 30), tuple(h.get('col', (236, 232, 218, 230))))
    for t in sp.get('tags', []):
        if t['key'] in P: tag(im, px(P[t['key']]), t.get('text', t['key']), t.get('size', 20), t.get('alpha', 1.0), t.get('dx', 10), t.get('dy', -14), t.get('glow', False))
    if sp.get('all_tags'):
        a = sp['all_tags']
        for k, v in P.items():
            if k.startswith('axis-') or k in ('far_origin', 'local_origin', 'average'): continue
            tag(im, px(v), k, a.get('size', 18), a.get('alpha', 1.0), a.get('dx', 10), a.get('dy', -12))
    im.convert('RGB').save(os.path.join(O, 'p%02d.jpg' % n), quality=93)
    print('overlay', n)
