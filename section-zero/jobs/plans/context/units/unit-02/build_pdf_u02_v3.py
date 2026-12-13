#!/usr/bin/env python3
"""Unit 2 storyboard PDF (Unit 1 v9 recipe: A4 landscape 300 dpi, status page, 2x2 storyboard, timeline,
written description, appendices). usage: build_pdf_u02.py <panels_dir> <out.pdf> <ver>"""
import json, sys, os, math, textwrap
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'unit-01'))
import lettering as Lt
from PIL import Image, ImageDraw, ImageFont
fr, out, ver = sys.argv[1:4]
D = json.load(open(os.path.join(H, 'desc_v3.json'))); C = json.load(open(os.path.join(H, 'consolidation_v3.json'))); P = D['panels']
def place_any(im, p, band, maxfrac=0.74):
    """Unit 1 lettering.place in the still top band; if the top band is blocked (P23: tag, counter, galleon and boats),
    fall back to the still empty felt band named in the panel's 'low_band' (y0, y1 panel fractions), same placer."""
    try:
        return Lt.place(im, p['balloons'], p['keepout'], band=band, maxfrac=maxfrac)
    except SystemExit:
        if 'low_band' not in p: raise
        w, h = im.size; y0, y1 = p['low_band']
        log0, b0 = Lt.place(im, p['balloons'][:1], p['keepout'], band=band, maxfrac=maxfrac)   # first balloon: top band
        sub = im.crop((0, int(y0 * h), w, int(y1 * h)))
        log, boxes = Lt.place(sub, p['balloons'][1:], [], band=1.0, maxfrac=maxfrac, area_max=0.20 / (y1 - y0))  # second: low still band
        im.paste(sub, (0, int(y0 * h)))
        boxes = list(b0) + [(a, b + int(y0 * h), c, e + int(y0 * h)) for (a, b, c, e) in boxes]; log = log0 + log
        return ['balloon 2 in low still band'] + log, boxes
