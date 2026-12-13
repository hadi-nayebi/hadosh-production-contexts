"""Unit 2 comic-collage storyboard pages (v2, Ravi 2026-12-12; v3: the only comic pages — 2x2 repeat removed, Unit 1 v9 layout). Unit 1 collage standard (unit-01/collage.py:
mixed panel sizes per page, thin white gutters, number+time tag in a clear panel corner, balloons by lettering.place,
max 2, keep-outs respected). Unit 2 is one overhead tray camera, so every panel stays a full uncropped 16:9 frame
(no crop can cut a label off): per page one large key-moment panel + a column of two small panels, then a row of
three; the large panel alternates left/right page by page. 26 panels = 5+5+5+5+6."""
import os, sys
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'unit-01'))
import collage as C1

W, HH = 3508, 2480; MAR, GUT, TOP = 118, 26, 150; INK = (25, 25, 25); UW = W - 2 * MAR
B = round((2 * (UW - GUT) + GUT * 16 / 9) / 3); BH = round(B * 9 / 16); S = UW - GUT - B; SH = round(S * 9 / 16)
T3 = (UW - 2 * GUT) // 3; T3H = round(T3 * 9 / 16)
PAGES = [('B009-B011 · one number per word', [1, 2, 3, 4, 5], 3),
         ('B012-B014 · what numbers alone say', [6, 7, 8, 9, 10], 8),
         ('B014-B016 · twice belongs to the numbers', [11, 12, 13, 14, 15], 13),
         ('B016-B018 · size order, the era question', [16, 17, 18, 19, 20], 19),
         ('B018-B021 · one aspect of meaning', [21, 22, 23, 24, 25, 26], 23)]

def layout(ns, big, k):
    rest = [n for n in ns if n != big]; left = k % 2 == 0
    bx = MAR if left else MAR + S + GUT; sx = MAR + B + GUT if left else MAR
    items = [(big, bx, TOP, B, BH), (rest[0], sx, TOP, S, SH), (rest[1], sx, TOP + SH + GUT, S, SH)]
    y2 = TOP + BH + GUT + 40
    row = rest[2:5]; cw = T3 if len(row) == 3 else (UW - GUT) // 2; chh = round(cw * 9 / 16)
    for j, n in enumerate(row): items.append((n, MAR + j * (cw + GUT), y2, cw, chh))
    return items

def pages(P, fr, newp, header, fnt, LOG, Lt):
    byn = {p['panel']: p for p in P}; out = []
    for k, (title, ns, big) in enumerate(PAGES):
        pg, d = newp(); header(d, f'collage {k + 1}/{len(PAGES)} · {title}')
        for (n, x, y, w, h) in layout(ns, big, k):
            p = byn[n]
            im, keep, bx = render(p, fr, w, h, Lt, LOG)
            av = [(a / w, b / h, c / w, e / h) for (a, b, c, e) in bx]
            try: C1.tag(im, n, fnt, keep, p, av)
            except SystemExit: short_tag(im, n, fnt, keep, p, av); LOG.append(f'collage P{n}: compact tag (v3: no 2x2 pages, so the full strip must be on the collage)')
            # v3: no 'audio owed' badge on the art (fresh_check_v3: extra label on a comic panel); audio owed lives in the
            # timeline page, the written description and page 1
            pg.paste(im, (x, y)); d.rectangle([x, y, x + w, y + h], outline=INK, width=6)
        out.append(pg)
    return out

def render(p, fr, w, h, Lt, LOG):
    im = Image.open(os.path.join(fr, p['img'])).convert('RGB').resize((w, h), Image.LANCZOS)
    global CUR; CUR = p
    keep = [tuple(k) for k in p['keepout']]
    sc = w / PW  # letter at the 2x2-page panel scale (same balloon layout as the storyboard pages), then scale
    for bnd in (p.get('band', 0.27), 0.30, 0.38, 0.46):
        try:
            log, boxes = place_scaled(im, p['balloons'], keep, bnd, sc, Lt); break
        except SystemExit:
            continue
    else:
        raise SystemExit(f"P{p['panel']}: no clear balloon spot in collage panel {w}x{h}")
    LOG.append(f"collage P{p['panel']} {w}x{h}: " + ' | '.join(log))
    return im, keep, boxes

