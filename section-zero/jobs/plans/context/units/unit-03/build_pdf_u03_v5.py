#!/usr/bin/env python3
"""Unit 3 storyboard PDF v5 (U234-99 2026-12-13: live v97 mixed-mode clock + beat-local offsets; P23->P22 and P28->P27 merged (show-once); P30 = live held frame; noema/fresh items read from noema_status.json / fresh_status.json). v4 header: (row 9221 landed in the build: B035 locked take + B035.1 slot +5.6 s; same visuals as v3. v3 header: Hadi stamped visuals 2026-12-13 00:10: ONE set of comic images = collage pages only, Unit 1 v9 / Unit 2 v3 layout, 2x2 repeat removed; Unit 1 v9 / Unit 2 v1 recipe: A4 landscape 300 dpi, status page, 2x2 storyboard, timeline,
written description, strengths/weaknesses, appendices). usage: build_pdf_u03.py <panels_dir> <out.pdf> <ver>"""
import json, sys, os, math, textwrap
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'unit-01'))
import lettering as Lt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import place_u03 as PU
from PIL import Image, ImageDraw, ImageFont
fr, out, ver = sys.argv[1:4]
D = json.load(open(os.path.join(H, 'desc_v5.json'))); C = json.load(open(os.path.join(H, 'consolidation_v5.json'))); P = D['panels']
def _st(fn):
    f = os.path.join(H, fn)
    return json.load(open(f)) if os.path.exists(f) else None
for _id, _fn, _pending in (('noema', 'noema_status.json', 'pending: noema_status.json not filled yet (Ravi fills after r-331 deadline)'),
                           ('fresh_check', 'fresh_status.json', 'pending: fresh_status.json not filled yet (Ravi spawns a fresh worker on v5)')):
    _s = _st(_fn); _it = [i for i in C['items'] if i['id'] == _id][0]
    _it['done'] = float(_s['done']) if _s else 0.0; _it['evidence'] = (_s.get('evidence', '') if _s else _pending)
left_extra = [i['label'] + ' (' + i['evidence'] + ')' for i in C['items'] if i['id'] in ('noema', 'fresh_check') and i['done'] < 1]
C['left'] = left_extra + C['left']
W, HH = 3508, 2480; MM = W / 297
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fnt = lambda s, b=False: ImageFont.truetype(FB if b else F, s)
mar, gut, strip = int(10 * MM), int(5 * MM), int(8 * MM); pw = (W - 2 * mar - gut) // 2; ph = int(pw * 9 / 16)
GREY, INK, RED = (105, 105, 105), (25, 25, 25), (185, 40, 40)
sys.path.insert(0, os.path.join(H, '..')) if 'H' in dir() else None
from visual_gate import gate as _vg
_GP = [dict(p, panel=int(str(p['panel']).rstrip('a')) * 10 + (1 if str(p['panel']).endswith('a') else 0)) for p in D['panels']]
GATE_OK, GATE = _vg(_GP, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'panels_v5'), fresh=None)
raw_score = sum(i['weight'] * i['done'] for i in C['items']); score = raw_score if GATE_OK else min(raw_score, 79)  # 80% gate: every panel has an actual visual (Hadi 00:23)
mark = lambda d: '✓' if d >= 1 else ('◐' if d > 0 else '✗')
pages, LOG = [], []
UA = [p for p in P if p['panel'] == 2][0]['t0']; UB = [p for p in P if p['panel'] == 31][0]['t1']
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
gx = bx0 + int((bx1 - bx0) * 0.80); d.line([gx, 172, gx, 308], fill=INK, width=8); d.text((gx - 150, 140), '80% visual gate', font=fnt(30, True), fill=INK)
d.text((bx0, 318), ('80%% gate PASS: %d/%d panels have a visual' % (len(_GP), len(_GP))) if GATE_OK else ('80%% gate FAIL (capped 79): %s' % GATE['fails']), font=fnt(30, True), fill=(30, 110, 50) if GATE_OK else RED)
d.text((bx0, 358), 'B035/B035.1: Ravi takes, locked words', font=fnt(30, True), fill=(30, 110, 50))
d.text((bx0, 398), 'B035.1: frozen, then tag slides home', font=fnt(30, True), fill=(190, 110, 20))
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
assert yy < HH - 100, "page 1 'What's left' overflows its box"
tx = W // 2 + 20; d.text((tx, y + 30), 'Transcript LOCKED · live v97 mixed · s, +beat-local', font=fnt(42, True), fill=INK); yy = y + 95
for b, v in D['beats'].items():
    owed = False
    txt = v['text'] + ('  [NEW beat · Ravi take]' if b == 'B035.1' else '') + ('  (s1 hinge)' if b == 'B036' else '')
    s = f"{v['speech'][0]:6.1f} {v['beat_local'][0]:+.2f}  {b}  {txt}"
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
    d.text((x + 4, yv + ph + 16), f"P{p['panel']} · {p['beat']} · live {p['t0']:.1f}–{p['t1']:.1f} s · beat-local {p['beat_local'][0]:+.2f}{tag}",
           font=fnt(40), fill=RED if 'owed' in tag.lower() else GREY)
