#!/usr/bin/env python3
"""PUBLIC EDITION builder (U04-RELEASE-0344; clean rebuild ESC-U04-CLEAN-0420, 2026-12-14): same code as build_pdf_u04_v7.py, internal pages dropped (status, live check, PROPOSED, strengths/weaknesses, appendix) and baked production annotations stripped by SAN() (no beat ids, no live timings, no NEW VISUAL / TARGET / film-defect / Film-today notes, no timeline); story and panels identical to approved v7.
Unit 4 storyboard PDF (copied from unit-03/build_pdf_u03.py as of ~21:05; Unit 1 v9 / Unit 2 v1 recipe: A4 landscape
300 dpi, status page, 2x2 storyboard, timeline, written description, strengths/weaknesses, PROPOSED motion, appendices).
Balloons: Unit 1 lettering (LETTERING_STANDARD) placed by code in still-background zones (place_zones below).
usage: build_pdf_u04_v7.py <panels_dir> <out.pdf> <ver>
v6 (2026-12-13 16:xx EST, UPDF-99-U04 v6): clock = live v97 (12f52f4b) MIXED mode + beat-local offsets; noema/fresh
items read from noema_status.json / fresh_status.json (Ravi fills them, then re-runs the same command); split-balloon
reading order left-to-right / top-to-bottom (Unit 1 v9); live film check page; drawn balloon text written to
balloons_drawn_v6.json for transcript_check_u04.py.
v7 (2026-12-13 22:xx EST, UPDF-99-U04-V7): panels_v7 (fix_tags_v7.py: houseboat plate 62 px left on P8-P11/P13-P17 so
'houseboat' is whole; P7-P9 long arrows recoloured to the frame teal), desc_v7/consolidation_v7, fresh item from
fresh_status_v7.json, VISUAL STORY / WHY IT WORKS pages + panel-by-panel pages (each panel thumbnail beside its own
'## P<n>' visual description) from VISUAL_NARRATION_v7.md, narration gate on page 1; balloons_drawn_v7.json."""
import json, sys, os, math, textwrap
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'unit-01'))
import lettering as Lt
from PIL import Image, ImageDraw, ImageFont
fr, out, ver = sys.argv[1:4]
D = json.load(open(os.path.join(H, 'desc_v7.json'))); C = json.load(open(os.path.join(H, 'consolidation_v7.json')))
def _status(fn, default):
    f = os.path.join(H, fn)
    return json.load(open(f)) if os.path.exists(f) else default
for it in C['items']:  # Ravi-owned items: read at build time so one re-run picks up his verdicts
    if it['id'] == 'noema':
        st = _status('noema_status.json', {'done': 0.0, 'evidence': 'pending: Noema cross-check (r-331)'}); it['done'] = float(st['done']); it['evidence'] = st['evidence']
    if it['id'] == 'fresh_check':
        st = _status('fresh_status_v7.json', {'done': 0.0, 'evidence': 'pending: fresh check of v7 (changed panels P7-P11, P13-P17, page 1, narration)'}); it['done'] = float(st['done']); it['evidence'] = st['evidence']
C['eta_final_est'] = C['eta_final_est'] if _status('fresh_status_v7.json', {}).get('done', 0) >= 1 else 'left: fresh check v7 + Hadi 1%'
C['left'] = [l for l in C['left'] if not (l.startswith('[noema]') and _status('noema_status.json', {}).get('done', 0) >= 1)
             and not (l.startswith('[fresh]') and _status('fresh_status_v7.json', {}).get('done', 0) >= 1)]

