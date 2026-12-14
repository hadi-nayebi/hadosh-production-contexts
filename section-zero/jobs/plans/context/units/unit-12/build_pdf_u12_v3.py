#!/usr/bin/env python3
"""Unit 12 storyboard PDF v3 (fwd0213-1214 prep, row 21888: desc_v2 + panels_v3, P13 BANK-first overlay; run only after row 34065 assets land + sha256 match RENDER_A). (shape of Unit 3 v3 / Unit 4 v3: A4 landscape 300 dpi, page-1 status with score/ETA/changes/left,
2x2 storyboard with each comic image ONCE, timeline, written description, appendix incl. visual_gate rows).
usage: build_pdf_u13.py <out.pdf> <ver> <fresh_check.md>"""
import json, sys, os, math, textwrap, re
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..')); import visual_gate as VG
out, ver, fresh = sys.argv[1:4]
D = json.load(open(os.path.join(H, 'desc_v2.json'))); C = json.load(open(os.path.join(H, 'consolidation_v3.json'))); P = D['panels']
fr = os.path.join(H, 'panels_v3')
for _p in P:  # fwd0223: gate reads p['img'] exact; v3 panels are .png for 6 stems, desc_v2 names .jpg
    _stem = os.path.splitext(_p['img'])[0]
    for _e in ('.png', '.jpg', '.jpeg'):
        if os.path.exists(os.path.join(fr, _stem + _e)): _p['img'] = _stem + _e; break
W, HH = 3508, 2480; MM = W / 297
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fnt = lambda s, b=False: ImageFont.truetype(FB if b else F, s)
mar, gut, strip = int(10 * MM), int(5 * MM), int(8 * MM); pw = (W - 2 * mar - gut) // 2; ph = int(pw * 9 / 16)
GREY, INK, RED, BLUE = (105, 105, 105), (25, 25, 25), (185, 40, 40), (30, 60, 150)
GATE_OK, GATE = VG.gate(P, fr, fresh=fresh); raw = sum(i['weight'] * i['done'] for i in C['items']); score = VG.capped(raw, GATE_OK)
mark = lambda d: '✓' if d >= 1 else ('◐' if d > 0 else '✗')
pages = []
def newp(): pg = Image.new('RGB', (W, HH), 'white'); return pg, ImageDraw.Draw(pg)
def header(d, t): d.text((mar, 36), f'Section Zero · Unit 12 · Attention · {ver} · {t}', font=fnt(40, True), fill=GREY)
pg, d = newp(); header(d, 'status')
d.rounded_rectangle([mar, 110, W - mar, 520], 40, fill=(250, 244, 226), outline=(200, 160, 60), width=8)
d.text((mar + 60, 140), f"Consolidated: {score:.0f}%", font=fnt(150, True), fill=INK)
d.text((mar + 60, 340), f"99% est. {C['eta_final_est']}", font=fnt(46, True), fill=(120, 80, 10))
d.text((mar + 60, 420), C['cover_note'], font=fnt(34, True), fill=(30, 110, 50))
d.text((mar + 60, 468), ('80% GATE (actual visuals, Hadi 00:23): PASS — all 17 panels NEW VISUAL, fresh-check CONFIRMED, each image once' if GATE_OK else
        f"80% GATE FAIL (capped 79): " + '; '.join(f"P{n}: {', '.join(w)}" for n, w in GATE['fails'])[:150]), font=fnt(30, True), fill=BLUE if GATE_OK else RED)
bx0, bx1 = mar + 1900, W - mar - 60
d.rounded_rectangle([bx0, 190, bx1, 290], 30, fill=(230, 225, 210)); d.rounded_rectangle([bx0, 190, bx0 + int((bx1 - bx0) * score / 100), 290], 30, fill=(214, 160, 40))
y = 570; d.text((mar, y), 'Checklist (weights add to 100)', font=fnt(54, True), fill=INK); y += 85
for i in C['items']:
    d.text((mar, y), f"{mark(i['done'])}  {i['label']}  ({i['weight']}, {int(i['done']*100)}%)", font=fnt(40, True), fill=INK); y += 52
    for l in textwrap.wrap(i['evidence'], 150)[:2]: d.text((mar + 70, y), l, font=fnt(32), fill=(70, 70, 70)); y += 40
    y += 8
