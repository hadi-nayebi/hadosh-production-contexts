#!/usr/bin/env python3
"""Unit 4 storyboard PDF (copied from unit-03/build_pdf_u03.py as of ~21:05; Unit 1 v9 / Unit 2 v1 recipe: A4 landscape
300 dpi, status page, 2x2 storyboard, timeline, written description, strengths/weaknesses, PROPOSED motion, appendices).
Balloons: Unit 1 lettering (LETTERING_STANDARD) placed by code in still-background zones (place_zones below).
usage: build_pdf_u04_v6.py <panels_dir> <out.pdf> <ver>
v6 (2026-12-13 16:xx EST, UPDF-99-U04 v6): clock = live v97 (12f52f4b) MIXED mode + beat-local offsets; noema/fresh
items read from noema_status.json / fresh_status.json (Ravi fills them, then re-runs the same command); split-balloon
reading order left-to-right / top-to-bottom (Unit 1 v9); live film check page; drawn balloon text written to
balloons_drawn_v6.json for transcript_check_u04.py."""
import json, sys, os, math, textwrap
H = '/home/hatch/workspace/section-zero/polish/plans/context/units/unit-04'; sys.path.insert(0, os.path.join(H, '..', 'unit-01'))
import lettering as Lt
from PIL import Image, ImageDraw, ImageFont
fr, out, ver = sys.argv[1:4]
D = json.load(open(os.path.join(H, 'desc_v6.json'))); C = json.load(open(os.path.join(H, 'consolidation_v6.json')))
def _status(fn, default):
    f = os.path.join(H, fn)
    return json.load(open(f)) if os.path.exists(f) else default
for it in C['items']:  # Ravi-owned items: read at build time so one re-run picks up his verdicts
    if it['id'] == 'noema':
        st = _status('noema_status.json', {'done': 0.0, 'evidence': 'pending: Noema cross-check (r-331)'}); it['done'] = float(st['done']); it['evidence'] = st['evidence']
    if it['id'] == 'fresh_check':
        st = _status('fresh_status.json', {'done': 0.0, 'evidence': 'pending: fresh panel check of v6'}); it['done'] = float(st['done']); it['evidence'] = st['evidence']
C['left'] = [l for l in C['left'] if not (l.startswith('[noema]') and _status('noema_status.json', {}).get('done', 0) >= 1)
             and not (l.startswith('[fresh]') and _status('fresh_status.json', {}).get('done', 0) >= 1)]
