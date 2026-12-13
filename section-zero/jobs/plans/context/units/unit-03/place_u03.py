"""Unit 3 balloon placer: same rules as unit-01/lettering.place (max 2 balloons, never over a keep-out box,
never over each other, reading order right-of/below, total area <= 20%, main size >= 46 px so function words stay
>= 42 px = 10 pt per LETTERING_STANDARD.md), but it searches every row of the still region down to `band`, and
backtracks over the first balloon's width/position so the second balloon can fit beside or under it. Lettering,
font and drawing are unchanged (Lt.layout / Lt.draw)."""
import lettering as Lt

def _cands(text, iw, ih, keepout, band, maxfrac, start_y, B):
    out = []
    for mw in (0.30, 0.36, 0.44, 0.52, 0.62, 0.70, 0.78):
        L = Lt.layout(text, mw * iw, B)
        if L['w'] > maxfrac * iw: continue
        for k in range(60):
            yy = int((start_y + 0.015 * k) * ih)
            if yy + L['h'] > band * ih: break
            for j in range(64):
                xx = int((0.03 + 0.015 * j) * iw)
                if xx + L['w'] > 0.97 * iw: break
                fb = (xx / iw, yy / ih, (xx + L['w']) / iw, (yy + L['h']) / ih)
                if any(Lt.overlap(fb, kk) for kk in keepout): continue
                out.append((xx, yy, (xx, yy, xx + L['w'], yy + L['h']), L))
    return out

def place(img, balloons, keepout, band=0.27, maxfrac=0.74, area_max=0.20, start_y=0.035):
    assert len(balloons) <= 2
    iw, ih = img.size
    best = None
    for B in (Lt.B_MAIN, 48, 46):
        c1 = _cands(balloons[0], iw, ih, keepout, band, maxfrac, start_y, B)
        c1.sort(key=lambda c: (c[1], c[0], -c[3]['w']))          # top-left first
        if len(balloons) == 1:
            for c in c1:
                if c[3]['w'] * c[3]['h'] / (iw * ih) <= area_max: best = [c]; break
        else:
            c2 = _cands(balloons[1], iw, ih, keepout, band, maxfrac, start_y, B)
            c2.sort(key=lambda c: (c[1], c[0]))
            for a in c1[:400]:
                ax0, ay0, ax1, ay1 = a[2]
                for b in c2:
                    x, y = b[0], b[1]
                    if not (x >= ax1 + 12 or y >= ay1 + 12): continue
                    if Lt.overlap((x - 12, y - 12, b[2][2] + 12, b[2][3] + 12), a[2]): continue
                    if (a[3]['w'] * a[3]['h'] + b[3]['w'] * b[3]['h']) / (iw * ih) > area_max: continue
                    best = [a, b]; break
                if best: break
        if best: break
    if not best: raise SystemExit(f'no clear balloon spot for: {balloons}')
    log = []
    for xx, yy, box, L in best:
        Lt.draw(img, L, xx, yy); log.append(f'({xx / iw:.2f},{yy / ih:.2f}) {L["w"] / iw:.2f}x{L["h"] / ih:.2f}')
    return log, best