y += 20; d.text((mar, y), 'What changed v2 → v3', font=fnt(46, True), fill=INK); y += 62
for l in C['changes']:
    for k, w in enumerate(textwrap.wrap(l, 160)): d.text((mar + 40, y), ('• ' if k == 0 else '  ') + w, font=fnt(32), fill=(45, 45, 45)); y += 42
y += 16; d.text((mar, y), 'Left to 99%', font=fnt(46, True), fill=INK); y += 62
for l in C['left']:
    for k, w in enumerate(textwrap.wrap(l, 160)): d.text((mar + 40, y), ('• ' if k == 0 else '  ') + w, font=fnt(34), fill=(45, 45, 45)); y += 44
pages.append(pg)
def panel_at(pg, d, p, x, yv):
    stem = os.path.splitext(p['img'])[0]
    cand = [os.path.join(fr, stem + e) for e in ('.png', '.jpg', '.jpeg') if os.path.exists(os.path.join(fr, stem + e))]
    assert cand, f"panel image missing: {stem} in {fr}"
    im = Image.open(cand[0]).convert('RGB').resize((pw, ph))
    if p['panel'] == 13:  # main0135 stamp: BANK is first-read label, vault door second
        dd = ImageDraw.Draw(im); dd.rounded_rectangle([40, 40, 560, 220], 36, fill=(250, 244, 226), outline=(160, 110, 20), width=10)
        dd.text((90, 70), 'BANK', font=fnt(120, True), fill=(90, 60, 10))
    pg.paste(im, (x, yv))
    d.rectangle([x, yv, x + pw, yv + ph], outline=BLUE, width=12)
    sil = ' · silent' if not p['balloons'] else ''
    d.text((x + 4, yv + ph + 16), f"P{p['panel']} · {p['beat']} · est. {p['t0']:.1f}–{p['t1']:.1f} s (unit clock){sil} · NEW VISUAL (not yet in film)", font=fnt(32, True), fill=BLUE)