import re as _rs
def SAN(t):
    t = t or ''
    # ESC-U04-CLEAN-0420: baked production annotations are internal tracking.
    t = _rs.sub(r"\s*\([^()]*(?:Noema|desc_noema|row \d|rows \d|staging|commit|fresh_check|film defect|crop evidence)[^()]*\)", "", t)
    t = _rs.sub(r"\s*TARGET:[^.]*\.", "", t)
    t = _rs.sub(r"\s*PROPOSED[^.]*\.", "", t)
    t = _rs.sub(r"\s*This panel's plates never overlapped\.", "", t)
    t = _rs.sub(r"\s*These dashes are faint[^.]*\.", "", t)
    t = _rs.sub(r"\s*Composition from ChatGPT's cut[^.]*\.", "", t)
    t = _rs.sub(r"\s*\(v\d[^()]*\)", "", t)
    t = _rs.sub(r"\s*v\d+:[^.]*\.", "", t)
    t = _rs.sub(r" in v\d+,", ",", t)
    t = _rs.sub(r"\s*[—-]\s*Noema's note", "", t)
    # headings: beat id + live/beat-local timings out, story title kept
    t = _rs.sub(r"\*\*B\d+ · [\d.]+–[\d.]+ s · ([a-z])", lambda m: '**' + m.group(1).upper(), t)
    t = _rs.sub(r"(## P\d+ — )B\d+ · (?:beat-local )?[+\d.]+–[\d.]+ s · ", r"\1", t)
    t = t.replace(', NEW VISUAL)', ')').replace(' (NEW VISUAL)', '').replace('NEW VISUAL ', '')
    # body beat references -> story words
    for a, b in [("arrives in B040", "arrives in the next moment"), ("arrives during B040", "arrives with the next line"), ("end of the beat", "end of the line"),
                 ("camera drop in B036 is", "camera drop is"),
                 ("B037 and B038 then teach", "The next two moments then teach"),
                 ("flower in B039 turns", "flower turns"),
                 ("photo in B040 plants", "photo plants"),
                 ("search in B041 hands", "search hands"),
                 ("ease in B042 answers", "ease answers"),
                 ("From B043 on the toys", "From there the toys"),
                 ("B045 to B047 rehearse", "The next moments rehearse"),
                 ("computer in B048 is", "computer is"),
                 (" at about +1.0 s", ""),
                 ("before the beat ends", "before the line ends"),
                 ("Near the end of the beat", "Near the end of the line"),
                 ("late in the beat", "late in the line")]:
        t = t.replace(a, b)
    t = _rs.sub(r"\bB0\d\d(?:–B0\d\d)?\b", "this moment", t)  # fallback: no beat id survives
    t = t.replace('live v97 (12f52f4b), mixed mode', "our film's clock (Muse version)").replace('live v97 (12f52f4b)', "our film's clock")
    t = _rs.sub(r"film fix row \d+", "", t)
    t = _rs.sub(r"staging muse/sz-next", "our build", t)
    return _rs.sub(r"  +", " ", t).strip()

sys.path.insert(0, os.path.join(H, '..')); import visual_gate as VG; P = D['panels']
if os.environ.get('ONLY'): P = [p for p in P if str(p['panel']) in os.environ['ONLY'].split(',')]
W, HH = 3508, 2480; MM = W / 297
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fnt = lambda s, b=False: ImageFont.truetype(FB if b else F, s)
mar, gut, strip = int(10 * MM), int(5 * MM), int(8 * MM); pw = (W - 2 * mar - gut) // 2; ph = int(pw * 9 / 16)
GREY, INK, RED = (105, 105, 105), (25, 25, 25), (185, 40, 40)
NARR_MD = os.path.join(H, 'VISUAL_NARRATION_v7.md'); NARR = SAN(open(NARR_MD).read())
GATE_OK, GATE = VG.gate(P, fr); raw_score = sum(i['weight'] * i['done'] for i in C['items']); score = VG.capped(raw_score, GATE_OK); score, NARR_OK, NARR_R = VG.narration_capped(score, os.path.join(H, 'unit-04-storyboard-v7.pdf')); mark = lambda d: '✓' if d >= 1 else ('◐' if d > 0 else '✗')
pages, LOG = [], []
def newp(): pg = Image.new('RGB', (W, HH), 'white'); return pg, ImageDraw.Draw(pg)
def header(d, t):
    h = f'Section Zero · Unit 4 · {ver} · {t}'
    while d.textlength(h, font=fnt(40, True)) > W - 2 * mar: h = h.rstrip('…')[:-1].rstrip() + '…'
    d.text((mar, 36), h, font=fnt(40, True), fill=GREY)
