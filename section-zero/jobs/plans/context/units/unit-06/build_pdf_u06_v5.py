#!/usr/bin/env python3
"""Unit 6 storyboard PDF v1 (copied from unit-05/build_pdf_u05.py 2026-12-13 00:50; v1 change: the storyboard pages ARE the collage pages, every comic image appears ONCE (no 2x2 grid of the same images, Hadi Unit 2 flag); NEW VISUAL panels labelled (Hadi 00:23). Unit 5 copied unit-04/build_pdf_u04.py ~23:10; Unit 4 copied unit-03; Unit 1 v9 / Unit 2 v1 recipe: A4 landscape
300 dpi, status page, 2x2 storyboard, timeline, written description, strengths/weaknesses, PROPOSED motion, appendices).
Balloons: Unit 1 lettering (LETTERING_STANDARD) placed by code in still-background zones (place_zones below).
usage: build_pdf_u05.py <panels_dir> <out.pdf> <ver>"""
import json, sys, os, math, textwrap
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'unit-01'))
import lettering as Lt
from PIL import Image, ImageDraw, ImageFont
fr, out, ver = sys.argv[1:4]
D = json.load(open(os.path.join(H, 'desc_v5.json'))); C = json.load(open(os.path.join(H, 'consolidation_v5.json'))); P = D['panels']
W, HH = 3508, 2480; MM = W / 297
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fnt = lambda s, b=False: ImageFont.truetype(FB if b else F, s)
mar, gut, strip = int(10 * MM), int(5 * MM), int(8 * MM); pw = (W - 2 * mar - gut) // 2; ph = int(pw * 9 / 16)
GREY, INK, RED = (105, 105, 105), (25, 25, 25), (185, 40, 40)
raw_score = sum(i['weight'] * i['done'] for i in C['items']); score = min(raw_score, 79.0) if C.get('cap79') else raw_score; mark = lambda d: '✓' if d >= 1 else ('◐' if d > 0 else '✗')
pages, LOG = [], []
tt = lambda v: f"{v['t0']:6.1f}" if v.get('t0') is not None else ' new  '
sp = lambda p: (f"spoken {p['t0']:.1f}–{p['t1']:.1f} s" + (' (old take)' if p.get('audio_owed') else '')) if p['t0'] is not None else ('silent, no slot' if not p['balloons'] else 'NEW line, no take')
STAT = {'new visual': ' · NEW VISUAL (not yet in film)', 'skeleton': ' · SKELETON on screen', 'not built': ' · NOT BUILT', 'borrowed (B054)': ' · picture BORROWED from B054', 'built (at B052 time)': ' · picture plays in B052'}
def newp(): pg = Image.new('RGB', (W, HH), 'white'); return pg, ImageDraw.Draw(pg)
def header(d, t): d.text((mar, 36), f'Section Zero · Unit 6 · {ver} · {t}', font=fnt(40, True), fill=GREY)
# page 1: status
pg, d = newp(); header(d, 'status')
d.rounded_rectangle([mar, 110, W - mar, 520], 40, fill=(250, 244, 226), outline=(200, 160, 60), width=8)
d.text((mar + 60, 140), f"Consolidated: {score:.0f}% capped", font=fnt(120, True), fill=INK)
d.text((mar + 60, 340), C['eta_final_est'], font=fnt(42, True), fill=(120, 80, 10))
d.text((mar + 60, 410), C['cover_note'], font=fnt(34, True), fill=(30, 110, 50))
d.text((mar + 60, 462), C['changed'], font=fnt(32, True), fill=(185, 40, 40))
bx0, bx1 = mar + 1900, W - mar - 60
d.rounded_rectangle([bx0, 190, bx1, 290], 30, fill=(230, 225, 210)); d.rounded_rectangle([bx0, 190, bx0 + int((bx1 - bx0) * score / 100), 290], 30, fill=(214, 160, 40))
d.text((bx0, 315), 'AUDIO OWED: 2 of 10 beats (B059.1 new, B060 changed)', font=fnt(36, True), fill=RED)
d.text((bx0, 360), '(pre-lock B060 take still plays) — row 10372 TX-U06-LOCK', font=fnt(36, True), fill=RED)
y = 570; d.text((mar, y), 'Checklist (weights add to 100)', font=fnt(54, True), fill=INK); y += 85
for k, it in enumerate(C['items']):
    cx = mar + (k % 2) * (W // 2 - mar // 2); cy = y + (k // 2) * 78; m = mark(it['done'])
    d.text((cx, cy), m, font=fnt(56, True), fill=(30, 130, 50) if m == '✓' else ((190, 130, 20) if m == '◐' else RED))
    d.text((cx + 80, cy + 6), f"{it['label']}  ({it['weight'] * it['done']:.0f}/{it['weight']})", font=fnt(44), fill=INK)
y += math.ceil(len(C['items']) / 2) * 78 + 40
d.rounded_rectangle([mar, y, W // 2 - 40, HH - 90], 24, outline=(150, 150, 150), width=4)
d.text((mar + 40, y + 30), "What's left to 99%", font=fnt(48, True), fill=INK); yy = y + 100
for c in C['left']:
    for i, l in enumerate(textwrap.wrap(c, 80)): d.text((mar + 40, yy), ('• ' if i == 0 else '   ') + l, font=fnt(30), fill=(50, 50, 50)); yy += 38
    yy += 8
tx = W // 2 + 20; d.text((tx, y + 30), 'Transcript — LOCKED by Hadi 23:53 (screen s; new = proposed slot)', font=fnt(44, True), fill=INK); yy = y + 95
for b, v in D['beats'].items():
    owed = v.get('audio_owed', False)
    s = f"{tt(v)}  {b}  {v['text']}" + ('  [AUDIO OWED]' if owed else '')
    for i, l in enumerate(textwrap.wrap(s, 88)): d.text((tx + (0 if i == 0 else 40), yy), l, font=fnt(26), fill=RED if owed else (40, 40, 40)); yy += 31
    yy += 3
pages.append(pg)
# storyboard
def occupancy(frame_path, iw, ih, thr=64, grow=9, free_below=None):  # thr64: faded grid = still background
    """content mask from OUR frame: sharp edges (tags, arrows, boats, tray rim, text) dilated; blurred still background = free."""
    import numpy as np
    from PIL import ImageFilter
    a = np.asarray(Image.open(frame_path).convert('L').resize((iw, ih)), float)
    m = np.zeros_like(a); m[:, :-1] = np.abs(np.diff(a, axis=1)); m[:-1, :] = np.maximum(m[:-1, :], np.abs(np.diff(a, axis=0)))
    occ = Image.fromarray(((m > thr) * 255).astype('uint8')).filter(ImageFilter.MaxFilter(grow))
    o = (np.asarray(occ) > 0).astype('int64')
    if free_below: o[int(free_below * ih):, :] = 0   # tray front rim + table wood below the content: still setting, never content
    return np.pad(o.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
def _place_all(img, balloons, keepout, S, iw, ih, placed, ban):
    free = lambda x0, y0, x1, y1: S[y1, x1] - S[y0, x1] - S[y1, x0] + S[y0, x0] == 0
    for bi, text in enumerate(balloons):
        best = None
        for B in SIZES:
            for mw in ((0.88, 0.75, 0.62, 0.52) if SIZES == (46,) else (0.62, 0.52, 0.44, 0.36, 0.30, 0.25, 0.21, 0.75, 0.88)):  # small-size fallback: widest first = least area
                L = Lt.layout(text, mw * iw, B); w, h = int(L['w']), int(L['h'])
                if w > 0.9 * iw: continue
                for yy in range(24, ih - h - 24, 8):
                    if best and yy >= best[1]: break
                    for xx in range(24, iw - w - 24, 8):
                        if not free(xx, yy, xx + w, yy + h): continue
                        fb = (xx / iw, yy / ih, (xx + w) / iw, (yy + h) / ih)
                        if any(Lt.overlap(fb, k) for k in keepout): continue
                        if bi == 0 and any(Lt.overlap((xx, yy, xx + w, yy + h), k) for k in ban): continue
                        if any(Lt.overlap((xx - 14, yy - 14, xx + w + 14, yy + h + 14), q[2]) for q in placed): continue
                        if bi and placed and not (yy >= placed[0][1] - 0.02 * ih and (xx >= placed[0][2][2] + 20 or yy >= placed[0][2][3])): continue  # reading order (fresh check v2): 2nd never higher than the 1st; right of it or below it  # reading order: 2nd right of (not above) or below the 1st
                        best = (xx, yy, (xx, yy, xx + w, yy + h), L); break
                    if best and best[1] == yy: break
            if best: break
        if not best: raise SystemExit(f'no clear balloon spot for: {text}')
        placed.append(best)

def place_zones(img, balloons, keepout, frame_path, area_max=0.20, free_below=None):
    """Unit 1 lettering (Lt.layout/Lt.draw, LETTERING_STANDARD sizes) placed by code where OUR frame is still, empty background:
    a balloon may not touch any sharp content in the frame (occupancy mask) nor a keep-out box, nor the other balloon.
    Top-most then left-most spot wins (reading order: balloon 2 right of / below balloon 1). Raises if impossible."""
    assert len(balloons) <= 2
    iw, ih = img.size; S = occupancy(frame_path, iw, ih, free_below=free_below); log = []
    ban = []
    for attempt in range(40):  # backtrack: if balloon 2 finds no spot, balloon 1 may not reuse that spot
      placed = []
      try:
        _place_all(img, balloons, keepout, S, iw, ih, placed, ban); break
      except SystemExit:
        if len(placed) == 1 and len(balloons) == 2: ban.append(placed[0][2]); continue
        raise
    else: raise SystemExit(f'no clear balloon spot for: {balloons[-1]}')

    area = sum(q[3]['w'] * q[3]['h'] for q in placed) / (iw * ih)
    global SIZES
    if area > area_max and SIZES[0] != 46:   # LETTERING_STANDARD smallest step (46 px) before giving up
        SIZES = (46,); 
        try: return place_zones(img, balloons, keepout, frame_path, area_max, free_below)
        finally: SIZES = (Lt.B_MAIN, 48, 46)
    if area > area_max: raise SystemExit(f'balloon area {area:.0%} > {area_max:.0%}')
    BOXES['_last'] = [q[2] for q in placed]
    for xx, yy, box, L in placed:
        Lt.draw(img, L, xx, yy)
        log.append(f"B {L['B']}px, words {L['nwords']}, box {tuple(round(v / s, 2) for v, s in zip(box, (iw, ih, iw, ih)))}")
    log.append(f'area {area:.0%}, keep-outs + frame content clear')
    return log
LETTERED, BOXES = {}, {}
SIZES = (Lt.B_MAIN, 48, 46)
GT = lambda p: p.get('occ_path') or os.path.join(H, 'groundtruth', 'v1', 'nocap_p', f"p{p.get('occ_frame', p['panel']):02d}.jpg")  # occupancy = picture without the placeholder caption (the comic does not draw it)
def panel_at(pg, d, p, x, yv):
    im = Image.open(os.path.join(fr, p['img'])).convert('RGB').resize((pw, ph))
    base = im.copy(); tries = [p['balloons']]
    if len(p['balloons']) == 2 and p['words'] <= 20: tries.append([' '.join(p['balloons'])])
    if len(p['balloons']) == 1:  # LETTERING_STANDARD linked balloons: split one long sentence at a comma / middle, joined by "…"
        w = p['balloons'][0].split(); c = [i + 1 for i, t in enumerate(w[:-1]) if t.endswith(',')] + [len(w) // 2]; k = min(c, key=lambda i: max(len(' '.join(w[:i])), len(' '.join(w[i:]))))
        tries.append([' '.join(w[:k]).rstrip(',') + '…', '…' + ' '.join(w[k:])])
    for i, bl in enumerate(tries):
        im = base.copy()
        try: lg = place_zones(im, bl, p['keepout'], GT(p), free_below=p.get('free_below')); lg = ([] if i == 0 else [f'variant {i}: {bl}']) + lg; break
        except SystemExit as e:
            if i == len(tries) - 1: raise
    BOXES[p['panel']] = BOXES.get('_last', []); LOG.append(f"P{p['panel']}: " + ' | '.join(lg))
    LETTERED[p['panel']] = (im.copy(), BOXES.get(p['panel'], []))
    os.makedirs(os.path.join(H, 'out', 'lettered_v5'), exist_ok=True); im.save(os.path.join(H, 'out', 'lettered_v5', f"p{p['panel']:02d}.jpg"), quality=90)
    pg.paste(im, (x, yv)); d.rectangle([x, yv, x + pw, yv + ph], outline=INK, width=7)
    n = p['note']
    tag = ' · hinge-in (Unit 4)' if n.startswith('hinge-in') else (' · AUDIO OWED' if p.get('audio_owed') else '')
    tag += STAT.get(p['status'], '')
    d.text((x + 4, yv + ph + 16), f"P{p['panel']} · {p['beat']} · {sp(p)} · frame {p['frame_t']:.1f} s{tag}",
           font=fnt(32), fill=RED if ('OWED' in tag or 'SKELETON' in tag) else GREY)
def draw_timeline(d, ty):
    d.text((mar, ty), 'Unit 6 timeline (screen seconds, staging clock): beats, take speech, panel moments', font=fnt(48, True), fill=INK)
    x0, x1, T0, T1 = mar + 230, W - mar - 20, 368.0, 435.0; X = lambda t: x0 + (x1 - x0) * (t - T0) / (T1 - T0)
    rows = {'beats': ty + 110, 'speech': ty + 230, 'panels': ty + 360}
    for n, ry in rows.items(): d.text((mar, ry + 12), n, font=fnt(40, True), fill=GREY)
    for t in range(370, 435, 5): d.line([X(t), ty + 95, X(t), ty + 470], fill=(225, 225, 225), width=3); d.text((X(t) - 30, ty + 480), f"{t}s", font=fnt(32), fill=GREY)
    pal = [(238, 214, 170), (205, 225, 240)]
    for i, (b, v) in enumerate(D['beats'].items()):
        if not v['win']: continue
        a, z = v['win']
        d.rectangle([X(a), rows['beats'], X(z), rows['beats'] + 80], fill=(250, 210, 210) if v.get('audio_owed') else pal[i % 2], outline=(150, 150, 150), width=2)
        d.text((X(a) + 4, rows['beats'] + 22), b[1:], font=fnt(26, True), fill=INK)
        d.rectangle([X(a), rows['speech'], X(z), rows['speech'] + 60], fill=(120, 150, 110))
        if v.get('audio_owed'): d.rectangle([X(a), rows['speech'], X(z), rows['speech'] + 60], outline=RED, width=6)
    for p in P:
        d.polygon([(X(p['frame_t']), rows['panels']), (X(p['frame_t']) - 12, rows['panels'] + 26), (X(p['frame_t']) + 12, rows['panels'] + 26)], fill=INK)
        d.text((X(p['frame_t']) - 12, rows['panels'] + 32 + (p['panel'] % 2) * 34), str(p['panel']), font=fnt(26, True), fill=INK)
    for t in (369.82, 433.12): d.line([X(t), ty + 95, X(t), ty + 470], fill=RED, width=6)
    d.text((x0, ty + 540), 'Red lines: Unit 6 window on staging 369.82–433.12 s (B057 start … B065 end; Unit 7 opens B066). Pink = AUDIO OWED (B060 pre-lock take). B059.1 has no slot yet (panel 8 sits at its proposed moment 389.35–391.35 s, the B059/B060 seam). Empty void on staging: B063, B065 (panels 15-16, 19-20 are NEW VISUALS).', font=fnt(30), fill=GREY)
tl_done = False
_dummy, _dd = newp()
for p in P: panel_at(_dummy, _dd, p, 0, 0)   # letters every panel once at storyboard size (LETTERED); nothing pasted on a page
# comic-collage pages (Unit 2 collage_u02.py layout: one big key panel + two small + a row; big side alternates; full
# uncropped 16:9 frames; balloons = the same code-placed lettering as the 2x2 pages, scaled with the panel)
CM, CG, CT = 118, 26, 150; UW = W - 2 * CM
CB = round((2 * (UW - CG) + CG * 16 / 9) / 3); CBH = round(CB * 9 / 16); CS = UW - CG - CB; CSH = round(CS * 9 / 16)
CPAGES = [('B057-B059 · the limit, home or patrol, more properties', [1, 2, 3, 4, 5, 6], 2),
          ('B059-B061 · choose a different three (NEW VISUAL), similar uses', [7, 8, 9, 10, 11], 9),
          ('B061-B063 · stay aboard, the little step, take a copy (NEW VISUAL)', [12, 13, 14, 15], 14),
          ('B063-B065 · grow, toward a house, the cluster (NEW VISUAL)', [16, 17, 18, 19, 20], 19)]
def clayout(ns, big, k):
    rest = [n for n in ns if n != big]; left = k % 2 == 0
    bx = CM if left else CM + CS + CG; sx = CM + CB + CG if left else CM
    items = [(big, bx, CT, CB, CBH), (rest[0], sx, CT, CS, CSH), (rest[1], sx, CT + CSH + 64, CS, CSH)]
    row = rest[2:]; y2 = CT + CBH + CG + 84
    if row:
        cw = (UW - (len(row) - 1) * CG) // max(3, len(row)); chh = round(cw * 9 / 16)
        for j, n in enumerate(row): items.append((n, CM + j * (cw + CG), y2, cw, chh))
    return items
byn = {p['panel']: p for p in P}
for k, (title, ns, big) in enumerate(CPAGES):
    pg, d = newp(); header(d, f'collage {k + 1}/{len(CPAGES)} · {title}')
    for (n, x, y, w, h) in clayout(ns, big, k):
        p = byn[n]; im0, bx = LETTERED[n]; im = im0.resize((w, h), Image.LANCZOS); dd = ImageDraw.Draw(im)
        sc = w / im0.size[0]; f = fnt(max(22, round(34 * w / 2000)), True)
        t = f"{n} · {p['beat']} · {p['frame_t']:.1f} s" + (' · audio owed' if p.get('audio_owed') else '') + (' · NEW VISUAL (not yet in film)' if p['status'] == 'new visual' else ' · skeleton' if p['status'] == 'skeleton' else '')
        tw = dd.textlength(t, font=f); th = f.size + 16
        S0 = occupancy(GT(p), w, h, free_below=p.get('free_below'))
        cands = [(10, h - th - 10), (w - tw - 34, h - th - 10), (10, 10), (w - tw - 34, 10)]
        def cost(c):
            x0, y0 = int(c[0]), int(c[1]); x1, y1 = int(x0 + tw + 24), int(y0 + th)
            hit = any(Lt.overlap((x0, y0, x1, y1), tuple(v * sc for v in b)) for b in bx)
            return (hit, S0[y1, x1] - S0[y0, x1] - S0[y1, x0] + S0[y0, x0])
        cx, cy = min(cands, key=cost)
        dd.rounded_rectangle([cx, cy, cx + tw + 24, cy + th], 10, fill=(255, 248, 231), outline=RED if ('owed' in t or 'skeleton' in t or 'NEW VISUAL' in t) else INK, width=3)
        dd.text((cx + 12, cy + 6), t, font=f, fill=RED if ('owed' in t or 'skeleton' in t or 'NEW VISUAL' in t) else INK)
        LOG.append(f'collage P{n} {w}x{h} tag at {cx},{cy} cost {cost((cx, cy))}')
        pg.paste(im, (x, y)); d.rectangle([x, y, x + w, y + h], outline=INK, width=6)
        d.text((x + 4, y + h + 8), f"P{n} · {p['beat']} · {sp(p)}" + STAT.get(p['status'], '') + (' · AUDIO OWED (row 10372)' if p.get('audio_owed') else ''), font=fnt(28), fill=RED if (p.get('audio_owed') or p['status'] in ('new visual', 'skeleton')) else GREY)
    pages.append(pg)
if not tl_done:
    pg, d = newp(); header(d, 'timeline'); draw_timeline(d, 300); pages.append(pg)
def textpage(title, items, hw=100, bw=112):
    pg, d = newp(); header(d, title); y = 120; d.text((mar, y), title, font=fnt(54, True), fill=INK); y += 100
    for head, body in items:
        need = 52 * len(textwrap.wrap(head, hw)) + 48 * len(textwrap.wrap(body, bw)) + 30
        if y + need > HH - 80: pages.append(pg); pg, d = newp(); header(d, title + ' (cont.)'); y = 120
        for l in textwrap.wrap(head, hw): d.text((mar, y), l, font=fnt(40, True), fill=INK); y += 52
        for l in textwrap.wrap(body, bw): d.text((mar + 50, y), l, font=fnt(37), fill=(45, 45, 45)); y += 48
        y += 30
    pages.append(pg)
textpage('Written description: what is said, and what moves while it is said (existing video)',
         [(f"P{p['panel']} · {p['beat']} · {sp(p)} · frame {p['frame_t']:.1f} s   “{' '.join(p['balloon_text']) or '(silent)'}”", 'On screen / moving: ' + p['moves'] + ('  [' + p['note'] + ']' if p['note'] else '')) for p in P])
_vn=open(os.path.join(H,'VISUAL_NARRATION_v5.md')).read()
_secs=_vn.split('# WHY IT WORKS'); _story=_secs[0].replace('# VISUAL STORY','').strip(); _rest=_secs[1]
_why,_panels=_rest.split('## P1 ',1)
textpage('Visual story + why it works (VISUAL_NARRATION_v5.md)', [('VISUAL STORY',_story),('WHY IT WORKS',_why.strip())])
textpage('Per-panel visual narration (VISUAL_NARRATION_v5.md)', [(('P1 '+b.split(chr(10),1)[0]) if i==0 else b.split(chr(10),1)[0], b.split(chr(10),1)[1].strip()) for i,b in enumerate(_panels.split('## '))])
_ch=open(os.path.join(H,'CHOREOGRAPHY_INTENT.md')).read()
_ch_items=[(l.split(':')[0].replace('**','').strip('- '), l.split(':',1)[1].strip()) if ':' in l else ('core',l.strip('- ')) for l in _ch.splitlines() if l.startswith('- **') or l.startswith('- Carry')]
textpage('Visual choreography & intent (CHOREOGRAPHY_INTENT.md, v5 carry)', _ch_items)
textpage('PROPOSED motion — one idea per beat (NOT in the video; for Hadi, sourced)',
         [(f"{b} · " + (f"old take {v['t0']:.1f}–{v['t1']:.1f} s" if v.get('t0') is not None else f"proposed slot {v['proposed_slot'][0]:.1f}–{v['proposed_slot'][1]:.1f} s") + f" · “{v['text']}”", 'PROPOSED: ' + v['proposed'] + '  [src: ' + v['proposed_src'] + ']') for b, v in D['beats'].items()])
sw = open(os.path.join(H, 'STRENGTHS_WEAKNESSES.md')).read().split('\n')
items, sec = [], ''
for l in sw:
    if l.startswith('## '): sec = l[3:]
    elif l[:1].isdigit() and '. ' in l[:4]:
        n, rest = l.split('. ', 1); rest = rest.replace('**', ''); h, _, b = rest.partition(' — ')
        items.append((f"{'PROTECT' if 'lands' in sec else 'WEAK'} {n}. {h}", b))
textpage('Strengths & weaknesses (seed for A/B later; default unchanged)', items)
A = json.load(open(os.path.join(H, 'appendix_v1.json')))
textpage('Appendix: boundary, sources, clock, conventions, score', [(a[0], a[1]) for a in A] +
         [("Score", '; '.join(f"{mark(i['done'])} {i['label']} {i['weight'] * i['done']:.1f}/{i['weight']} ({i['evidence']})" for i in C['items']) + f". Total {score:.1f}%.")])
pages[0].save(out, save_all=True, append_images=pages[1:], resolution=300)
print('\n'.join(LOG)); print(len(pages), 'pages', f'score {score:.1f}')