top = 120 + (HH - 120 - 2 * (ph + strip) - gut) // 2 - 60
npg = math.ceil(len(P) / 4)
for s in range(0, len(P), 4):
    pg, d = newp(); header(d, f'storyboard {s // 4 + 1}/{npg}')
    for k, p in enumerate(P[s:s + 4]): panel_at(pg, d, p, mar + (k % 2) * (pw + gut), top + (k // 2) * (ph + strip + gut))
    pages.append(pg)
# timeline on the last storyboard page if room, else own page
pg, d = (pages[-1], ImageDraw.Draw(pages[-1])) if len(P) % 4 in (1, 2) else newp()
ty = top + ph + strip + gut + 60 if len(P) % 4 in (1, 2) else 300
x0, x1, T1 = mar + 230, W - mar - 20, max(v['t1'] for v in D['beats'].values()) + 1; X = lambda t: x0 + (x1 - x0) * t / T1
d.text((mar, ty), 'Unit 12 timeline (estimated unit seconds: STANDARDS min beat = syl/5.1/0.75 — no audio yet; staging row TX-U12-LOCK 12810)', font=fnt(48, True), fill=INK)
rb, rs, rp = ty + 110, ty + 230, ty + 360
for n, ry in (('beats', rb), ('speech', rs), ('panels', rp)): d.text((mar, ry + 12), n, font=fnt(40, True), fill=GREY)
for t in range(0, int(T1), 5): d.line([X(t), ty + 95, X(t), ty + 470], fill=(225, 225, 225), width=3); d.text((X(t) - 20, ty + 480), f"{t}s", font=fnt(30), fill=GREY)
for i, (b, v) in enumerate(D['beats'].items()):
    d.rectangle([X(v['t0']), rb, X(v['t1']), rb + 80], fill=[(238, 214, 170), (205, 225, 240)][i % 2], outline=(150, 150, 150), width=2)
    d.text((X(v['t0']) + 4, rb + 22), b[1:], font=fnt(24, True), fill=INK)
    if v['syl']: d.rectangle([X(v['t0']), rs, X(v['t1']), rs + 60], fill=(120, 150, 110))
for p in P:
    d.polygon([(X(p['frame_t']), rp), (X(p['frame_t']) - 12, rp + 26), (X(p['frame_t']) + 12, rp + 26)], fill=INK)
    d.text((X(p['frame_t']) - 12, rp + 32 + (p['panel'] % 2) * 34), str(p['panel']), font=fnt(26, True), fill=INK)
if pg is not pages[-1]: header(d, 'timeline'); pages.append(pg)
def textpage(title, items, hw=100, bw=112):
    pg, d = newp(); header(d, title[:60]); y = 120; d.text((mar, y), title, font=fnt(50, True), fill=INK); y += 100
    for head, body in items:
        need = 52 * len(textwrap.wrap(head, hw)) + 48 * len(textwrap.wrap(body, bw)) + 30
        if y + need > HH - 80: pages.append(pg); pg, d = newp(); header(d, title[:50] + ' (cont.)'); y = 120
        for l in textwrap.wrap(head, hw): d.text((mar, y), l, font=fnt(40, True), fill=INK); y += 52
        for l in textwrap.wrap(body, bw): d.text((mar + 50, y), l, font=fnt(37), fill=(45, 45, 45)); y += 48
        y += 30
    pages.append(pg)

# VISUAL NARRATION pages (L-680: score>=80 only once narration is RENDERED in the PDF, not just sidecar)
_narr = open(os.path.join(H, 'VISUAL_NARRATION_v2.md'), encoding='utf-8').read()
def _sec(head, stops):
    i = _narr.upper().find(head); j = min([k for k in (_narr.upper().find(s, i+len(head)) for s in stops) if k > 0] or [len(_narr)])
    return _narr[i+len(head):j].strip().lstrip('#').strip()
textpage('VISUAL STORY — Unit 12 visual narration (VISUAL_NARRATION_v2.md)', [('VISUAL STORY', _sec('VISUAL STORY', ['WHY IT WORKS'])), ('WHY IT WORKS', _sec('WHY IT WORKS', ['APPENDIX']))])
_panels = []
for _m in re.finditer(r'(?m)^## (P\d+[^\n]*)\n(.*?)(?=^## P\d+|\Z)', _narr, re.S):
    _panels.append((_m.group(1).strip(), ' '.join(_m.group(2).split())))
assert len(_panels) == 17, f'narration panel blocks {len(_panels)} != 17'
textpage('Visual narration — per-panel description (VISUAL_NARRATION_v2.md appendix)', _panels)
textpage('Written description: every locked line, its estimated time, and what moves meanwhile (all NEW VISUAL design)',
         [(f"P{p['panel']} · {p['beat']} · est. {p['t0']:.1f}–{p['t1']:.1f} s   “{' '.join(p['balloon_text']) or '(silent)'}”", p['moves'] + '  [src: ' + p['src'] + ']') for p in P])
SW = open(os.path.join(H, 'STRENGTHS_WEAKNESSES.md')).read().split('\n'); cur = None; sw = []
for l in SW:
    if l.startswith('## '): cur = l[3:]
    elif l.startswith('- ') and cur: sw.append((cur, l[2:]))
textpage('Strengths and weaknesses (v2)', sw)
A = json.load(open(os.path.join(H, 'appendix_v1.json')))
textpage('Appendix: boundary, sources, clock, standards, gate, score', [(a[0], a[1]) for a in A] +
         [("80% gate (visual_gate.py, fresh=" + os.path.basename(fresh) + ")", ('PASS' if GATE_OK else 'FAIL') + ': ' + '; '.join(f"P{n} {v} {st}" + (' FAIL ' + ', '.join(w) if w else '') for n, v, st, w in GATE['rows'])),
          ("Score", '; '.join(f"{mark(i['done'])} {i['label']} {i['weight']}×{i['done']}" for i in C['items']) + f" = raw {raw:.1f} → shown {score:.1f}")])
pages[0].save(out, save_all=True, append_images=pages[1:], resolution=300)
print('gate', GATE_OK, GATE['fails']); print(len(pages), 'pages', f'raw {raw:.1f} score {score:.1f}')