def place_scaled(im, balloons, keep, band, sc, Lt):
    """lettering.place sizes balloons for a ~1600 px panel; for smaller collage panels letter at 1600 px scale on an
    upscaled copy, then scale back, so the letter size stays proportional to the panel (same look as the 2x2 pages)."""
    p = dict(CUR, balloons=balloons, keepout=keep)
    if abs(sc - 1) < 0.01: return place_any(im, p, band, 0.80)
    w, h = im.size; big = im.resize((round(w / sc), round(h / sc)), Image.LANCZOS)
    log, boxes = place_any(big, p, band, 0.80)
    im.paste(big.resize((w, h), Image.LANCZOS))
    return log, [tuple(round(v * sc) for v in b) for b in boxes]

def short_tag(im, n, fnt, keep, p, avoid):
    """compact full strip (number, beat, spoken a-b, frame) at smaller sizes when the Unit 1 strip finds no clear corner"""
    d = ImageDraw.Draw(im); iw, ih = im.size
    t = f"P{n} · {p['beat']} · spoken {p['t0']:.2f}–{p['t1']:.2f} s · frame {p['frame_t']:.2f} s"   # same wording as every other strip (recheck4)
    ks = [k for k in keep if not (k[0] <= 0 and k[2] >= 1)] + list(avoid)
    for sz in (24, 21, 18, 16):
        f = fnt(sz, True); tw = d.textlength(t, font=f); bh = sz + 12
        for (x, y) in [(10, ih - bh - 10), (iw - tw - 34, ih - bh - 10), (10, 10), (iw - tw - 34, 10)] + [(round((iw - tw - 24) * q), yy) for yy in (10, ih - bh - 10) for q in (0.5, 0.25, 0.75)]:
            fb = (x / iw, y / ih, (x + tw + 24) / iw, (y + bh) / ih)
            if not any(not (fb[2] <= k[0] or k[2] <= fb[0] or fb[3] <= k[1] or k[3] <= fb[1]) for k in ks):
                d.rounded_rectangle([x, y, x + tw + 24, y + bh], 8, fill=(255, 255, 255), outline=(25, 25, 25), width=3)
                d.text((x + 12, y + 5), t, font=f, fill=(25, 25, 25)); return True
    l1, l2 = f"P{n} · {p['beat']}", f"spoken {p['t0']:.2f}–{p['t1']:.2f} s · frame {p['frame_t']:.2f} s"   # two-line strip
    for sz in (24, 22, 19, 17):
        f = fnt(sz, True); tw = max(d.textlength(l1, font=f), d.textlength(l2, font=f)); bh = 2 * sz + 20
        for (x, y) in [(10, ih - bh - 10), (iw - tw - 34, ih - bh - 10), (10, 10), (iw - tw - 34, 10)] + [(round((iw - tw - 24) * q), yy) for yy in (10, ih - bh - 10) for q in (0.5, 0.25, 0.75)]:
            fb = (x / iw, y / ih, (x + tw + 24) / iw, (y + bh) / ih)
            if not any(not (fb[2] <= k[0] or k[2] <= fb[0] or fb[3] <= k[1] or k[3] <= fb[1]) for k in ks):
                d.rounded_rectangle([x, y, x + tw + 24, y + bh], 8, fill=(255, 255, 255), outline=(25, 25, 25), width=3)
                d.text((x + 12, y + 5), l1, font=f, fill=(25, 25, 25)); d.text((x + 12, y + 9 + sz), l2, font=f, fill=(25, 25, 25)); return True
    ls3 = [f"P{n} · {p['beat']}", f"spoken {p['t0']:.2f}–{p['t1']:.2f} s", f"frame {p['frame_t']:.2f} s"]   # three-line strip (small wide panels, recheck4)
    for sz in (20, 18, 16):
        f = fnt(sz, True); tw = max(d.textlength(l, font=f) for l in ls3); bh = 3 * (sz + 4) + 12
        for (x, y) in [(10, ih - bh - 10), (iw - tw - 34, ih - bh - 10), (10, 10), (iw - tw - 34, 10)]:
            fb = (x / iw, y / ih, (x + tw + 24) / iw, (y + bh) / ih)
            if not any(not (fb[2] <= k[0] or k[2] <= fb[0] or fb[3] <= k[1] or k[3] <= fb[1]) for k in ks):
                d.rounded_rectangle([x, y, x + tw + 24, y + bh], 8, fill=(255, 255, 255), outline=(25, 25, 25), width=3)
                for i, l in enumerate(ls3): d.text((x + 12, y + 6 + i * (sz + 4)), l, font=f, fill=(25, 25, 25))
                return True
    raise SystemExit(f"P{n}: no clear spot for compact strip")
