#!/usr/bin/env python3
"""Unit 3 storyboard PDF v4 (row 9221 landed in the build: B035 locked take + B035.1 slot +5.6 s; same visuals as v3. v3 header: Hadi stamped visuals 2026-12-13 00:10: ONE set of comic images = collage pages only, Unit 1 v9 / Unit 2 v3 layout, 2x2 repeat removed; Unit 1 v9 / Unit 2 v1 recipe: A4 landscape 300 dpi, status page, 2x2 storyboard, timeline,
written description, strengths/weaknesses, appendices). usage: build_pdf_u03.py <panels_dir> <out.pdf> <ver>"""
import json, sys, os, math, textwrap
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'unit-01'))
import lettering as Lt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import place_u03 as PU
from PIL import Image, ImageDraw, ImageFont
fr, out, ver = sys.argv[1:4]
D = json.load(open(os.path.join(H, 'desc_v4.json'))); C = json.load(open(os.path.join(H, 'consolidation_v4.json'))); P = D['panels']
W, HH = 3508, 2480; MM = W / 297
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fnt = lambda s, b=False: ImageFont.truetype(FB if b else F, s)
mar, gut, strip = int(10 * MM), int(5 * MM), int(8 * MM); pw = (W - 2 * mar - gut) // 2; ph = int(pw * 9 / 16)
GREY, INK, RED = (105, 105, 105), (25, 25, 25), (185, 40, 40)
score = sum(i['weight'] * i['done'] for i in C['items']); mark = lambda d: '✓' if d >= 1 else ('◐' if d > 0 else '✗')
pages, LOG = [], []
def newp(): pg = Image.new('RGB', (W, HH), 'white'); return pg, ImageDraw.Draw(pg)
def header(d, t): d.text((mar, 36), f'Section Zero · Unit 3 · {ver} · {t}', font=fnt(40, True), fill=GREY)
# page 1: status
pg, d = newp(); header(d, 'status')
d.rounded_rectangle([mar, 110, W - mar, 520], 40, fill=(250, 244, 226), outline=(200, 160, 60), width=8)
d.text((mar + 60, 140), f"Consolidated: {score:.0f}%", font=fnt(150, True), fill=INK)
d.text((mar + 60, 340), f"99% est. {C['eta_final_est']}", font=fnt(50, True), fill=(120, 80, 10))
d.text((mar + 60, 425), C['cover_note'], font=fnt(36, True), fill=(30, 110, 50))
bx0, bx1 = mar + 1900, W - mar - 60
d.rounded_rectangle([bx0, 190, bx1, 290], 30, fill=(230, 225, 210)); d.rounded_rectangle([bx0, 190, bx0 + int((bx1 - bx0) * score / 100), 290], 30, fill=(214, 160, 40))
d.text((bx0, 315), 'B035 + B035.1: Ravi TTS takes of the LOCKED words (row 9221)', font=fnt(36, True), fill=(30, 110, 50))
d.text((bx0, 360), 'B035.1 motion: PROPOSED (picture holds) — Hadi taste call', font=fnt(36, True), fill=(190, 110, 20))
y = 570; d.text((mar, y), 'Checklist (weights add to 100)', font=fnt(54, True), fill=INK); y += 85
for k, it in enumerate(C['items']):
    cx = mar + (k % 2) * (W // 2 - mar // 2); cy = y + (k // 2) * 78; m = mark(it['done'])
    d.text((cx, cy), m, font=fnt(56, True), fill=(30, 130, 50) if m == '✓' else ((190, 130, 20) if m == '◐' else RED))
    d.text((cx + 80, cy + 6), f"{it['label']}  ({it['weight'] * it['done']:.0f}/{it['weight']})", font=fnt(44), fill=INK)
y += math.ceil(len(C['items']) / 2) * 78 + 40
d.rounded_rectangle([mar, y, W // 2 - 40, HH - 90], 24, outline=(150, 150, 150), width=4)
d.text((mar + 40, y + 30), "Version changes " + C.get('changes_title', ''), font=fnt(44, True), fill=INK); yy = y + 90
for c in C.get('changes', []):
    for i, l in enumerate(textwrap.wrap(c, 84)): d.text((mar + 40, yy), ('• ' if i == 0 else '   ') + l, font=fnt(27), fill=(50, 50, 50)); yy += 33
    yy += 5
yy += 12; d.text((mar + 40, yy), "What's left to 99% / 100%", font=fnt(44, True), fill=INK); yy += 66
for c in C['left']:
    for i, l in enumerate(textwrap.wrap(c, 84)): d.text((mar + 40, yy), ('• ' if i == 0 else '   ') + l, font=fnt(27), fill=(50, 50, 50)); yy += 33
    yy += 5
tx = W // 2 + 20; d.text((tx, y + 30), 'Transcript — LOCKED by Hadi 20:28 (screen s)', font=fnt(44, True), fill=INK); yy = y + 95
for b, v in D['beats'].items():
    owed = False
    txt = v['text'] + ('  [NEW beat · Ravi take]' if b == 'B035.1' else '') + ('  (s1 hinge)' if b == 'B036' else '')
    s = f"{v['t0']:6.1f}  {b}  {txt}"
    for i, l in enumerate(textwrap.wrap(s, 88)): d.text((tx + (0 if i == 0 else 40), yy), l, font=fnt(26), fill=RED if owed else (40, 40, 40)); yy += 31
    yy += 3
pages.append(pg)
# storyboard
def panel_at(pg, d, p, x, yv):
    im = Image.open(os.path.join(fr, (p.get('img') or f"p{p['panel']:02d}.jpg"))).convert('RGB').resize((pw, ph))
    log, _ = PU.place(im, p['balloons'], p['keepout'], band=p.get('band', 0.27)); LOG.append(f"P{p['panel']}: " + ' | '.join(log))
    pg.paste(im, (x, yv)); d.rectangle([x, yv, x + pw, yv + ph], outline=INK, width=7)
    n = p['note']
    tag = ' · hinge-in (Unit 2)' if n.startswith('hinge-in') else ' · hinge-out (Unit 3 ends)' if n.startswith('hinge-out') else \
          ' · NEW beat · motion PROPOSED' if n.startswith('NEW BEAT') else ''
    d.text((x + 4, yv + ph + 16), f"P{p['panel']} · {p['beat']} · spoken {p['t0']:.1f}–{p['t1']:.1f} s · frame {p['frame_t']:.1f}{tag}",
           font=fnt(40), fill=RED if 'owed' in tag.lower() else GREY)
def draw_timeline(d, ty):
    d.text((mar, ty), 'Unit 3 timeline (screen seconds): beats, speech, panel moments', font=fnt(48, True), fill=INK)
    x0, x1, T0, T1 = mar + 230, W - mar - 20, 121.0, 258.0; X = lambda t: x0 + (x1 - x0) * (t - T0) / (T1 - T0)
    rows = {'beats': ty + 110, 'speech': ty + 230, 'panels': ty + 360}
    for n, ry in rows.items(): d.text((mar, ry + 12), n, font=fnt(40, True), fill=GREY)
    for t in range(130, 258, 10): d.line([X(t), ty + 95, X(t), ty + 470], fill=(225, 225, 225), width=3); d.text((X(t) - 30, ty + 480), f"{t}s", font=fnt(32), fill=GREY)
    pal = [(238, 214, 170), (205, 225, 240)]
    for i, (b, v) in enumerate(D['beats'].items()):
        if b == 'B036': continue
        a, z = v['win']
        d.rectangle([X(a), rows['beats'], X(z), rows['beats'] + 80], fill=(250, 210, 210) if b == 'B035.1' else pal[i % 2], outline=(150, 150, 150), width=2)
        d.text((X(a) + 4, rows['beats'] + 22), b[1:], font=fnt(26, True), fill=INK)
        if b != 'B035.1': d.rectangle([X(a), rows['speech'], X(z), rows['speech'] + 60], fill=(120, 150, 110))
        else: d.rectangle([X(a) + (250.42 - a) * 0 , rows['speech'], X(z), rows['speech'] + 60], fill=(120, 150, 110))
    for p in P:
        d.polygon([(X(p['frame_t']), rows['panels']), (X(p['frame_t']) - 12, rows['panels'] + 26), (X(p['frame_t']) + 12, rows['panels'] + 26)], fill=INK)
        d.text((X(p['frame_t']) - 12, rows['panels'] + 32 + (int(str(p['panel']).rstrip('a')) % 2) * 34), str(p['panel']), font=fnt(26, True), fill=INK)
    for t in (124.26, 256.71):
        d.line([X(t), ty + 95, X(t), ty + 470], fill=RED, width=6)
    d.text((x0, ty + 540), 'Red lines: unit starts 124.3 s (after "You guessed it right.") · ends 256.7 s ("You guessed it again."). Pink box = new beat B035.1 (5.6 s slot 250.17–255.77, row 9221; picture holds, motion proposed).', font=fnt(32), fill=GREY)
def place_any(im, p, band, maxfrac=0.74):
    log, best = PU.place(im, p['balloons'], p['keepout'], band=band, maxfrac=maxfrac)
    return log, [c[2] for c in best]
import collage_u03_v4 as collage_u03
collage_u03.place_any = place_any; collage_u03.PW = pw
pages += collage_u03.pages(P, fr, newp, header, fnt, LOG, Lt)   # v3: ONE set of comic images (Unit 1 v9 layout), no 2x2 repeat
pg, d = newp(); header(d, 'timeline'); draw_timeline(d, 150)
ty = 860; d.text((mar, ty), 'Panels on the timeline (all spoken windows = ASR word times of the staged takes; P30 = new beat B035.1)', font=fnt(42, True), fill=INK); ty += 80
for k, p in enumerate(P):
    cx = mar + (k // 17) * ((W - 2 * mar) // 2); cy = ty + (k % 17) * 86
    owed = p.get('audio_owed'); col = RED if owed else INK
    d.text((cx, cy), f"P{str(p['panel']):<4}{p['beat']:<7} spoken {p['t0']:6.2f}–{p['t1']:6.2f} s  frame {p['frame_t']:5.1f} s" + ('  · audio owed' if owed else ''), font=fnt(32, True), fill=col)
    t = ' '.join(p['balloon_text']); t = t if len(t) < 84 else t[:81] + '…'
    d.text((cx + 40, cy + 40), '“' + t + '”', font=fnt(28), fill=(70, 70, 70))
pages.append(pg)
def textpage(title, items, hw=100, bw=112):
    pg, d = newp(); header(d, title); y = 120; d.text((mar, y), title, font=fnt(54, True), fill=INK); y += 100
    for head, body in items:
        need = 52 * len(textwrap.wrap(head, hw)) + 48 * len(textwrap.wrap(body, bw)) + 30
        if y + need > HH - 80: pages.append(pg); pg, d = newp(); header(d, title + ' (cont.)'); y = 120
        for l in textwrap.wrap(head, hw): d.text((mar, y), l, font=fnt(40, True), fill=INK); y += 52
        for l in textwrap.wrap(body, bw): d.text((mar + 50, y), l, font=fnt(37), fill=(45, 45, 45)); y += 48
        y += 30
    pages.append(pg)
textpage('Written description: what is said, and what moves while it is said',
         [(f"P{p['panel']} · {p['beat']} · spoken ~{p['t0']:.1f}–{p['t1']:.1f} s · frame {p['frame_t']:.1f} s   “{' '.join(p['balloon_text'])}”", ('AUDIO OWED: ' + p['audio_owed'] + '. ' if p.get('audio_owed') else '') + 'On screen / moving (our video): ' + p['moves']) for p in P])
sw = open(os.path.join(H, 'STRENGTHS_WEAKNESSES.md')).read().split('\n')
items, sec = [], ''
for l in sw:
    if l.startswith('## '): sec = l[3:]
    elif l[:1].isdigit() and '. ' in l[:4]:
        n, rest = l.split('. ', 1); rest = rest.replace('**', ''); h, _, b = rest.partition(' — ')
        items.append((f"{'PROTECT' if 'lands' in sec else 'WEAK'} {n}. {h}", b))
textpage('Strengths & weaknesses (seed for A/B later; default unchanged)', items)
A = json.load(open(os.path.join(H, 'appendix_v4.json')))
textpage('Appendix: B035.1 proposal, ALT, boundary, sources, clock, score', [(a[0], a[1]) for a in A] +
         [("Score", '; '.join(f"{mark(i['done'])} {i['label']} {i['weight'] * i['done']:.0f}/{i['weight']} ({i['evidence']})" for i in C['items']) + f". Total {score:.0f}%.")])
pages[0].save(out, save_all=True, append_images=pages[1:], resolution=300)
print('\n'.join(LOG)); print(len(pages), 'pages', f'score {score:.0f}')
