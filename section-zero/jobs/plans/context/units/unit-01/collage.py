"""Unit 1 comic-collage storyboard pages (v5). Standard comic page layouts on A4 landscape:
wide establishing panel, mixed panel widths per row, tall panel for the camera drop P13->P14 with P13 as an inset,
thin white gutters, one breakout arrow (camera drop) checked against balloons and key props.
Panels are crops of the 16:9 comic panels; keep-out boxes are transformed into each crop; balloons placed by
lettering.place (max 2, keep-outs, <=20% area). Every panel carries a small number tag for reading order."""
import os
from PIL import Image, ImageDraw

W, HH = 3508, 2480
MAR, GUT, TOP = 118, 26, 150
INK = (25, 25, 25)
TABLE = [0.0, 0.46, 1.0, 1.0]     # table props zone in room shots (no balloons there)

# page layouts: list of (panel, x, y, w, h, crop fx0, fy0, fx1, fy1); crop chosen so the panel aspect is kept
UW = W - 2 * MAR                       # 3272
def row(y, h, items):
    out, x = [], MAR
    for (p, w, fx0, fy0, fx1, fy1) in items:
        out.append((p, x, y, w, h, (fx0, fy0, fx1, fy1))); x += w + GUT
    return out

def crop_for(w, h, cx, fy0, fy1=None):
    """crop of a 16:9 frame with the panel's aspect, full height band fy0..fy1, centred at cx"""
    if fy1 is None: fy1 = 1.0
    hf = fy1 - fy0; wf = (w / h) * hf * 9 / 16
    if wf > 1: hf = 16 / 9 * h / w; wf = 1.0; fy1 = fy0 + hf
    x0 = min(max(cx - wf / 2, 0), 1 - wf)
    return (x0, fy0, x0 + wf, fy1)

