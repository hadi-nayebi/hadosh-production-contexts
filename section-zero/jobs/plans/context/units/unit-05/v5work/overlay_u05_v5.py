"""Unit 5 v5 overlays (copy of v4): word tags / axis labels / boatness tag composited onto the Blender renders at the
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

OBST = []   # tip / head pixel boxes of the current panel (tags must not cover any arrowhead)
def hit(b, boxes): return any(b[0] < q[2] and q[0] < b[2] and b[1] < q[3] and q[1] < b[3] for q in boxes)

def tag(im, xy, text, size=22, alpha=1.0, dx=10, dy=-14, glow=False, back=None, pin=None):
    """v6 fix: the tag sits just past ITS OWN arrowhead, along the arrow's screen direction (back = projected point
    behind the head), never on another head; if it has to move, a thin leader line ties it to its tip."""
    f = font(SANS, size); d = ImageDraw.Draw(im, 'RGBA')
    tw = d.textlength(text, font=f); th = size * 1.25; bw, bh = tw + 16, th + 2
    import math
    if back is not None:
        ux, uy = xy[0] - back[0], xy[1] - back[1]; n = math.hypot(ux, uy) or 1; ux, uy = ux / n, uy / n
    else: ux, uy = 0.7, -0.7
    base = math.atan2(uy, ux); best = None
    if pin is not None: best = (xy[0] + pin[0], xy[1] + pin[1], 99)   # v5: fixed spot (fresh v9 P25: auto leaders crossed)
    for dist in (() if best else (14, 26, 42, 62, 86)):
        for da in (0, 0.35, -0.35, 0.7, -0.7, 1.1, -1.1, 1.6, -1.6, 2.2, -2.2, 3.14):
            ang = base + da; cx, cy = xy[0] + math.cos(ang) * (dist + bw / 2), xy[1] + math.sin(ang) * (dist + bh / 2)
            x, y = cx - bw / 2, cy - bh / 2
            if x < 8 or y < 8 or x + bw > W - 8 or y + bh > H - 8: continue
            bb = (x - 3, y - 3, x + bw + 3, y + bh + 3)
            if not hit(bb, PLACED) and not hit(bb, OBST): best = (x, y, dist); break
        if best: break
    if best is None:
        x, y = min(max(xy[0] + dx, 8), W - bw - 8), min(max(xy[1] + dy - th / 2, 8), H - bh - 8); dist = 0
    else: x, y, dist = best
    PLACED.append((x - 3, y - 3, x + bw + 3, y + bh + 3))
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
    a = int(255 * alpha)
    if glow:
        g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.rounded_rectangle([x - 14, y - 10, x + tw + 30, y + th + 10], 10, fill=(255, 236, 170, 120))
        layer = Image.alpha_composite(layer, g.filter(ImageFilter.GaussianBlur(10))); ld = ImageDraw.Draw(layer)
    if dist >= 26:   # leader line from the tag edge to its own tip
        cx, cy = x + bw / 2, y + bh / 2; ex = min(max(xy[0], x), x + bw); ey = min(max(xy[1], y), y + bh)
        ld.line([(ex, ey), (xy[0], xy[1])], fill=(242, 236, 214, int(a * 0.8)), width=2)
    ld.rounded_rectangle([x, y, x + bw, y + bh], 5, fill=(242, 236, 214, a), outline=(120, 110, 80, a), width=1)
    ld.text((x + 8, y + 1), text, font=f, fill=(48, 44, 36, a))
    im.alpha_composite(layer); return (x, y, x + bw, y + bh)

def hand(im, xy, text, size=30, col=(236, 232, 218, 230)):
    f = font(HAND, size); d = ImageDraw.Draw(im, 'RGBA'); tw = d.textlength(text, font=f)
    x = min(max(xy[0], 8), W - tw - 10); y = min(max(xy[1], 8), H - size * 1.4 - 8)
    for ox, oy in [(0, 0), (0, -size * 1.3), (0, size * 1.3), (0, -2.6 * size), (0, 2.6 * size), (-tw / 2, -1.3 * size), (tw / 2, -1.3 * size),
                   (-tw / 2, 1.3 * size), (tw / 2, 1.3 * size), (0, -4 * size), (0, 4 * size), (-tw, 0), (tw * 0.6, 0)]:
        xx = min(max(x + ox, 8), W - tw - 10); yy = min(max(y + oy, 8), H - size * 1.4 - 8)
        b = (xx - 3, yy - 3, xx + tw + 3, yy + size * 1.35)
        if not hit(b, PLACED) and not hit(b, OBST): x, y = xx, yy; break
    PLACED.append((x - 3, y - 3, x + tw + 3, y + size * 1.35)); d.text((x, y), text, font=f, fill=col)

PLACED = []
SPEC = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'overlay_spec_u05_v5.json')))
ONLY = set(sys.argv[3].split(',')) if len(sys.argv) > 3 else None
for pth in sorted(glob.glob(os.path.join(R, 'p*.png'))):
    n = int(os.path.basename(pth)[1:3])
    if ONLY and str(n) not in ONLY: continue
    im = Image.open(pth).convert('RGBA')
    pj = os.path.join(R, 'p%02d.proj.json' % n); P = json.load(open(pj)) if os.path.exists(pj) else {}
    sp = SPEC.get(str(n), {}); PLACED.clear(); OBST.clear()
    for k, v in P.items():   # every arrowhead (tip + head base) is an obstacle
        if k.startswith('axis-') or k in ('far_origin',): continue
        x, y = px(v); r = 11 if '@b' in k else 13
        OBST.append((x - r, y - r, x + r, y + r))
        if not k.endswith('@b') and k + '@b' in P:   # the head segment between base and tip
            bx, by = px(P[k + '@b']); mx, my = (x + bx) / 2, (y + by) / 2; OBST.append((mx - 9, my - 9, mx + 9, my + 9))
    for h in sp.get('hand', []):   # axis labels first: they belong right at their own axis head, tags make room
        if h.get('first') and h.get('key') in P:
            x, y = px(P[h['key']]); hand(im, (x + h.get('dx', 0), y + h.get('dy', 0)), h['text'], h.get('size', 30))
            if h.get('leader'):   # thin leader from the label to its own axis head
                b = PLACED[-1]; ex = min(max(x, b[0]), b[2]); ey = min(max(y, b[1]), b[3])
                ImageDraw.Draw(im, 'RGBA').line([(ex, ey), (x, y)], fill=(236, 232, 218, 200), width=2)
    for t in sp.get('tags', []):
        if t['key'] in P:
            bk = P.get(t['key'] + '@b'); tag(im, px(P[t['key']]), t.get('text', t['key']), t.get('size', 20), t.get('alpha', 1.0), t.get('dx', 10), t.get('dy', -14), t.get('glow', False), px(bk) if bk else None)
    if sp.get('all_tags'):
        a = sp['all_tags']
        for k, v in sorted(P.items(), key=lambda kv: kv[0] not in a.get('pins', {})):
            if k.startswith('axis-') or k.endswith('@b') or k in ('far_origin', 'local_origin', 'average'): continue
            bk = P.get(k + '@b'); tag(im, px(v), k, a.get('size', 18), a.get('alpha', 1.0), a.get('dx', 10), a.get('dy', -12), False, px(bk) if bk else None, a.get('pins', {}).get(k))
    for h in sp.get('hand', []):
        if h.get('first'): continue
        if 'key' in h and h['key'] in P:
            x, y = px(P[h['key']]); hand(im, (x + h.get('dx', 0), y + h.get('dy', 0)), h['text'], h.get('size', 30))
        elif 'xy' in h: hand(im, tuple(h['xy']), h['text'], h.get('size', 30), tuple(h.get('col', (236, 232, 218, 230))))
    im.convert('RGB').save(os.path.join(O, 'p%02d.jpg' % n), quality=93)
    print('overlay', n)
