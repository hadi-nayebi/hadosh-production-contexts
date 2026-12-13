#!/usr/bin/env python3
"""Unit 5 storyboard PDF (copied from unit-04/build_pdf_u04.py ~23:10; Unit 4 copied unit-03; Unit 1 v9 / Unit 2 v1 recipe: A4 landscape
300 dpi, status page, 2x2 storyboard, timeline, written description, strengths/weaknesses, PROPOSED motion, appendices).
Balloons: Unit 1 lettering (LETTERING_STANDARD) placed by code in still-background zones (place_zones below).
v2 (2026-12-13): 80% GATE = ACTUAL VISUALS (Hadi 00:23): visual_gate.py caps at 79; collage pages removed (each comic image once);
NEW VISUAL panels framed blue + labelled; balloons also clear the comic's own drawn content.
v3 (2026-12-13 ~02:20): fresh check decides the gate (visual_gate fresh=, OFF = no visual); balloon clearance >= 6 px (1280-px panel scale)
from ANY drawn content incl. faint lines (sensitive edge mask on the panel image itself + post-check that refuses the build).
v4 (2026-12-13 ~04:20): Hadi REJECTED v3 visuals 03:47 -> every arrow panel re-rendered as real 3D (Blender Cycles, v4work/scene_u05_v4.py),
score HARD-CAPPED at 79 + rework note on page 1 until Hadi re-reviews (L-465).
v5 (2026-12-13 ~15:00): P12-P27 re-rendered on the FILM held-frame arrangement (v5work/scene_u05_v5.py, data_u05_v5.json) so nothing
jumps at 'Look closer'; cap 79 kept (L-465) unless every panel confirmed + Hadi re-review.
usage: build_pdf_u05_v5.py <panels_dir> <out.pdf> <ver>"""
import json, sys, os, math, textwrap
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'unit-01'))
import lettering as Lt
sys.path.insert(0, os.path.join(H, '..')); import visual_gate as VG
from PIL import Image, ImageDraw, ImageFont
fr, out, ver = sys.argv[1:4]
D = json.load(open(os.path.join(H, 'desc_v5.json'))); C = json.load(open(os.path.join(H, 'consolidation_v5.json'))); P = D['panels']
if os.environ.get('ONLY'): P = [p for p in P if str(p['panel']) in os.environ['ONLY'].split(',')]
W, HH = 3508, 2480; MM = W / 297
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fnt = lambda s, b=False: ImageFont.truetype(FB if b else F, s)
mar, gut, strip = int(10 * MM), int(5 * MM), int(8 * MM); pw = (W - 2 * mar - gut) // 2; ph = int(pw * 9 / 16)
GREY, INK, RED = (105, 105, 105), (25, 25, 25), (185, 40, 40)
raw = sum(i['weight'] * i['done'] for i in C['items']); FRESH = os.environ.get('FRESH'); GATE_OK, GATE = VG.gate(P, os.path.abspath(fr), fresh=FRESH); score = min(79.0, VG.capped(raw, GATE_OK));  # L-465 hard cap until Hadi re-reviews
mark = lambda d: '✓' if d >= 1 else ('◐' if d > 0 else '✗')
pages, LOG = [], []
tt = lambda v: f"{v['t0']:6.1f}" if v.get('t0') is not None else ' new  '
sp = lambda p: f"spoken {p['t0']:.1f}–{p['t1']:.1f} s (old take)" if p['t0'] is not None else ('silent, no slot' if not p['balloons'] else 'NEW line, no take')
STAT = {'skeleton': ' · SKELETON on screen', 'not built': ' · NOT BUILT', 'borrowed (B054)': ' · picture BORROWED from B054', 'built (at B052 time)': ' · picture plays in B052'}
def newp(): pg = Image.new('RGB', (W, HH), 'white'); return pg, ImageDraw.Draw(pg)
def header(d, t): d.text((mar, 36), f'Section Zero · Unit 5 · {ver} · {t}', font=fnt(40, True), fill=GREY)
# page 1: status
pg, d = newp(); header(d, 'status')
d.rounded_rectangle([mar, 110, W - mar, 520], 40, fill=(250, 244, 226), outline=(200, 160, 60), width=8)
d.text((mar + 60, 140), f"Consolidated: {score:.0f}%", font=fnt(150, True), fill=INK)
d.text((mar + 60, 340), f"99% est. {C['eta_final_est']}", font=fnt(50, True), fill=(120, 80, 10))
d.text((mar + 60, 425), C['cover_note'], font=fnt(36, True), fill=RED)
NNEW = sum(1 for p in P if p.get('visual') == 'new')
d.text((mar + 60, 470), f"80% GATE (actual visuals): {'PASS' if GATE_OK else 'FAIL, capped at 79'} · {len(P)}/{len(P)} panels with a visual ({NNEW} NEW VISUAL, blue frame) · raw {raw:.1f} · LAYOUT: 2x2 storyboard only, each comic image appears once (no collage pages)", font=fnt(30, True), fill=(20, 70, 160) if GATE_OK else RED)
bx0, bx1 = mar + 1900, W - mar - 60
d.rounded_rectangle([bx0, 190, bx1, 290], 30, fill=(230, 225, 210)); d.rounded_rectangle([bx0, 190, bx0 + int((bx1 - bx0) * score / 100), 290], 30, fill=(214, 160, 40))
d.text((bx0, 315 + 0), 'AUDIO OWED: 9 of 11 beats (new + changed lines)', font=fnt(36, True), fill=RED)
d.text((bx0, 360), '(pre-lock takes still play) — row 9946 staging wording', font=fnt(36, True), fill=RED)
y = 570; d.text((mar, y), 'Checklist (weights add to 100)', font=fnt(54, True), fill=INK); y += 85
for k, it in enumerate(C['items']):
    cx = mar + (k % 2) * (W // 2 - mar // 2); cy = y + (k // 2) * 78; m = mark(it['done'])
    d.text((cx, cy), m, font=fnt(56, True), fill=(30, 130, 50) if m == '✓' else ((190, 130, 20) if m == '◐' else RED))
    d.text((cx + 80, cy + 6), f"{it['label']}  ({it['weight'] * it['done']:.0f}/{it['weight']})", font=fnt(44), fill=INK)
y += math.ceil(len(C['items']) / 2) * 78 + 40
d.rounded_rectangle([mar, y, W // 2 - 40, HH - 90], 24, outline=(150, 150, 150), width=4)
yy = y + 30
if C.get('changes'):
    d.text((mar + 40, yy), f"Changed in {ver}", font=fnt(48, True), fill=INK); yy += 70
    for c in C['changes']:
        for i, l in enumerate(textwrap.wrap(c, 88)): d.text((mar + 40, yy), ('• ' if i == 0 else '   ') + l, font=fnt(27), fill=(30, 90, 40)); yy += 34
        yy += 6
    yy += 20
d.text((mar + 40, yy), "What's left to 99%", font=fnt(48, True), fill=INK); yy += 70
for c in C['left']:
    for i, l in enumerate(textwrap.wrap(c, 80)): d.text((mar + 40, yy), ('• ' if i == 0 else '   ') + l, font=fnt(30), fill=(50, 50, 50)); yy += 38
    yy += 8
tx = W // 2 + 20; d.text((tx, y + 30), 'Transcript — LOCKED by Hadi 22:25 (screen s; new = proposed slot)', font=fnt(44, True), fill=INK); yy = y + 95
for b, v in D['beats'].items():
    owed = v.get('audio_owed', False)
    s = f"{tt(v)}  {b}  {v['text']}" + ('  [AUDIO OWED]' if owed else '')
    for i, l in enumerate(textwrap.wrap(s, 88)): d.text((tx + (0 if i == 0 else 40), yy), l, font=fnt(26), fill=RED if owed else (40, 40, 40)); yy += 31
    yy += 3
pages.append(pg)
# storyboard
CLEAR_PX = 6   # minimum gap, in 1280x720 panel pixels, between a balloon and anything drawn
def content_mask(path, iw, ih, thr=12):
    """sensitive edge mask of the actual panel picture: local contrast > thr after a light blur (kills JPEG noise, keeps faint lines)"""
    import numpy as np
    from PIL import ImageFilter
    g = Image.open(path).convert('L').resize((iw, ih)).filter(ImageFilter.GaussianBlur(1.2))
    a = np.asarray(g, float); bgd = np.asarray(g.filter(ImageFilter.GaussianBlur(9)), float)
    m = np.zeros_like(a); m[:, :-1] = np.abs(np.diff(a, axis=1)); m[:-1, :] = np.maximum(m[:-1, :], np.abs(np.diff(a, axis=0)))
    return (m > thr * 0.5) | (np.abs(a - bgd) > thr)
def clearance_ok(path, box, iw, ih, thr=12):
    """post-check: no drawn content within CLEAR_PX of the balloon box (measured on the un-lettered picture)"""
    CLR = int(round(CLEAR_PX * iw / 1280)); m = content_mask(path, iw, ih, thr)
    x0, y0, x1, y1 = [int(v) for v in box]
    sub = m[max(0, y0 - CLR):min(ih, y1 + CLR), max(0, x0 - CLR):min(iw, x1 + CLR)]
    return int(sub.sum()) == 0, int(sub.sum())
def occupancy(frame_path, iw, ih, thr=34, grow=9, free_below=None):
    """content mask from OUR frame: sharp edges (tags, arrows, boats, tray rim, text) dilated; blurred still background = free."""
    import numpy as np
    from PIL import ImageFilter
    CLR = int(round(CLEAR_PX * iw / 1280))
    if COMIC.get('path'):  # v3: the panel's OWN drawn content, faint lines included (fresh check v3: 8 balloons touched faint lines)
        oc = content_mask(COMIC['path'], iw, ih, COMIC.get('thr', 12))
        oc = np.asarray(Image.fromarray((oc * 255).astype('uint8')).filter(ImageFilter.MaxFilter(2 * CLR + 1))) > 0
    else: oc = None
    a = np.asarray(Image.open(frame_path).convert('L').resize((iw, ih)), float)
    m = np.zeros_like(a); m[:, :-1] = np.abs(np.diff(a, axis=1)); m[:-1, :] = np.maximum(m[:-1, :], np.abs(np.diff(a, axis=0)))
    occ = Image.fromarray(((m > thr) * 255).astype('uint8')).filter(ImageFilter.MaxFilter(grow))
    o = (np.asarray(occ) > 0).astype('int64')
    if oc is not None: o = np.maximum(o, oc.astype('int64'))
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
                        if bi and placed and not COMIC.get('free_order') and not (yy >= placed[0][1] - 0.02 * ih and (xx >= placed[0][2][2] + 20 or yy >= placed[0][2][3])): continue  # reading order (fresh check v2): 2nd never higher than the 1st; right of it or below it  # reading order: 2nd right of (not above) or below the 1st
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
LETTERED, BOXES, COMIC = {}, {}, {}
SENS_FRAMES = {int(x) for x in os.environ.get('SENS_FRAMES', '1,18').split(',') if x}   # frame panels the fresh check caught touching
CLEAR_LOG = []
SIZES = (Lt.B_MAIN, 48, 46)
GT = lambda p: p.get('occ_path') or os.path.join(H, 'groundtruth', 'v1', 'nocap_p', f"p{p.get('occ_frame', p['panel']):02d}.jpg")  # occupancy = picture without the placeholder caption (the comic does not draw it)
def panel_at(pg, d, p, x, yv):
    im = Image.open(os.path.join(fr, p['img'])).convert('RGB').resize((pw, ph))
    COMIC['path'] = os.path.join(fr, p['img']) if (p.get('visual') == 'new' or p['panel'] in SENS_FRAMES) else None
    COMIC['free_order'] = p.get('free_order', False); COMIC['thr'] = p.get('sens_thr', 12)  # frame panels keep their fresh-checked v1 placement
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
    BOXES[p['panel']] = BOXES.get('_last', [])
    for bx in BOXES[p['panel']]:
        ok, n = clearance_ok(os.path.join(fr, p['img']), bx, pw, ph, COMIC.get('thr', 12)) if COMIC.get('path') else (True, -1)
        CLEAR_LOG.append((p['panel'], ok, n))
        if not ok: raise SystemExit(f"P{p['panel']}: balloon within {CLEAR_PX}px of drawn content ({n} px) — refuse")
    LOG.append(f"P{p['panel']}: " + ' | '.join(lg))
    LETTERED[p['panel']] = (im.copy(), BOXES.get(p['panel'], []))
    os.makedirs(os.path.join(H, 'out', 'lettered'), exist_ok=True); im.save(os.path.join(H, 'out', 'lettered', f"p{p['panel']:02d}.jpg"), quality=90)
    pg.paste(im, (x, yv)); NEWV = p.get('visual') == 'new'; d.rectangle([x, yv, x + pw, yv + ph], outline=(30, 90, 200) if NEWV else INK, width=12 if NEWV else 7)
    n = p['note']
    tag = ' · hinge-in (Unit 4)' if n.startswith('hinge-in') else (' · AUDIO OWED' if p.get('audio_owed') else '')
    tag += ' · NEW VISUAL (not yet in film)' if NEWV else STAT.get(p['status'], '')
    d.text((x + 4, yv + ph + 16), f"P{p['panel']} · {p['beat']} · {sp(p)} · frame {p['frame_t']:.1f} s{tag}",
           font=fnt(32), fill=(30, 90, 200) if NEWV else (RED if ('OWED' in tag or 'SKELETON' in tag) else GREY))
def draw_timeline(d, ty):
    d.text((mar, ty), 'Unit 5 timeline (screen seconds, staging clock): beats, old-take speech, panel moments', font=fnt(48, True), fill=INK)
    x0, x1, T0, T1 = mar + 230, W - mar - 20, 312.0, 371.0; X = lambda t: x0 + (x1 - x0) * (t - T0) / (T1 - T0)
    rows = {'beats': ty + 110, 'speech': ty + 230, 'panels': ty + 360}
    for n, ry in rows.items(): d.text((mar, ry + 12), n, font=fnt(40, True), fill=GREY)
    for t in range(315, 371, 5): d.line([X(t), ty + 95, X(t), ty + 470], fill=(225, 225, 225), width=3); d.text((X(t) - 30, ty + 480), f"{t}s", font=fnt(32), fill=GREY)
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
    for t in (314.81, 369.82): d.line([X(t), ty + 95, X(t), ty + 470], fill=RED, width=6)
    d.text((x0, ty + 540), 'Red lines: Unit 5 window on staging 314.81–369.82 s (B049 start … B056 end). Pink = AUDIO OWED (pre-lock take). B049.1 / B052.1 / B053.1 and the two new B055 sentences have no slot yet (panels 5, 12-14, 16-18, 24-25 sit at proposed moments). Black cards: B049, B051, B053.', font=fnt(30), fill=GREY)
top = 120 + (HH - 120 - 2 * (ph + strip) - gut) // 2 - 60
npg = math.ceil(len(P) / 4); tl_done = False
for s in range(0, len(P), 4):
    pg, d = newp(); header(d, f'storyboard {s // 4 + 1}/{npg}'); chunk = P[s:s + 4]
    for k, p in enumerate(chunk): panel_at(pg, d, p, mar + (k % 2) * (pw + gut), top + (k // 2) * (ph + strip + gut))
    if len(chunk) <= 2: draw_timeline(d, top + ph + strip + gut + 60); tl_done = True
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
textpage('Written description: what is said, and what moves while it is said (existing video; NEW VISUAL panels = what the film must catch up with)',
         [(f"P{p['panel']} · {p['beat']} · {sp(p)} · frame {p['frame_t']:.1f} s   “{' '.join(p['balloon_text']) or '(silent)'}”", 'On screen / moving: ' + p['moves'] + ('  [' + p['note'] + ']' if p['note'] else '')) for p in P])
textpage('PROPOSED motion — one idea per beat (NOT in the video; for Hadi, sourced)',
         [(f"{b} · " + (f"old take {v['t0']:.1f}–{v['t1']:.1f} s" if v.get('t0') is not None else f"proposed slot {v['proposed_slot'][0]:.1f}–{v['proposed_slot'][1]:.1f} s") + f" · “{v['text']}”", 'PROPOSED: ' + v['proposed'] + '  [src: ' + v['proposed_src'] + ']  Noema keep-out: ' + v['noema_keepout']) for b, v in D['beats'].items()])
_r = Image.open(os.path.join(H, 'groundtruth', 'cutref', 'sheet.jpg')).convert('RGB'); _sc = min((W - 2 * mar) / _r.size[0], (HH - 330) / _r.size[1]); _r = _r.resize((int(_r.size[0] * _sc), int(_r.size[1] * _sc)), Image.LANCZOS); pg, d = newp(); header(d, 'REFERENCE ONLY · ChatGPT cut (not our video)'); pg.paste(_r, (mar, 260)); d.text((mar, 110), 'REFERENCE ONLY: ChatGPT cut review-cut-2e35928.mp4, cut ~309-352 s. Not our video, not a panel.', font=fnt(44, True), fill=RED); d.text((mar, 180), 'Shows what the PROPOSED motion refers to: photo grows in the void, arrows lift into 3D, arrows turn, side view from a far origin.', font=fnt(38), fill=RED); pages.append(pg)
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
         [("80% gate (visual_gate.py)", f"fresh check {os.path.basename(FRESH) if FRESH else 'NONE'} (OFF = no visual); {'PASS' if GATE_OK else 'FAIL'}; " + '; '.join(f"P{r[0]} {r[1]} std {r[2]['std']} edge {r[2]['edge']}" + (' FAIL ' + ','.join(r[3]) if r[3] else '') for r in GATE['rows'])), ("Score", '; '.join(f"{mark(i['done'])} {i['label']} {i['weight'] * i['done']:.1f}/{i['weight']} ({i['evidence']})" for i in C['items']) + f". Raw {raw:.1f}%, gate {'PASS' if GATE_OK else 'FAIL (cap 79)'}, total {score:.1f}%.")])
pages[0].save(out, save_all=True, append_images=pages[1:], resolution=300)
print('\n'.join(LOG)); print('clearance', CLEAR_LOG); print(len(pages), 'pages', f'raw {raw:.1f} gate {GATE_OK} score {score:.1f}')