def draw_timeline(d, ty):
    d.text((mar, ty), 'Unit 3 timeline (screen seconds): beats, speech, panel moments', font=fnt(48, True), fill=INK)
    x0, x1, T0, T1 = mar + 230, W - mar - 20, 130.0, 267.0; X = lambda t: x0 + (x1 - x0) * (t - T0) / (T1 - T0)
    rows = {'beats': ty + 110, 'speech': ty + 230, 'panels': ty + 360}
    for n, ry in rows.items(): d.text((mar, ry + 12), n, font=fnt(40, True), fill=GREY)
    for t in range(130, 267, 10): d.line([X(t), ty + 95, X(t), ty + 470], fill=(225, 225, 225), width=3); d.text((X(t) - 30, ty + 480), f"{t}s", font=fnt(32), fill=GREY)
    pal = [(238, 214, 170), (205, 225, 240)]
    for i, (b, v) in enumerate(D['beats'].items()):
        if b == 'B036': continue
        a, z = v['win']; sa, sz = v['speech']
        d.rectangle([X(a), rows['beats'], X(z), rows['beats'] + 80], fill=(250, 210, 210) if b == 'B035.1' else pal[i % 2], outline=(150, 150, 150), width=2)
        d.text((X(a) + 4, rows['beats'] + 22), b[1:], font=fnt(26, True), fill=INK)
        d.rectangle([X(sa), rows['speech'], X(sz), rows['speech'] + 60], fill=(120, 150, 110))
    for p in P:
        fx = p['frame_live']
        d.polygon([(X(fx), rows['panels']), (X(fx) - 12, rows['panels'] + 26), (X(fx) + 12, rows['panels'] + 26)], fill=INK)
        d.text((X(fx) - 12, rows['panels'] + 32 + (int(str(p['panel']).rstrip('a')) % 2) * 34), str(p['panel']), font=fnt(26, True), fill=INK)
    for t in (UA, UB):
        d.line([X(t), ty + 95, X(t), ty + 470], fill=RED, width=6)
    cap = (f'Clock: live v97 (12f52f4b), mixed mode. Red lines: unit speech starts {UA:.1f} s ("You can add one more number…") · ends {UB:.1f} s ("You guessed it again.").',
           'Pink box = B035.1 window 258.92–264.52 s (picture frozen 255.97–261.57 s). Green = speech (ASR word times).')
    for k, l in enumerate(cap):
        assert d.textlength(l, font=fnt(32)) < W - x0 - 60, 'timeline caption too wide'
        d.text((x0, ty + 540 + k * 42), l, font=fnt(32), fill=GREY)
def place_any(im, p, band, maxfrac=0.74):
    log, best = PU.place(im, p['balloons'], p['keepout'], band=band, maxfrac=maxfrac)
    return log, [c[2] for c in best]