def layouts():
    L = []
    hA = 1290; hB = round(((UW - GUT) / 2) * 9 / 16)
    a = [(1, MAR, TOP, UW, hA, crop_for(UW, hA, 0.5, 0.06, None))]
    a += row(TOP + hA + GUT, hB, [(2, (UW - GUT) // 2, *crop_for((UW - GUT) // 2, hB, 0.5, 0.0)), (3, (UW - GUT) // 2, *crop_for((UW - GUT) // 2, hB, 0.5, 0.0))])
    L.append(('storyboard 1/4 · B001-B002', a))
    h = 1080; wsm = round(h * 0.6 * 16 / 9); wbig = UW - GUT - wsm   # small panels crop x 0.40-1.00 (whole 3D words, CRT)
    b = row(TOP, h, [(4, wbig, *crop_for(wbig, h, 0.5, 0.0, 0.92)), (5, wsm, *crop_for(wsm, h, 0.70, 0.0))])
    b += row(TOP + h + GUT, h, [(6, wsm, *crop_for(wsm, h, 0.70, 0.0)), (7, wbig, *crop_for(wbig, h, 0.5, 0.0, 0.92))])
    L.append(('storyboard 2/4 · B003-B005', b))
    h1 = hB; h2 = 2440 - TOP - h1 - GUT
    c = row(TOP, h1, [(8, (UW - GUT) // 2, *crop_for((UW - GUT) // 2, h1, 0.5, 0.0)), (9, (UW - GUT) // 2, *crop_for((UW - GUT) // 2, h1, 0.5, 0.0))])
    c += [(10, MAR, TOP + h1 + GUT, UW, h2, crop_for(UW, h2, 0.5, 0.17, None))]
    L.append(('storyboard 3/4 · B006-B007', c))
    colw = (UW - GUT) // 2; hh = (2440 - TOP - GUT) // 2
    d = [(11, MAR, TOP, colw, hh, crop_for(colw, hh, 0.5, 0.0)),
         (12, MAR, TOP + hh + GUT, colw, hh, crop_for(colw, hh, 0.5, 0.0)),
         ('13-14', MAR + colw + GUT, TOP, colw, 2 * hh + GUT, None)]
    L.append(('storyboard 4/4 · B008-B009, camera drop', d))
    return L

def tx_keepouts(keep, crop, extra=()):
    fx0, fy0, fx1, fy1 = crop; out = []
    for k in list(keep) + list(extra):
        a = ((k[0] - fx0) / (fx1 - fx0), (k[1] - fy0) / (fy1 - fy0), (k[2] - fx0) / (fx1 - fx0), (k[3] - fy0) / (fy1 - fy0))
        if a[2] <= 0 or a[0] >= 1 or a[3] <= 0 or a[1] >= 1: continue
        out.append(tuple(min(max(v, 0), 1) for v in a))
    return out

def render(p, fr, w, h, crop, Lt, LOG, extra_keep=(TABLE,), start_y=0.035, band=0.30):
    im = Image.open(os.path.join(fr, f"p{p['panel']:02d}.jpg")).convert('RGB')
    iw, ih = im.size; fx0, fy0, fx1, fy1 = crop
    im = im.crop((round(fx0 * iw), round(fy0 * ih), round(fx1 * iw), round(fy1 * ih))).resize((w, h), Image.LANCZOS)
    keep = tx_keepouts(p['keepout'], crop, extra_keep)
    for bnd in (band, band + 0.08, band + 0.16):
        try:
            log, boxes = Lt.place(im, p.get('balloons', [p['text']]), keep, band=bnd, maxfrac=0.80, start_y=start_y); break
        except SystemExit:
            continue
    else:
        raise SystemExit(f"P{p['panel']}: no clear balloon spot in collage crop")
    LOG.append(f"collage P{p['panel']} {w}x{h} crop {tuple(round(v, 2) for v in crop)}: " + ' | '.join(log))
    return im, keep, boxes

def tag(im, n, fnt, keep, p=None, avoid=()):
    """panel strip (PANEL_SPEC 3) inside the panel corner: number, beat, spoken a-b s, frame t s"""
    d = ImageDraw.Draw(im); iw, ih = im.size
    t = str(n) if p is None else f"P{n} \u00b7 {p['beat']} \u00b7 spoken {p['t0']:.2f}\u2013{p['t1']:.2f} s \u00b7 frame {p['frame_t']:.2f} s"
    for sz in (30, 26, 22):
        f = fnt(sz, True); tw = d.textlength(t, font=f); bh = sz + 16
        for (x, y) in [(14, ih - bh - 14), (iw - tw - 44, ih - bh - 14), (14, 14), (iw - tw - 44, 14)] + [(round((iw - tw - 30) * f), yy) for yy in (14, ih - bh - 14, round(ih * 0.20), round(ih * 0.28)) for f in (0.5, 0.25, 0.75)] + [(14, round(ih * f)) for f in (0.3, 0.5, 0.7)]:
            if x < 0: continue
            fb = (x / iw, y / ih, (x + tw + 30) / iw, (y + bh) / ih)
            if not any(not (fb[2] <= k[0] or k[2] <= fb[0] or fb[3] <= k[1] or k[3] <= fb[1]) for k in [k for k in keep if not (k[0] <= 0 and k[2] >= 1)] + list(avoid)):
                d.rounded_rectangle([x, y, x + tw + 30, y + bh], 10, fill=(255, 255, 255), outline=INK, width=3)
                d.text((x + 15, y + 6), t, font=f, fill=INK); return True
    raise SystemExit(f"P{n}: no clear spot for panel strip")

def pages(P, fr, newp, header, fnt, LOG, Lt):
    byn = {p['panel']: p for p in P}; out = []
    for title, items in layouts():
        pg, d = newp(); header(d, title)
        for (n, x, y, w, h, crop) in items:
            if n == '13-14':
                tall_drop(pg, d, byn[13], byn[14], fr, x, y, w, h, Lt, LOG, fnt); continue
            p = byn[n]; im, keep, bx = render(p, fr, w, h, crop, Lt, LOG)
            tag(im, n, fnt, keep, p, [(a / w, b / h, c / w, e / h) for (a, b, c, e) in bx])
            if n == 7: inset_zoom(im, p, fr, keep, LOG)
            pg.paste(im, (x, y)); d.rectangle([x, y, x + w, y + h], outline=INK, width=6)
        out.append(pg)
    return out

def tall_drop(pg, d, p13, p14, fr, x, y, w, h, Lt, LOG, fnt):
    """tall camera-drop panel: P13 (wide room, before the drop) on top, P14 (on the tray, after the drop) at the
    bottom, joined inside ONE border by a band of vertical motion streaks; a white breakout arrow crosses the seam
    where it covers no balloon and no key prop."""
    hi = round(w * 9 / 16); band_h = h - 2 * hi
    im13, keep13, b13 = render(p13, fr, w, hi, (0, 0, 1, 1), Lt, LOG)
    im14, keep14, b14 = render(p14, fr, w, hi, (0, 0, 1, 1), Lt, LOG, extra_keep=([0.27, 0.40, 0.86, 1.0],))
    fb = lambda bx: [(a / w, b / hi, c / w, e / hi) for (a, b, c, e) in bx]
    tag(im13, 13, fnt, keep13, p13, fb(b13) + [(0.38, 0.6, 0.62, 1.0)]); tag(im14, 14, fnt, keep14, p14, fb(b14))
    tall = Image.new('RGB', (w, h))
    tall.paste(im13, (0, 0)); tall.paste(im14, (0, h - hi))
    # motion band: P14's top row and P13's bottom row stretched vertically = speed streaks of the camera drop
    top_row = im13.crop((0, hi - 2, w, hi)).resize((w, band_h // 2))
    bot_row = im14.crop((0, 0, w, 2)).resize((w, band_h - band_h // 2))
    tall.paste(top_row, (0, hi)); tall.paste(bot_row, (0, hi + band_h // 2))
    dd = ImageDraw.Draw(tall, 'RGBA')
    # arrow x: clear of every balloon and keep-out in both images, near the centre-left table front (empty wood)
    def clear(ax):
        for (bx0, by0, bx1, by1) in b13:
            if bx0 - 80 <= ax <= bx1 + 80 and by1 > hi - 260: return False
        for k in keep13:
            if k[0] * w - 80 <= ax <= k[2] * w + 80 and k[3] * hi > hi - 260 and k != (0.0, 0.46, 1.0, 1.0): return False
        for k in keep14:
            if k[0] * w - 80 <= ax <= k[2] * w + 80 and k[1] * hi < 260: return False
        for (bx0, by0, bx1, by1) in b14:
            if bx0 - 80 <= ax <= bx1 + 80: return False
        return True
    ax = next((round(w * f) for f in (0.5, 0.45, 0.55, 0.40, 0.60, 0.35, 0.92) if clear(round(w * f))), round(w * 0.5))
    y0a, y1a = round(hi * 0.88), h - hi - 6   # starts below P13 tray (tray ends ~0.82), tip stops at P14's top edge, above its balloon
    dd.line([ax, y0a, ax, y1a - 90], fill=(255, 255, 255, 240), width=46)
    dd.polygon([(ax - 80, y1a - 100), (ax + 80, y1a - 100), (ax, y1a)], fill=(255, 255, 255, 240), outline=INK + (255,), width=5)
    dd.line([ax - 23, y0a, ax - 23, y1a - 100], fill=INK + (255,), width=5); dd.line([ax + 23, y0a, ax + 23, y1a - 100], fill=INK + (255,), width=5)
    LOG.append(f"collage camera-drop tall panel {w}x{h}: P13 top, P14 bottom, motion band {band_h}px; breakout arrow x={ax} y {y0a}-{y1a}, clear of balloons and keep-outs")
    pg.paste(tall, (x, y)); d.rectangle([x, y, x + w, y + h], outline=INK, width=6)

def inset_zoom(im, p, fr, keep, LOG, region=(0.50, 0.55, 0.92, 0.97), at=(0.70, 0.035, 0.97)):
    """inset close-up of the card's forked route (same comic panel, zoomed), top-right over the back shelves;
    checked against balloons/keep-outs of the panel (only still background is covered)."""
    src = Image.open(os.path.join(fr, f"p{p['panel']:02d}.jpg")).convert('RGB'); a, b = src.size
    iw, ih = im.size; x0, y0 = round(at[0] * iw), round(at[1] * ih); w = round((at[2] - at[0]) * iw)
    rw, rh = (region[2] - region[0]) * a, (region[3] - region[1]) * b; h = round(w * rh / rw)
    fb = (x0 / iw, y0 / ih, (x0 + w) / iw, (y0 + h) / ih)
    hit = [k for k in keep if not (fb[2] <= k[0] or k[2] <= fb[0] or fb[3] <= k[1] or k[3] <= fb[1])]
    assert not hit, f'inset covers keep-out {hit}'
    z = src.crop((round(region[0] * a), round(region[1] * b), round(region[2] * a), round(region[3] * b))).resize((w, h), Image.LANCZOS)
    d = ImageDraw.Draw(im); d.rectangle([x0 - 10, y0 - 10, x0 + w + 10, y0 + h + 10], fill=(255, 255, 255))
    im.paste(z, (x0, y0)); d.rectangle([x0, y0, x0 + w, y0 + h], outline=INK, width=5)
    LOG.append(f"collage P{p['panel']} inset close-up of the card route, box {tuple(round(v, 2) for v in fb)}, keep-outs clear")