W, HH = 3508, 2480; MM = W / 297
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fnt = lambda s, b=False: ImageFont.truetype(FB if b else F, s)
mar, gut, strip = int(10 * MM), int(5 * MM), int(8 * MM); pw = (W - 2 * mar - gut) // 2; ph = int(pw * 9 / 16)
GREY, INK = (105, 105, 105), (25, 25, 25)
score = sum(i['weight'] * i['done'] for i in C['items']); mark = lambda d: '✓' if d >= 1 else ('◐' if d > 0 else '✗')
pages, LOG = [], []
def newp(): pg = Image.new('RGB', (W, HH), 'white'); return pg, ImageDraw.Draw(pg)
def header(d, t): d.text((mar, 36), f'Section Zero · Unit 2 · {ver} · {t}', font=fnt(40, True), fill=GREY)
# page 1
pg, d = newp(); header(d, 'status')
d.rounded_rectangle([mar, 110, W - mar, 520], 40, fill=(250, 244, 226), outline=(200, 160, 60), width=8)
d.text((mar + 60, 140), f"Consolidated: {score:.0f}%", font=fnt(150, True), fill=INK)
d.text((mar + 60, 340), C['eta_final_est'], font=fnt(46, True), fill=(120, 80, 10))   # honest headline, no hard-coded 99%
d.text((mar + 60, 425), C['cover_note'], font=fnt(40, True), fill=(30, 110, 50))
bx0, bx1 = mar + 1900, W - mar - 60
d.rounded_rectangle([bx0, 190, bx1, 290], 30, fill=(230, 225, 210)); d.rounded_rectangle([bx0, 190, bx0 + int((bx1 - bx0) * score / 100), 290], 30, fill=(214, 160, 40))
y = 570; d.text((mar, y), 'Checklist (weights add to 100)', font=fnt(54, True), fill=INK); y += 85
for k, it in enumerate(C['items']):
    cx = mar + (k % 2) * (W // 2 - mar // 2); cy = y + (k // 2) * 78; m = mark(it['done'])
    d.text((cx, cy), m, font=fnt(56, True), fill=(30, 130, 50) if m == '✓' else ((190, 130, 20) if m == '◐' else (180, 40, 40)))
    d.text((cx + 80, cy + 6), f"{it['label']}  ({it['weight'] * it['done']:.0f}/{it['weight']})", font=fnt(44), fill=INK)
y += 5 * 78 + 40
d.rounded_rectangle([mar, y, W // 2 - 40, HH - 90], 24, outline=(150, 150, 150), width=4)
d.text((mar + 40, y + 30), "Version changes " + C.get('changes_title', ''), font=fnt(44, True), fill=INK); yy = y + 90
for c in C.get('changes', []):
    for i, l in enumerate(textwrap.wrap(c, 82)): d.text((mar + 40, yy), ('• ' if i == 0 else '   ') + l, font=fnt(28), fill=(50, 50, 50)); yy += 35
    yy += 6
yy += 14; d.text((mar + 40, yy), "What's left to 99% / 100%", font=fnt(44, True), fill=INK); yy += 70
for c in C['left']:
    for i, l in enumerate(textwrap.wrap(c, 82)): d.text((mar + 40, yy), ('• ' if i == 0 else '   ') + l, font=fnt(28), fill=(50, 50, 50)); yy += 35
    yy += 8
tx = W // 2 + 20; d.text((tx, y + 30), 'Transcript — LOCKED 19:19 + B019 fix 23:02 (screen s)', font=fnt(44, True), fill=INK); yy = y + 100
for b, v in D['beats'].items():
    txt = v['text'] + {'B015': '  [arithmetic line locked; audio owed row 8954]', 'B019': '  ["by one property" Hadi 23:02; audio owed row 10092]'}.get(b, '')
    s = f"{v['t0']:6.1f}  {b}  {txt}"
    for i, l in enumerate(textwrap.wrap(s, 82)): d.text((tx + (0 if i == 0 else 40), yy), l, font=fnt(29), fill=(40, 40, 40)); yy += 36
    yy += 6
pages.append(pg)
# storyboard
def panel_at(pg, d, p, x, yv):
    im = Image.open(os.path.join(fr, p.get('img', f"p{p['panel']:02d}.jpg"))).convert('RGB').resize((pw, ph))
    log, _ = place_any(im, p, p.get('band', 0.27)); LOG.append(f"P{p['panel']}: " + ' | '.join(log))
    pg.paste(im, (x, yv)); d.rectangle([x, yv, x + pw, yv + ph], outline=INK, width=7)
    owed = ' · AUDIO OWED (row 8954)' if p.get('audio_owed') else ''
    tag = {'hinge-in (Unit 1 last line)': ' · hinge-in (Unit 1)', 'hinge-out (last line of Unit 2)': ' · hinge-out (Unit 2 ends)'}.get(p['note'], ' · LOCKED line, audio swap 8954' if 'LOCKED' in p['note'] else '')
    d.text((x + 4, yv + ph + 16), f"P{p['panel']} · {p['beat']} · spoken {p['t0']:.2f}–{p['t1']:.2f} s · frame {p['frame_t']:.1f} s{tag}{owed}", font=fnt(42), fill=GREY)
def draw_timeline(d, ty):
    d.text((mar, ty), 'Unit 2 timeline (screen seconds): beats, speech, panel moments', font=fnt(48, True), fill=INK)
    x0, x1, T0, T1 = mar + 230, W - mar - 20, 38.0, 126.0; X = lambda t: x0 + (x1 - x0) * (t - T0) / (T1 - T0)
    rows = {'beats': ty + 110, 'speech': ty + 230, 'panels': ty + 360}
    for n, ry in rows.items(): d.text((mar, ry + 12), n, font=fnt(40, True), fill=GREY)
    for t in range(40, 127, 10): d.line([X(t), ty + 95, X(t), ty + 470], fill=(225, 225, 225), width=3); d.text((X(t) - 25, ty + 480), f"{t}s", font=fnt(34), fill=GREY)
    pal = [(238, 214, 170), (205, 225, 240)]
    for i, (b, v) in enumerate(D['beats'].items()):
        a, z = v['win']; z = min(z, 125.3) if b == 'B021' else z
        if b == 'B021': z = 125.3
        d.rectangle([X(a), rows['beats'], X(z), rows['beats'] + 80], fill=pal[i % 2], outline=(150, 150, 150), width=2)
        d.text((X(a) + 6, rows['beats'] + 22), b[1:], font=fnt(30, True), fill=INK)
        d.rectangle([X(a), rows['speech'], X(z if b == 'B021' else v['t1']), rows['speech'] + 60], fill=(120, 150, 110))
    d.rectangle([X(81.0), rows['speech'], X(83.4), rows['speech'] + 60], outline=(200, 40, 40), width=6)
    d.rectangle([X(109.55), rows['speech'], X(113.87), rows['speech'] + 60], outline=(200, 40, 40), width=6)
    for p in P:
        d.polygon([(X(p['frame_t']), rows['panels']), (X(p['frame_t']) - 14, rows['panels'] + 28), (X(p['frame_t']) + 14, rows['panels'] + 28)], fill=INK)
        d.text((X(p['frame_t']) - 12, rows['panels'] + 34 + (p['panel'] % 2) * 34), str(p['panel']), font=fnt(28, True), fill=INK)
    for t, lab in ((40.1, 'unit starts 40.1'), (125.3, 'ends ~125.3')):
        d.line([X(t), ty + 95, X(t), ty + 470], fill=(200, 40, 40), width=6)
import collage_u02
collage_u02.place_any = place_any; collage_u02.PW = pw
pages += collage_u02.pages(P, fr, newp, header, fnt, LOG, Lt)   # v3: ONE set of comic images (Unit 1 v9 layout), no 2x2 repeat
pg, d = newp(); header(d, 'timeline'); draw_timeline(d, 160)
ty = 820; d.text((mar, ty), 'Panels on the timeline (red boxes above = locked words whose take is owed: P14 row 8954, P23 row 10092)', font=fnt(44, True), fill=INK); ty += 90
for k, p in enumerate(P):
    cx = mar + (k // 13) * ((W - 2 * mar) // 2); cy = ty + (k % 13) * 104
    owed = '  · audio owed' if p.get('audio_owed') else ''
    d.text((cx, cy), f"P{p['panel']:<3} {p['beat']}  spoken {p['t0']:6.2f}–{p['t1']:6.2f} s  frame {p['frame_t']:5.1f} s{owed}", font=fnt(36, True), fill=INK)
    t = ' '.join(p['balloon_text']); t = t if len(t) < 78 else t[:75] + '…'
    d.text((cx + 40, cy + 46), '“' + t + '”', font=fnt(32), fill=(70, 70, 70))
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
         [(f"P{p['panel']} · {p['beat']} · spoken {p['t0']:.2f}–{p['t1']:.2f} s ({p.get('clock', 'clip split')}) · frame {p['frame_t']:.1f} s   “{' '.join(p['balloon_text'])}”", ('AUDIO OWED: ' + p['audio_owed'] + '. ' if p.get('audio_owed') else '') + 'On screen / moving (our video): ' + p['moves']) for p in P])
sw = open(os.path.join(H, 'STRENGTHS_WEAKNESSES.md')).read().split('\n')
items, sec = [], ''
for l in sw:
    if l.startswith('## '): sec = l[3:]
    elif l[:2].strip('.').isdigit() or (l[:1].isdigit() and '. ' in l[:4]):
        n, rest = l.split('. ', 1); rest = rest.replace('**', ''); h, _, b = rest.partition(' — ')
        items.append((f"{'PROTECT' if 'lands' in sec else 'WEAK'} {n}. {h}", b))
textpage('Strengths & weaknesses (seed for A/B later; default unchanged)', items)
app = [("1. Boundary", "Agreed by Hadi 18:59 EST: opens after the Unit 1 hinge \"Let's try the simplest thing.\" (P1, shown small as hinge-in) on \"One number for every word.\" and runs through B020; ends on B021 sentence 1 \"You guessed it right.\" (P25). Unit 3 starts with \"You can add one more number…\" and the camera lift — excluded."),
 ("2. Transcript", "LOCKED by Hadi 19:19 EST (TRANSCRIPT_v1.md), including the B015 arithmetic line after the \"twice\" sentence. 23:02 EST Hadi default fix at the visual stamp: B019 \"by size\" becomes \"by one property\" (one property pairs with one aspect of meaning; sets up B020 size + era and B059 many properties). The current recap-voice-19 take still says \"by size\": new take + retime = row 10092; the P23 balloon already shows the locked words. Balloons are lettered by code from it. The current video audio for B015 (Ravi placeholder take, ends 80.99 s) does not yet say the arithmetic line: audio/JSON swap is row 8954; P14 shows the 81.0–83.4 s slot where it lands."),
 ("3. Variants (B wordings on staging, not default)", "B016 \"But we could choose the numbers more carefully…\"; B018 \"…Either move changes what we're saying about size.\"; B020 \"What else could we add to represent the galleon's size and era independently?\" Each gets its own A/B panel row once Unit 2 is at 100%."),
 ("4. Sources", "Frames: our player (capture2.py, scene work/alt-wt root + fragments b006-010/b011-015/b016-020/b021-025), rendered 19:10–19:17 EST, groundtruth/v1/INDEX.csv. Speech windows: ASR word timings (faster-whisper small.en, groundtruth/ASR_WORDS.json) on the exact clips the scene plays, screen = clip start (audio[] time[0]) + word time; one clock per groundtruth/CLOCK_TABLE.md (film = cut + 2.145 s). Comic: Unit 1 recipe, prompts in PROMPTS.md, frame as only input; P7 reuses P6 (frames pixel-identical). v2: 17 panels regenerated from their own frame (PROMPTS.md v2), then grade_v2.py (frame colour transfer, frame rim, frame teal ink, frame patches for book corner, P8 rule arm, P19 marker). v3: felt_v3.py restores plain felt from the frame on P5/P10/P12/P13/P14/P23 (no invented specks, dot band or glow) and patches the P5 galleon and P13 anything labels from the frame, re-inked. Noema credit: see desc_v3.json merge_credit."),
 ("5. Score", '; '.join(f"{mark(i['done'])} {i['label']} {i['weight'] * i['done']:.0f}/{i['weight']}" for i in C['items']) + f". Total {score:.0f}%.")]
textpage('Appendix: boundary, transcript, variants, sources, score', app)
pages[0].save(out, save_all=True, append_images=pages[1:], resolution=300)
print('\n'.join(LOG)); print(len(pages), 'pages', f'score {score:.0f}')