import collage_u03_v5 as collage_u03
collage_u03.place_any = place_any; collage_u03.PW = pw
pages += collage_u03.pages(P, fr, newp, header, fnt, LOG, Lt)   # v3: ONE set of comic images (Unit 1 v9 layout), no 2x2 repeat
pg, d = newp(); header(d, 'timeline'); draw_timeline(d, 150)
ty = 860; d.text((mar, ty), 'Panels on the timeline (live v97 mixed mode, ASR word times; beat-local = onset − live beat start; P23→P22, P28→P27 merged)', font=fnt(42, True), fill=INK); ty += 80
for k, p in enumerate(P):
    cx = mar + (k // 16) * ((W - 2 * mar) // 2); cy = ty + (k % 16) * 86
    owed = p.get('audio_owed'); col = RED if owed else INK
    d.text((cx, cy), f"P{str(p['panel']):<4}{p['beat']:<10} live {p['t0']:6.2f}–{p['t1']:6.2f} s  beat-local {p['beat_local'][0]:+6.2f}–{p['beat_local'][1]:+6.2f}", font=fnt(32, True), fill=col)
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
def _bl(p):
    n = p.get('asr_notes')
    return ' LIVE AUDIO vs LOCKED (ASR, beat ' + p['beat'] + ', this line): ' + '; '.join(n) + '.' if n else ''
textpage('Written description: what is said (live v97, mixed mode), and what moves while it is said',
         [(f"P{p['panel']} · {p['beat']} · live {p['t0']:.2f}–{p['t1']:.2f} s · beat-local {p['beat_local'][0]:+.2f}–{p['beat_local'][1]:+.2f} s ({', '.join(p['clips'])})   “{' '.join(p['balloon_text'])}”",
           'On screen / moving (our video): ' + p['moves'] + (' [' + p['merged'] + ']' if p.get('merged') else '') + _bl(p)
           + ('   ▶ SEPARATE NOTE — ' + p['proposal'] if p.get('proposal') else '')) for p in P])
textpage('Live audio check (v97 mixed mode): clips, speech span, beat-local onset, ASR vs locked, overlaps',
         [(f"{b} · window {v['win'][0]:.2f}–{v['win'][1]:.2f} · speech {v['speech'][0]:.2f}–{v['speech'][1]:.2f} (beat-local {v['beat_local'][0]:+.2f}) · {', '.join(c + '/' + vv for c, vv in zip(v['clips'], v['voice']))}",
           'ASR: ' + v['asr'] + '  ⇒ vs locked: ' + '; '.join(v['asr_vs_locked'])) for b, v in D['beats'].items()] +
         [('Overlaps (file span t0+dur > next t0)', '; '.join(f"{o['prev']} -> {o['next']}: files overlap {o['file_overlap']:.3f} s, speech gap {o['speech_gap']:.3f} s" for o in D['overlaps']) or 'none')])
sw = open(os.path.join(H, 'STRENGTHS_WEAKNESSES_v5.md')).read().split('\n')
items, sec = [], ''
for l in sw:
    if l.startswith('## '): sec = l[3:]
    elif l[:1].isdigit() and '. ' in l[:4]:
        n, rest = l.split('. ', 1); rest = rest.replace('**', ''); h, _, b = rest.partition(' — ')
        items.append((f"{'PROTECT' if 'lands' in sec else 'WEAK'} {n}. {h}", b))
textpage('Strengths & weaknesses (seed for A/B later; default unchanged)', items)
A = json.load(open(os.path.join(H, 'appendix_v5.json')))
textpage('Appendix: B035.1 proposal, ALT, boundary, sources, clock, score', [(a[0], a[1]) for a in A] +
         [("Score", '; '.join(f"{mark(i['done'])} {i['label']} {i['weight'] * i['done']:.0f}/{i['weight']} ({i['evidence']})" for i in C['items']) + f". Total {score:.0f}%.")])
pages[0].save(out, save_all=True, append_images=pages[1:], resolution=300)
print('\n'.join(LOG)); print(len(pages), 'pages', f'score {score:.0f}')
