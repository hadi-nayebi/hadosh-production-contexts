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
    x, y = xy[0] + dx, xy[1] + dy - th / 2
    x = min(max(x, 8), W - tw - 24); y = min(max(y, 8), H - th - 8)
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
    f = font(HAND, size); d = ImageDraw.Draw(im, 'RGBA'); d.text(xy, text, font=f, fill=col)

SPEC = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'overlay_spec_u05_v4.json')))
for pth in sorted(glob.glob(os.path.join(R, 'p*.png'))):
    n = int(os.path.basename(pth)[1:3]); im = Image.open(pth).convert('RGBA')
    pj = os.path.join(R, 'p%02d.proj.json' % n); P = json.load(open(pj)) if os.path.exists(pj) else {}
    sp = SPEC.get(str(n), {})
    for t in sp.get('tags', []):
        if t['key'] in P: tag(im, px(P[t['key']]), t.get('text', t['key']), t.get('size', 20), t.get('alpha', 1.0), t.get('dx', 10), t.get('dy', -14), t.get('glow', False))
    if sp.get('all_tags'):
        a = sp['all_tags']
        for k, v in P.items():
            if k.startswith('axis-') or k in ('far_origin', 'local_origin', 'average'): continue
            tag(im, px(v), k, a.get('size', 18), a.get('alpha', 1.0), a.get('dx', 10), a.get('dy', -12))
    for h in sp.get('hand', []):
        if 'key' in h and h['key'] in P:
            x, y = px(P[h['key']]); hand(im, (x + h.get('dx', 0), y + h.get('dy', 0)), h['text'], h.get('size', 30))
        elif 'xy' in h: hand(im, tuple(h['xy']), h['text'], h.get('size', 30), tuple(h.get('col', (236, 232, 218, 230))))
    im.convert('RGB').save(os.path.join(O, 'p%02d.jpg' % n), quality=93)
    print('overlay', n)
