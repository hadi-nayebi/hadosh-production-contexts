"""Unit 3 comic-collage storyboard pages (v2, Ravi 2026-12-12; copied from unit-02/collage_u02.py). Unit 1 collage standard (unit-01/collage.py:
mixed panel sizes per page, thin white gutters, number+time tag in a clear panel corner, balloons by lettering.place,
max 2, keep-outs respected). Unit 3 is one fixed tray camera per stretch, so every panel stays a full uncropped 16:9 frame
(no crop can cut a label off): per page one large key-moment panel + a column of two small panels, then a row of
three; the large panel alternates left/right page by page. 33 panels = 6+6+5+5+5+6."""
import os, sys
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'unit-01'))
import collage as C1

W, HH = 3508, 2480; MAR, GUT, TOP = 118, 26, 150; INK = (25, 25, 25); UW = W - 2 * MAR
B = round((2 * (UW - GUT) + GUT * 16 / 9) / 3); BH = round(B * 9 / 16); S = UW - GUT - B; SH = round(S * 9 / 16)
T3 = (UW - 2 * GUT) // 3; T3H = round(T3 * 9 / 16)
PAGES = [('B021-B023 · a second number, the galleon climbs', [1, 2, 3, 4, 5, 6], 3),
         ('B024-B026 · yacht and runabout find their places', [7, 8, '9a', 9, '10a', 10], 9),
         ('B027-B028 · arrows from the centre', [11, 12, 13, 14, 15], 12),
         ('B029-B031 · direction says more than one number', [16, 17, 18, 19, 20], 19),
         ('B032-B033 · same way, opposite ways, still boats', [21, 22, 23, 24, 25], 22),
         ('B034-B036 · speedboat vs houseboat, speed needs a direction', [26, 27, 28, 29, 30, 31], 29)]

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
            except SystemExit: C1.tag(im, n, fnt, keep, None, av); LOG.append(f'collage P{n}: short tag (number only, times on 2x2 page)')
            if p.get('audio_owed'):
                dd = ImageDraw.Draw(im); f = fnt(30 if w > 2000 else 24, True); t = ('NEW VISUAL (not yet in film) · audio owed (row 9221)' if p['beat'] == 'B035.1' else 'line LOCKED · audio owed (row 9221)')
                tw = dd.textlength(t, font=f)
                if w >= 2000:
                    dd.rounded_rectangle([w - tw - 50, h - 70, w - 14, h - 18], 10, fill=(255, 236, 200), outline=(190, 60, 30), width=4)
                    dd.text((w - tw - 32, h - 64), t, font=f, fill=(150, 40, 20))
            pg.paste(im, (x, y)); d.rectangle([x, y, x + w, y + h], outline=INK, width=6)
            if p.get('audio_owed') and w < 2000:   # v3: small panels carry the badge on the page under the panel, never over tags/labels (fresh check v3)
                f = fnt(34, True); tw = d.textlength(t, font=f)
                d.rounded_rectangle([x, y + h + 14, x + tw + 36, y + h + 70], 10, fill=(255, 236, 200), outline=(190, 60, 30), width=4)
                d.text((x + 18, y + h + 22), t, font=f, fill=(150, 40, 20))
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