sys.path.insert(0, os.path.join(H, '..')); import visual_gate as VG; P = D['panels']
if os.environ.get('ONLY'): P = [p for p in P if str(p['panel']) in os.environ['ONLY'].split(',')]
W, HH = 3508, 2480; MM = W / 297
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fnt = lambda s, b=False: ImageFont.truetype(FB if b else F, s)
mar, gut, strip = int(10 * MM), int(5 * MM), int(8 * MM); pw = (W - 2 * mar - gut) // 2; ph = int(pw * 9 / 16)
GREY, INK, RED = (105, 105, 105), (25, 25, 25), (185, 40, 40)
GATE_OK, GATE = VG.gate(P, fr); raw_score = sum(i['weight'] * i['done'] for i in C['items']); score = VG.capped(raw_score, GATE_OK); mark = lambda d: '✓' if d >= 1 else ('◐' if d > 0 else '✗')
pages, LOG = [], []
def newp(): pg = Image.new('RGB', (W, HH), 'white'); return pg, ImageDraw.Draw(pg)
def header(d, t): d.text((mar, 36), f'Section Zero · Unit 4 · {ver} · {t}', font=fnt(40, True), fill=GREY)
# page 1: status
pg, d = newp(); header(d, 'status')
d.rounded_rectangle([mar, 110, W - mar, 520], 40, fill=(250, 244, 226), outline=(200, 160, 60), width=8)
d.text((mar + 60, 140), f"Consolidated: {score:.0f}%", font=fnt(150, True), fill=INK)
d.text((mar + 60, 340), f"{C['eta_final_est']}", font=fnt(50, True), fill=(120, 80, 10))
d.text((mar + 60, 425), C['cover_note'], font=fnt(36, True), fill=(30, 110, 50))
d.text((mar + 60, 458), ('80% GATE (actual visuals, Hadi 00:23): PASS — every panel has a visual; ' if GATE_OK else f'80% GATE FAIL (capped 79): {GATE["fails"]} · ') + 'LAYOUT: 2x2 storyboard only, each comic image appears once (no collage pages)', font=fnt(30, True), fill=(30, 60, 150) if GATE_OK else RED)
d.text((mar + 60, 492), 'PANELS (row 10081): panels_v5 18/18 distinct md5, P11-P18 labelled NEW VISUAL, desc_v6 keepout 18/18; panels_v2 13/18 + groundtruth/v1 15/18 duplicate md5 documented in appendix - no pixel tweaks', font=fnt(27, True), fill=(30, 60, 150))
bx0, bx1 = mar + 1900, W - mar - 60
d.rounded_rectangle([bx0, 190, bx1, 290], 30, fill=(230, 225, 210)); d.rounded_rectangle([bx0, 190, bx0 + int((bx1 - bx0) * score / 100), 290], 30, fill=(214, 160, 40))
d.text((bx0, 315), 'CLOCK: live v97 (12f52f4b), mixed mode · + beat-local offsets', font=fnt(36, True), fill=RED)
d.text((bx0, 360), 'STAMPED by Hadi 02:46 (v4) · v6 consolidation', font=fnt(36, True), fill=RED)
y = 570; d.text((mar, y), 'Checklist (weights add to 100)', font=fnt(54, True), fill=INK); y += 85
for k, it in enumerate(C['items']):
    cx = mar + (k % 2) * (W // 2 - mar // 2); cy = y + (k // 2) * 78; m = mark(it['done'])
    d.text((cx, cy), m, font=fnt(56, True), fill=(30, 130, 50) if m == '✓' else ((190, 130, 20) if m == '◐' else RED))
    d.text((cx + 80, cy + 6), f"{it['label']}  ({it['weight'] * it['done']:.0f}/{it['weight']})", font=fnt(44), fill=INK)
y += math.ceil(len(C['items']) / 2) * 78 + 40
d.rounded_rectangle([mar, y, W // 2 - 40, HH - 90], 24, outline=(150, 150, 150), width=4)
d.text((mar + 40, y + 30), "What changed v5 → v6 (consolidation after stamp)", font=fnt(44, True), fill=(30, 60, 150)); yy = y + 95
for c in C.get('changed', []):
    for i, l in enumerate(textwrap.wrap(c, 82)): d.text((mar + 40, yy), ('• ' if i == 0 else '   ') + l, font=fnt(30), fill=(30, 60, 150)); yy += 38
    yy += 6
yy += 14; d.text((mar + 40, yy), "What's left to 99%", font=fnt(44, True), fill=INK); yy += 70
for c in C['left']:
    for i, l in enumerate(textwrap.wrap(c, 80)): d.text((mar + 40, yy), ('• ' if i == 0 else '   ') + l, font=fnt(30), fill=(50, 50, 50)); yy += 38
    yy += 8
tx = W // 2 + 20; d.text((tx, y + 30), 'Transcript — LOCKED by Hadi 21:03 (screen s)', font=fnt(44, True), fill=INK); yy = y + 95
for b, v in D['beats'].items():
    owed = v.get('heard_mismatch', False)
    s = f"{v['t0']:6.1f} (+{v['local']:.2f})  {b}  {v['text']}" + ('  [LIVE TAKE SAYS OLD WORDS]' if owed else '')
    for i, l in enumerate(textwrap.wrap(s, 88)): d.text((tx + (0 if i == 0 else 40), yy), l, font=fnt(26), fill=RED if owed else (40, 40, 40)); yy += 31
    yy += 3
pages.append(pg)
# storyboard
def occupancy(frame_path, iw, ih, thr=34, grow=9, free_below=None):
    """content mask from OUR frame: sharp edges dilated; blurred still background = free. v3: free_below clears only the
    FRAME's still table/rim below the content; the comic's own drawn content (thr+16) is ORed in afterwards, so NEW VISUAL
    content (toy boats on the tray) is never covered and clearance is measured against what is drawn."""
    import numpy as np
    from PIL import ImageFilter
    def edges(path, t):
        a = np.asarray(Image.open(path).convert('L').resize((iw, ih)), float)
        m = np.zeros_like(a); m[:, :-1] = np.abs(np.diff(a, axis=1)); m[:-1, :] = np.maximum(m[:-1, :], np.abs(np.diff(a, axis=0)))
        return (np.asarray(Image.fromarray(((m > t) * 255).astype('uint8')).filter(ImageFilter.MaxFilter(grow))) > 0)
    o = edges(frame_path, thr)
    if free_below: o[int(free_below * ih):, :] = False
    if COMIC.get('path'):
        c = edges(COMIC['path'], thr + 16)
        if free_below and not COMIC.get('new'): c[int(free_below * ih):, :] = False  # frame panels: same still-setting rule
        o = o | c
    o = o.astype('int64')
    return np.pad(o.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
def _place_all(img, balloons, keepout, S, iw, ih, placed, ban, pad=5):
    free = lambda x0, y0, x1, y1: S[y1, x1] - S[y0, x1] - S[y1, x0] + S[y0, x0] == 0
    for bi, text in enumerate(balloons):
        best = None
        for B in (Lt.B_MAIN, 48, 46, 44):  # 44 px = still above the LETTERING_STANDARD 42 px floor
            for mw in (0.62, 0.52, 0.44, 0.36, 0.30, 0.25, 0.21, 0.185, 0.17, 0.16, 0.14, 0.75, 0.88):
                L = Lt.layout(text, mw * iw, B); w, h = int(L['w']), int(L['h'])
                if w > 0.9 * iw: continue
                for yy in range(8, ih - h - 8, 8):
                    if best and yy >= best[1]: break
                    for xx in range(8, iw - w - 8, 8):
                        if not free(max(0, xx - pad), max(0, yy - pad), min(iw - 1, xx + w + pad), min(ih - 1, yy + h + pad)): continue  # fresh check v4: >=5 px clearance from frame content
                        fb = (xx / iw, yy / ih, (xx + w) / iw, (yy + h) / ih)
                        if any(Lt.overlap(fb, k) for k in keepout): continue
                        if bi == 0 and any(Lt.overlap((xx, yy, xx + w, yy + h), k) for k in ban): continue
                        if bi == 0 and any(Lt.overlap(fb, k) for k in COMIC.get('ban1', [])): continue  # v4: per-panel zone balloon 1 may not use (reading order: first half on the left)
                        if any(Lt.overlap((xx - 14, yy - 14, xx + w + 14, yy + h + 14), q[2]) for q in placed): continue
                        if bi and placed and not COMIC.get('free_order') and not ((yy >= placed[0][2][3] + 6) or (xx >= placed[0][2][2] + 20 and placed[0][1] - 0.02 * ih <= yy <= placed[0][2][3])): continue  # v6 reading order (Noema NOEMA_XCHECK_U04.md, Unit 1 v9): 2nd fully BELOW the 1st, or to its RIGHT at about the same height; never left-and-overlapping (was read right-then-left on P12/P13/P14/P16/P17)  # reading order (fresh check v3): 2nd starts lower than the 1st, or level and to its right  # reading order: 2nd right of (not above) or below the 1st
                        best = (xx, yy, (xx, yy, xx + w, yy + h), L); break
                    if best and best[1] == yy: break
            if best: break
        if not best: raise SystemExit(f'no clear balloon spot for: {text}')
        placed.append(best)

def place_zones(img, balloons, keepout, frame_path, area_max=0.20, free_below=None, pad=5):
    """Unit 1 lettering (Lt.layout/Lt.draw, LETTERING_STANDARD sizes) placed by code where OUR frame is still, empty background:
    a balloon may not touch any sharp content in the frame (occupancy mask) nor a keep-out box, nor the other balloon.
    Top-most then left-most spot wins (reading order: balloon 2 right of / below balloon 1). Raises if impossible."""
    assert len(balloons) <= 2
    iw, ih = img.size; S = occupancy(frame_path, iw, ih, free_below=free_below); log = []
    ban = []
    for attempt in range(40):  # backtrack: if balloon 2 finds no spot, balloon 1 may not reuse that spot
      placed = []
      try:
        _place_all(img, balloons, keepout, S, iw, ih, placed, ban, pad); break
      except SystemExit:
        if len(placed) == 1 and len(balloons) == 2: ban.append(placed[0][2]); continue
        raise
    else: raise SystemExit(f'no clear balloon spot for: {balloons[-1]}')

    area = sum(q[3]['w'] * q[3]['h'] for q in placed) / (iw * ih)
    assert area <= area_max, f'balloon area {area:.0%} > {area_max:.0%}'
    BOXES['_last'] = [q[2] for q in placed]
    for xx, yy, box, L in placed:
        Lt.draw(img, L, xx, yy)
        log.append(f"B {L['B']}px, words {L['nwords']}, box {tuple(round(v / s, 2) for v, s in zip(box, (iw, ih, iw, ih)))}")
    log.append(f'area {area:.0%}, keep-outs + frame content clear')
    return log
LETTERED, BOXES, COMIC, DRAWN = {}, {}, {}, {}
GT = lambda p: p.get('occ_path') or os.path.join(H, 'groundtruth', 'v1', f"p{p.get('occ_frame', p['panel']):02d}.jpg")
def panel_at(pg, d, p, x, yv):
    im = Image.open(os.path.join(fr, p['img'])).convert('RGB').resize((pw, ph))
    COMIC['path'] = os.path.join(fr, p['img'])
    COMIC['free_order'] = p.get('free_order', False); COMIC['ban1'] = p.get('ban1', []) or ([(int(im.size[0] * 0.5), 0, im.size[0], im.size[1])] if p["panel"] in (12, 13, 14, 16) else [])  # P17: authored split, balloon 1 may sit top-right (order 1 top-right, 2 below passed fresh_check_v9);  # v6 reading order (Noema NOEMA_XCHECK_U04.md): ban zone for balloon 1 so the split reads left-to-right / top-to-bottom; result verified per panel in build_v6.log
    if p['panel'] == 17 and not p.get('ban1'): COMIC['ban1'] = [(0.0, 0.0, 0.6, 1.0), (0.0, 0.24, 1.0, 1.0)]  # P17 (fresh_check_v9 OFF): balloon 1 top-right so balloon 2 can sit below it on the blurred wall, clear of the drawn trials (fractional boxes; the default pixel ban never matched fb)
    COMIC['new'] = p.get('visual') == 'new'  # restored v6 fix (fresh_check_v9: was swallowed by the comment)
    base = im.copy(); tries = [p['balloons']]
    if len(p['balloons']) == 2 and p['words'] <= 20 and p['panel'] != 17: tries.append([' '.join(p['balloons'])])
    if len(p['balloons']) == 2 and p['panel'] != 17:  # v6: other split points (P17 keeps its authored sentence split, fresh_check_v9) of the same words, so a left-to-right / top-to-bottom order can be found (P17)
        w = ' '.join(p['balloons']).replace('… …', ' ').split(); c = sorted(range(3, len(w) - 2), key=lambda i: max(len(' '.join(w[:i])), len(' '.join(w[i:]))))
        for k in c[:8]: tries.append([' '.join(w[:k]).rstrip(',') + '…', '…' + ' '.join(w[k:])])
    if len(p['balloons']) == 1:  # LETTERING_STANDARD linked balloons: split one long sentence at a comma / middle, joined by "…"
        w = p['balloons'][0].split(); c = sorted(set([i + 1 for i, t in enumerate(w[:-1]) if t.endswith(',')] + list(range(2, len(w) - 1))), key=lambda i: max(len(' '.join(w[:i])), len(' '.join(w[i:]))))
        for k in c[:6]: tries.append([' '.join(w[:k]).rstrip(',') + '…', '…' + ' '.join(w[k:])])  # v6: more split points so a left-to-right / top-to-bottom order can be found
    for i, bl in enumerate(tries):
        im = base.copy()
        try: lg = place_zones(im, bl, p['keepout'], GT(p), free_below=p.get('free_below'), pad=p.get('pad', 5)); lg = ([] if i == 0 else [f'variant {i}: {bl}']) + lg; break
        except SystemExit as e:
            if i == len(tries) - 1: raise
    BOXES[p['panel']] = BOXES.get('_last', []); LOG.append(f"P{p['panel']}: " + ' | '.join(lg))
    LETTERED[p['panel']] = (im.copy(), BOXES.get(p['panel'], [])); DRAWN[p['panel']] = dict(beat=p['beat'], balloons=list(bl), boxes=[list(map(int, b)) for b in BOXES.get(p['panel'], [])])
    pg.paste(im, (x, yv)); d.rectangle([x, yv, x + pw, yv + ph], outline=(30, 60, 150) if p.get('visual') == 'new' else INK, width=7 if p.get('visual') != 'new' else 12)
    n = p['note']
    tag = ' · hinge-in (Unit 3)' if n.startswith('hinge-in') else ' · hinge→U5' if n.startswith('hinge-out') else \
          ' · AUDIO OWED' if n.startswith('AUDIO OWED') else ''
    NEWV = p.get('visual') == 'new'
    if NEWV: tag += ' · NEW VISUAL'
    d.text((x + 4, yv + ph + 16), f"P{p['panel']} · {p['beat']} · live {p['t0']:.1f}–{p['t1']:.1f} s (beat +{p['local0']:.2f}) · moment {p['frame_t']:.1f} s{tag}",
           font=fnt(32, NEWV), fill=(30, 60, 150) if NEWV else (RED if 'OWED' in tag else GREY))
p=[q for q in P if q['panel']==17][0]
COMIC['path']=os.path.join(fr,p['img']); COMIC['new']=True; COMIC['ban1']=[]; COMIC['free_order']=True
S=occupancy(GT(p), pw, ph, free_below=p.get('free_below'))
for t in p['balloons']:
    pl=[]
    try: _place_all(None,[t],p['keepout'],S,pw,ph,pl,[],5); print('alone OK',t[:20],[round(v/s,2) for v,s in zip(pl[0][2],(pw,ph,pw,ph))])
    except SystemExit as e: print('alone FAIL',t[:20])
# all spots for balloon2 at each width
t=p['balloons'][1]
free = lambda x0, y0, x1, y1: S[y1, x1] - S[y0, x1] - S[y1, x0] + S[y0, x0] == 0
for B in (Lt.B_MAIN,44):
  for mw in (0.30,0.25,0.21,0.185,0.17,0.16,0.14):
    L=Lt.layout(t,mw*pw,B); w,h=int(L['w']),int(L['h']); n=0; ex=None
    for yy in range(8,ph-h-8,8):
      for xx in range(8,pw-w-8,8):
        if free(max(0,xx-5),max(0,yy-5),min(pw-1,xx+w+5),min(ph-1,yy+h+5)) and not any(Lt.overlap((xx/pw,yy/ph,(xx+w)/pw,(yy+h)/ph),k) for k in p['keepout']): n+=1; ex=ex or (round(xx/pw,2),round(yy/ph,2))
    print(B,mw,w,h,n,ex)
print('--- no keepout, mask only')
for B in (50,48,46,44):
  for mw in (0.30,0.25,0.21,0.185,0.17):
    L=Lt.layout(t,mw*pw,B); w,h=int(L['w']),int(L['h']); sp=[]
    for yy in range(8,ph-h-8,8):
      for xx in range(8,pw-w-8,8):
        if free(max(0,xx-5),max(0,yy-5),min(pw-1,xx+w+5),min(ph-1,yy+h+5)): sp.append((round(xx/pw,2),round(yy/ph,2)))
    print(B,mw,w,h,len(sp),sp[:3])