# page 1: status
pg, d = newp(); header(d, 'status')
d.rounded_rectangle([mar, 110, W - mar, 556], 40, fill=(250, 244, 226), outline=(200, 160, 60), width=8)
d.text((mar + 60, 140), f"Consolidated: {score:g}%", font=fnt(150, True), fill=INK)
d.text((mar + 60, 340), f"{C['eta_final_est']}", font=fnt(50, True), fill=(120, 80, 10))
d.text((mar + 60, 425), C['cover_note'], font=fnt(36, True), fill=(30, 110, 50))
d.text((mar + 60, 468), ('80% GATE PASS — every panel has a visual · 2x2, each image once' if GATE_OK else f'80% GATE FAIL (capped 79): {GATE["fails"]}'), font=fnt(30, True), fill=(30, 60, 150) if GATE_OK else RED)
d.text((mar + 60, 503), 'PANELS v7 by code: houseboat tag whole; P7-P9 coracle ray green, fans teal', font=fnt(27, True), fill=(30, 60, 150))
bx0, bx1 = mar + 1900, W - mar - 60
d.rounded_rectangle([bx0, 190, bx1, 290], 30, fill=(230, 225, 210)); d.rounded_rectangle([bx0, 190, bx0 + int((bx1 - bx0) * score / 100), 290], 30, fill=(214, 160, 40))
d.text((bx0, 315), 'CLOCK: live v97 (12f52f4b), mixed mode · + beat-local offsets', font=fnt(36, True), fill=RED)
d.text((bx0, 360), 'STAMPED by Hadi 02:46 (v4) · v7 consolidation', font=fnt(36, True), fill=RED)
d.text((bx0, 405), ('NARRATION GATE PASS' if NARR_OK else 'NARRATION GATE FAIL (capped 79)') + f": panel descriptions {NARR_R.get('panels_described', '?')}/{NARR_R.get('panels', '?')} + VISUAL STORY", font=fnt(28, True), fill=(30, 110, 50) if NARR_OK else RED)
y = 585; d.text((mar, y), 'Checklist (weights add to 100)', font=fnt(54, True), fill=INK); y += 85
for k, it in enumerate(C['items']):
    cx = mar + (k % 2) * (W // 2 - mar // 2); cy = y + (k // 2) * 78; m = mark(it['done'])
    d.text((cx, cy), m, font=fnt(56, True), fill=(30, 130, 50) if m == '✓' else ((190, 130, 20) if m == '◐' else RED))
    d.text((cx + 80, cy + 6), f"{it['label']}  ({it['weight'] * it['done']:.0f}/{it['weight']})", font=fnt(44), fill=INK)
y += math.ceil(len(C['items']) / 2) * 78 + 40
d.rounded_rectangle([mar, y, W // 2 - 40, HH - 90], 24, outline=(150, 150, 150), width=4)
d.text((mar + 40, y + 30), "What changed v6 → v7", font=fnt(44, True), fill=(30, 60, 150)); yy = y + 95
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
        for B in (Lt.B_MAIN, 48, 46, 44, 42):  # 42 px = the LETTERING_STANDARD floor (10 pt), last resort (fresh v10 P13)
            for mw in (0.62, 0.52, 0.44, 0.36, 0.30, 0.25, 0.21, 0.185, 0.17, 0.16, 0.14, 0.75, 0.88):
                L = Lt.layout(text, mw * iw, B); w, h = int(L['w']), int(L['h'])
                if w > 0.9 * iw: continue
                for yy in range(8, ih - h - 8, 8):
                    if best and yy >= best[1]: break
                    for xx in range(8, iw - w - 8, 8):
                        if not free(max(0, xx - pad), max(0, yy - pad), min(iw - 1, xx + w + pad), min(ih - 1, yy + h + pad)): continue  # fresh check v4: >=5 px clearance from frame content
                        fb = (xx / iw, yy / ih, (xx + w) / iw, (yy + h) / ih)
                        _m = COMIC.get('kom', 14) / iw; _mh = COMIC.get('kom', 14) / ih  # fresh v11: drawn scallops reach ~14 px past the layout box, so keep-outs are tested against the drawn outline
                        if any(Lt.overlap((fb[0] - _m, fb[1] - _mh, fb[2] + _m, fb[3] + _mh), k) for k in keepout): continue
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
LETTERED, BOXES, COMIC, DRAWN, OUTBOX = {}, {}, {}, {}, {}
OUTP = {7: 'both', 8: 'both', 9: 'both', 10: 'both', 13: 'both', 17: 'b2'}  # fresh v13: P7-P10 single lines covered the sharp tray front rim (free_below let them); no free spot on the art, so they sit below the panel
OUTW = {7: 0.9, 8: 0.9, 9: 0.9, 10: 0.9}  # one-line width for single below-panel sentences (P7/P8 are a bottom row)  # balloons that break the frame (drawn below the panel)
GT = lambda p: p.get('occ_path') or os.path.join(H, 'groundtruth', 'v1', f"p{p.get('occ_frame', p['panel']):02d}.jpg")
def panel_at(pg, d, p, x, yv):
    im = Image.open(os.path.join(fr, p['img'])).convert('RGB').resize((pw, ph))
    COMIC['path'] = os.path.join(fr, p['img'])
    COMIC['free_order'] = p.get('free_order', False); COMIC['ban1'] = p.get('ban1', []) or ([(int(im.size[0] * 0.5), 0, im.size[0], im.size[1])] if p["panel"] in (12, 13, 14, 16) else [])  # P17: authored split, balloon 1 may sit top-right (order 1 top-right, 2 below passed fresh_check_v9);  # v6 reading order (Noema NOEMA_XCHECK_U04.md): ban zone for balloon 1 so the split reads left-to-right / top-to-bottom; result verified per panel in build_v6.log
    COMIC['new'] = p.get('visual') == 'new'  # restored v6 fix (fresh_check_v9: was swallowed by the comment)
    OUT = None  # v6b (fresh_check_v9 P17): stamped art has no clear spot for the authored 2nd sentence at the 42 px floor (measured: widest free column 288 px vs 303 px balloon), so it breaks the frame and sits BELOW the panel, never on the art
    COMIC['kom'] = 0 if p['panel'] == 17 else 14  # P17 b1 measured 7.2-8.8 native without the outline margin (fresh v10/v11)
    if OUTP.get(p['panel']) == 'b2': OUT = [p['balloons'][1]]; p = dict(p, balloons=[p['balloons'][0]], words=len(p['balloons'][0].split()))
    elif OUTP.get(p['panel']) == 'both': OUT = list(p['balloons']); p = dict(p, balloons=[], words=0)  # P13 (fresh v11): no spot on the art clears every plaque by 6 native px; both balloons sit below the panel, read left then right
    base = im.copy(); tries = [p['balloons']]
    if len(p['balloons']) == 2 and p['words'] <= 20 and p['panel'] != 17: tries.append([' '.join(p['balloons'])])
    if len(p['balloons']) == 2 and p['panel'] != 17:  # v6: other split points (P17 keeps its authored sentence split, fresh_check_v9) of the same words, so a left-to-right / top-to-bottom order can be found (P17)
        w = ' '.join(p['balloons']).replace('… …', ' ').split(); c = sorted(range(3, len(w) - 2), key=lambda i: max(len(' '.join(w[:i])), len(' '.join(w[i:]))))
        for k in c[:8]: tries.append([' '.join(w[:k]) + '…', '…' + ' '.join(w[k:])])
    if len(p['balloons']) == 1:  # LETTERING_STANDARD linked balloons: split one long sentence at a comma / middle, joined by "…"
        w = p['balloons'][0].split(); c = [i + 1 for i, t in enumerate(w[:-1]) if t.endswith(',')] + sorted(set(range(2, len(w) - 1)) - set(i + 1 for i, t in enumerate(w[:-1]) if t.endswith(',')), key=lambda i: max(len(' '.join(w[:i])), len(' '.join(w[i:]))))  # fresh v10: comma (phrase) splits first, never mid-phrase when a comma split fits
        for k in c[:6]: tries.append([' '.join(w[:k]) + '…', '…' + ' '.join(w[k:])])  # v6: more split points so a left-to-right / top-to-bottom order can be found
    for i, bl in enumerate(tries):
        im = base.copy()
        try: lg = place_zones(im, bl, p['keepout'], GT(p), free_below=p.get('free_below'), pad=p.get('pad', 5)); lg = ([] if i == 0 else [f'variant {i}: {bl}']) + lg; break
        except SystemExit as e:
            if i == len(tries) - 1: raise
    BOXES[p['panel']] = BOXES.get('_last', []); LOG.append(f"P{p['panel']}: " + ' | '.join(lg))
    LETTERED[p['panel']] = (im.copy(), BOXES.get(p['panel'], [])); DRAWN[p['panel']] = dict(beat=p['beat'], balloons=list(bl), boxes=[list(map(int, b)) for b in BOXES.get(p['panel'], [])])
    if OUT:
        DRAWN[p['panel']]['outside_panel'] = []
        for j, t in enumerate(OUT):
            Lo = Lt.layout(t, OUTW.get(p['panel'], 0.34 if len(OUT) == 1 else 0.44) * pw, 44)
            ox = x + pw - int(Lo['w']) if (len(OUT) == 1 or j == 1) else x; oy = yv + ph + 74  # fresh v12: >= 8 page px below the caption
            Lt.draw(pg, Lo, ox, oy); bx = (ox, oy, ox + int(Lo['w']), oy + int(Lo['h']))
            OUTBOX[p['panel']] = bx if p['panel'] not in OUTBOX else (min(OUTBOX[p['panel']][0], bx[0]), oy, max(OUTBOX[p['panel']][2], bx[2]), max(OUTBOX[p['panel']][3], bx[3]))
            DRAWN[p['panel']]['balloons'].append(t); DRAWN[p['panel']]['outside_panel'].append([t, [ox - x, oy - yv, bx[2] - x, bx[3] - yv]])
            LOG[-1] += f" | balloon {j + 1 + len(p['balloons'])} OUTSIDE the panel (below), B 44px, {int(Lo['w'])}x{int(Lo['h'])} page px"
    pg.paste(im, (x, yv)); d.rectangle([x, yv, x + pw, yv + ph], outline=INK, width=7)
    n = p['note']
    tag = ' · hinge-in (Unit 3)' if n.startswith('hinge-in') else ' · hinge into Unit 5' if n.startswith('hinge-out') else ''
    d.text((x + 4, yv + ph + 16), f"P{p['panel']}{tag}", font=fnt(32), fill=GREY)
def draw_timeline(d, ty):
    d.text((mar, ty), 'Unit 4 timeline — our film\'s clock (Muse version), seconds: beats, speech, panel moments', font=fnt(48, True), fill=INK)
    x0, x1, T0, T1 = mar + 230, W - mar - 20, 263.0, 336.0; X = lambda t: x0 + (x1 - x0) * (t - T0) / (T1 - T0)
    rows = {'beats': ty + 110, 'speech': ty + 230, 'panels': ty + 360}
    for n, ry in rows.items(): d.text((mar, ry + 12), n, font=fnt(40, True), fill=GREY)
    for t in range(265, 336, 5): d.line([X(t), ty + 95, X(t), ty + 470], fill=(225, 225, 225), width=3); d.text((X(t) - 30, ty + 480), f"{t}s", font=fnt(32), fill=GREY)
    pal = [(238, 214, 170), (205, 225, 240)]
    for i, (b, v) in enumerate(D['beats'].items()):
        a, z = v['win']
        d.rectangle([X(a), rows['beats'], X(z), rows['beats'] + 80], fill=(250, 210, 210) if v.get('heard_mismatch') else pal[i % 2], outline=(150, 150, 150), width=2)
        d.text((X(a) + 4, rows['beats'] + 22), b[1:], font=fnt(26, True), fill=INK)
        d.rectangle([X(v['t0']), rows['speech'], X(v['t1']), rows['speech'] + 60], fill=(120, 150, 110))
        if v.get('heard_mismatch'): d.rectangle([X(v['t0']), rows['speech'], X(v['t1']), rows['speech'] + 60], outline=RED, width=6)
    for p in P:
        d.polygon([(X(p['frame_t']), rows['panels']), (X(p['frame_t']) - 12, rows['panels'] + 26), (X(p['frame_t']) + 12, rows['panels'] + 26)], fill=INK)
        d.text((X(p['frame_t']) - 12, rows['panels'] + 32 + (p['panel'] % 2) * 34), str(p['panel']), font=fnt(26, True), fill=INK)
    for t in D['red_lines']: d.line([X(t), ty + 95, X(t), ty + 470], fill=RED, width=6)
    import textwrap
    for li, ln in enumerate(textwrap.wrap(SAN(D['timeline_note']), 150)): d.text((x0, ty + 540 + li * 40), ln, font=fnt(30), fill=GREY)
    if 0: d.text((x0, ty + 540), 'Red lines: unit speech starts 251.4 s (after "You guessed it again." 250.3–251.1) · ends 310.8 s ("…another way."). Pink beat / red outline = AUDIO OWED (old take). B043 281.6–287.1 s = black skeleton card in film (P11/P12 NEW VISUAL).', font=fnt(30), fill=GREY)
top = 120 + (HH - 120 - 2 * (ph + strip) - gut) // 2 - 60
npg = math.ceil(len(P) / 4); tl_done = False
for s in range(0, len(P), 4):
    pg, d = newp(); header(d, f'storyboard {s // 4 + 1}/{npg}'); chunk = P[s:s + 4]
    ex = 190 if any(q['panel'] in OUTP for q in chunk[:2]) and len(chunk) > 2 else 0  # room under a top-row panel whose balloons sit below it
    for k, p in enumerate(chunk): panel_at(pg, d, p, mar + (k % 2) * (pw + gut), top + (k // 2) * (ph + strip + gut + ex))
    if len(chunk) <= 2: tl_done = True  # ESC-U04-CLEAN-0420: timeline (beat windows, live clock) dropped
    pages.append(pg)
if not tl_done:
    pg, d = newp(); header(d, 'timeline'); draw_timeline(d, 300); pages.append(pg)
def textpage(title, items, hw=100, bw=112):
    pg, d = newp(); header(d, title); y = 120
    for _l in textwrap.wrap(title, 88): d.text((mar, y), _l, font=fnt(54, True), fill=INK); y += 70
    y += 30
    for head, body in items:
        need = 52 * len(textwrap.wrap(head, hw)) + 48 * len(textwrap.wrap(body, bw)) + 30
        if y + need > HH - 80: pages.append(pg); pg, d = newp(); header(d, title + ' (cont.)'); y = 120
        for l in textwrap.wrap(head, hw): d.text((mar, y), l, font=fnt(40, True), fill=INK); y += 52
        for l in textwrap.wrap(body, bw): d.text((mar + 50, y), l, font=fnt(37), fill=(45, 45, 45)); y += 48
        y += 30
    pages.append(pg)
textpage('Written description: what is said, and what moves while it is said',
         [(f"P{p['panel']}   “{' '.join(p['balloon_text'])}”", SAN(p['moves'])) for p in P])
_cut0=len(pages); textpage('Live film check (v97 12f52f4b, mixed mode): heard words vs locked, clip spans, overlaps (film defects are recorded, not hidden)', D['live_check'])
textpage('PROPOSED motion — one idea per beat (NOT in the video; for Hadi, sourced)',
         [(f"{b} · live {v['t0']:.1f}–{v['t1']:.1f} s · “{v['text']}”", 'PROPOSED: ' + v['proposed'] + '  [src: ' + v['proposed_src'] + ']') for b, v in D['beats'].items()])
sw = open(os.path.join(H, 'STRENGTHS_WEAKNESSES.md')).read().split('\n')
items, sec = [], ''
for l in sw:
    if l.startswith('## '): sec = l[3:]
    elif l[:1].isdigit() and '. ' in l[:4]:
        n, rest = l.split('. ', 1); rest = rest.replace('**', ''); h, _, b = rest.partition(' — ')
        items.append((f"{'PROTECT' if 'lands' in sec else 'WEAK'} {n}. {h}", b))
textpage('Strengths & weaknesses (seed for A/B later; default unchanged)', items)

_cut1=len(pages)
# ---- v7: Visual narration (VISUAL_NARRATION_STANDARD, Hadi 21:41/21:48) ----
import re as _re
def _section(name):
    m = _re.search(r'(?ms)^# ' + name + r'\s*\n(.*?)(?=^# )', NARR + '\n# END\n'); return m.group(1).strip() if m else ''
def narr_pages(title, text):
    paras = [q.strip().replace('\n', ' ') for q in text.split('\n\n') if q.strip()]
    items = []
    for q in paras:
        m = _re.match(r'\*\*(.+?)\*\*\s*(.*)', q)
        items.append((m.group(1), m.group(2)) if m else ('', q))
    textpage(title, items)
narr_pages('VISUAL STORY — what the camera and every asset do, moment by moment', _section('VISUAL STORY'))
narr_pages('WHY IT WORKS — how the picture complements the words', _section('WHY IT WORKS'))
PB = {}
for m in _re.finditer(r'(?ms)^## P(\d+)\s*(.*?)\n(.*?)(?=^#|\Z)', NARR): PB[int(m.group(1))] = (m.group(2).strip().lstrip('—').strip(), m.group(3).strip().replace('\n', ' '))
tw, th = 1300, 731
for s0 in range(0, len(P), 3):
    pg, d = newp(); header(d, f'panel by panel {s0 // 3 + 1}/{math.ceil(len(P) / 3)} — each still with its written visual description beside it')
    for k, p in enumerate(P[s0:s0 + 3]):
        yv = 140 + k * (th + 40); n = p['panel']
        im = Image.open(os.path.join(fr, p['img'])).convert('RGB').resize((tw, th)); pg.paste(im, (mar, yv)); d.rectangle([mar, yv, mar + tw, yv + th], outline=INK, width=4)
        d.text((mar + 14, yv + 10), f'P{n}', font=fnt(48, True), fill=(255, 255, 255), stroke_width=4, stroke_fill=INK)
        hd, body = PB.get(n, ('', 'MISSING'))
        tx0 = mar + tw + 60; yy = yv
        for l in textwrap.wrap(f'P{n} — ' + hd, 66): d.text((tx0, yy), l, font=fnt(42, True), fill=INK); yy += 50
        yy += 10
        for l in textwrap.wrap(body, 74): d.text((tx0, yy), l, font=fnt(40), fill=(45, 45, 45)); yy += 52
    pages.append(pg)
_cut2=len(pages)
A = json.load(open(os.path.join(H, 'appendix_v6.json')))
textpage('Appendix: boundary, sources, clock, conventions, score', [(a[0], a[1]) for a in A] +
         [("80% gate (visual_gate.py)", ('PASS' if GATE_OK else 'FAIL') + ': ' + '; '.join(f"P{n} {v} {st}" + (' FAIL ' + ', '.join(w) if w else '') for n, v, st, w in GATE['rows'])), ("Score", '; '.join(f"{mark(i['done'])} {i['label']} {i['weight'] * i['done']:.1f}/{i['weight']} ({i['evidence']})" for i in C['items']) + f". Raw {raw_score:.1f}%; gate {'pass' if GATE_OK else 'FAIL → capped 79'}; total {score:.1f}%.")])
pages = pages[1:_cut0] + pages[_cut1:_cut2]
pages[0].save(out, save_all=True, append_images=pages[1:], resolution=300)
print('\n'.join(LOG)); print('gate', GATE_OK, GATE['fails']); print(len(pages), 'pages', f'raw {raw_score:.1f} score {score:.1f}')
