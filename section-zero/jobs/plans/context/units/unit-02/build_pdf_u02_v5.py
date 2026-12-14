#!/usr/bin/env python3
"""Unit 2 storyboard PDF v5 (UPDF-U02-TWICE-V5 row 27177: NEW VISUAL twice token P8-P14; base v4 UPDF-99-U02-1600, 2026-12-13; clock = live v97 (12f52f4b) mixed mode + beat-local offsets;
noema/fresh items read from noema_status.json / fresh_status.json so Ravi can rebuild in one command). Unit 1 v9 recipe: A4 landscape 300 dpi, status page, 2x2 storyboard, timeline,
written description, appendices). usage: build_pdf_u02.py <panels_dir> <out.pdf> <ver>"""
import json, sys, os, math, textwrap
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'unit-01'))
import lettering as Lt
from PIL import Image, ImageDraw, ImageFont
fr, out, ver = sys.argv[1:4]
D = json.load(open(os.path.join(H, 'desc_v5.json'))); C = json.load(open(os.path.join(H, 'consolidation_v5.json'))); P = D['panels']
for it in C['items']:   # placeholders filled by Ravi after the build (brief items 3/4)
    if isinstance(it['done'], str):
        st = json.load(open(os.path.join(H, it['done']))); it['done'] = float(st['done']); it['evidence'] = st['evidence']
ST = {i['id']: i for i in C['items']}
C['left'] = ([] if ST['fresh_check']['done'] >= 1 else ['Fresh panel check of the 7 NEW VISUAL panels P8–P14 (different fresh worker): token readable, between 4 and 8, never on a word card, pulse/link/dim as described.']) + \
            ([] if ST['noema']['done'] >= 1 else ['Noema cross-check: ' + ST['noema']['evidence']]) + \
            ["Hadi's last 1% (approve, or name what to change)",
             "Film items, not PDF blockers (Appendix 6): Hadi clone takes for B015/B019 (live is Ravi's voice); B010 ASR hears 'in' for 'and'; B020 ASR hears 'galleon' for 'galleon's'; live visual cues drift ahead of the voice from about 1:24 (the beat-local re-compartment fixes this)."]
lab = lambda p: p.get('label', f"P{p['panel']}" + (' NEW VISUAL' if p.get('new_visual') else ''))
sys.path.insert(0, os.path.join(H, '..')); import visual_gate as VG
for p in P: p.setdefault('visual', 'frame')
GATE_OK, GATE = VG.gate(P, fr)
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
raw_score = sum(i['weight'] * i['done'] for i in C['items']); score = VG.capped(raw_score, GATE_OK); mark = lambda d: '✓' if d >= 1 else ('◐' if d > 0 else '✗')
pages, LOG = [], []
def newp(): pg = Image.new('RGB', (W, HH), 'white'); return pg, ImageDraw.Draw(pg)
def header(d, t): d.text((mar, 36), f'Section Zero · Unit 2 · {ver} · {t}', font=fnt(40, True), fill=GREY)
# page 1
pg, d = newp(); header(d, 'status')
d.rounded_rectangle([mar, 110, W - mar, 520], 40, fill=(250, 244, 226), outline=(200, 160, 60), width=8)
d.text((mar + 60, 140), f"Consolidated: {score:.0f}%", font=fnt(150, True), fill=INK)
C['eta_final_est'] = ("Every non-Hadi item done: only Hadi's last 1% remains" if raw_score >= 99 - 1e-6 else "Open before Hadi's 1%: " + '; '.join(f"{i['label']} (+{i['weight'] * (1 - i['done']):.1f})" for i in C['items'] if i['done'] < 1 and i['id'] != 'approval'))
d.text((mar + 60, 340), textwrap.shorten(C['eta_final_est'], 110), font=fnt(46, True), fill=(120, 80, 10))   # honest headline, computed
d.text((mar + 60, 470), ('visual_gate PASS: every panel has an actual visual, each image once · ' if GATE_OK else f'visual_gate FAIL (capped 79): {GATE["fails"]} · ') + 'clock: ' + C['clock'], font=fnt(30, True), fill=(30, 60, 150) if GATE_OK else (180, 40, 40))
d.text((mar + 60, 410), C['cover_note'], font=fnt(40, True), fill=(30, 110, 50))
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
tx = W // 2 + 20; d.text((tx, y + 30), 'Transcript — LOCKED (live v97 mixed s, +beat-local onset)', font=fnt(44, True), fill=INK); yy = y + 100
for b, v in D['beats'].items():
    txt = v['text'] + {'B015': '  [Ravi take live; Hadi clone owed]', 'B019': '  ["by one property": Ravi take live; Hadi clone owed]'}.get(b, '')
    s = f"{v['t0']:6.1f} ({v['onset_local']:+.2f})  {b}  {txt}"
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
    d.text((x + 4, yv + ph + 16), f"{lab(p)} · {p['beat']} · spoken {p['t0']:.2f}–{p['t1']:.2f} s · frame {p['frame_t']:.1f} s{tag}{owed}", font=fnt(42), fill=GREY)
def draw_timeline(d, ty):
    d.text((mar, ty), 'Unit 2 timeline (screen seconds): beats, speech, panel moments', font=fnt(48, True), fill=INK)
    x0, x1, T0, T1 = mar + 230, W - mar - 20, 38.0, 135.0; X = lambda t: x0 + (x1 - x0) * (t - T0) / (T1 - T0)
    rows = {'beats': ty + 110, 'speech': ty + 230, 'panels': ty + 360}
    for n, ry in rows.items(): d.text((mar, ry + 12), n, font=fnt(40, True), fill=GREY)
    for t in range(40, 136, 10): d.line([X(t), ty + 95, X(t), ty + 470], fill=(225, 225, 225), width=3); d.text((X(t) - 25, ty + 480), f"{t}s", font=fnt(34), fill=GREY)
    pal = [(238, 214, 170), (205, 225, 240)]
    for i, (b, v) in enumerate(D['beats'].items()):
        a, z = v['win']
        if b == 'B021': z = 133.3
        d.rectangle([X(a), rows['beats'], X(z), rows['beats'] + 80], fill=pal[i % 2], outline=(150, 150, 150), width=2)
        d.text((X(a) + 6, rows['beats'] + 22), b[1:], font=fnt(30, True), fill=INK)
        d.rectangle([X(a), rows['speech'], X(z if b == 'B021' else v['t1']), rows['speech'] + 60], fill=(120, 150, 110))
    for b in ('B015', 'B019'):   # Ravi-voice lines (Hadi clone owed): blue outline
        v = D['beats'][b]; d.rectangle([X(v['t0']), rows['speech'], X(v['t1']), rows['speech'] + 60], outline=(40, 80, 200), width=6)
    for p in P:
        d.polygon([(X(p['frame_t']), rows['panels']), (X(p['frame_t']) - 14, rows['panels'] + 28), (X(p['frame_t']) + 14, rows['panels'] + 28)], fill=INK)
        d.text((X(p['frame_t']) - 12, rows['panels'] + 34 + (p['panel'] % 2) * 34), lab(p)[1:], font=fnt(28, True), fill=INK)
    for t, _l in ((40.1, 'unit starts 40.1'), (133.3, 'ends ~133.3')):
        d.line([X(t), ty + 95, X(t), ty + 470], fill=(200, 40, 40), width=6)
import collage_u02
collage_u02.place_any = place_any; collage_u02.PW = pw
collage_u02.PAGES = [   # big panel placed so reading order stays P-order (big left = first panel, big right = third)
                     ('B009-B011 · one number per word', [1, 2, 3, 4, 5], 3),
                     ('B012-B014 · what numbers alone say', [6, 8, 9, 10, 11], 9),
                     ('B015-B016 · twice belongs to the numbers', [12, 13, 14, 15, 16], 12),
                     ('B017-B018 · the era question, size moves', [17, 18, 19, 20, 21], 19),
                     ('B019-B021 · one aspect of meaning', [22, 23, 24, 25, 26], 22)]
_tag, _short = collage_u02.C1.tag, collage_u02.short_tag
_n = lambda n: '6–7' if n == 6 else (f'{n} NEW VISUAL' if 8 <= n <= 14 else n)   # v5: new token panels labelled in their strip
def _tag_fit(im, n, fnt_, keep, p=None, avoid=()):   # v5 fresh check: long NEW VISUAL strips ran off the panel edge -> compact strip
    if p is not None:
        t = f"P{n} · {p['beat']} · spoken {p['t0']:.2f}–{p['t1']:.2f} s · frame {p['frame_t']:.2f} s"
        if ImageDraw.Draw(im).textlength(t, font=fnt_(30, True)) + 60 > im.size[0]: raise SystemExit('strip too wide')
    return _tag(im, n, fnt_, keep, p, avoid)
collage_u02.C1.tag = lambda im, n, *a, **k: _tag_fit(im, _n(n), *a, **k)
collage_u02.short_tag = lambda im, n, *a, **k: _short(im, _n(n), *a, **k)
pages += collage_u02.pages(P, fr, newp, header, fnt, LOG, Lt)   # v3: ONE set of comic images (Unit 1 v9 layout), no 2x2 repeat
pg, d = newp(); header(d, 'timeline'); draw_timeline(d, 160)
ty = 820; d.text((mar, ty), 'Panels on the timeline (live v97 mixed clock; blue boxes above = Ravi-voice lines B015/B019, Hadi clone owed)', font=fnt(44, True), fill=INK); ty += 90
for k, p in enumerate(P):
    cx = mar + (k // 13) * ((W - 2 * mar) // 2); cy = ty + (k % 13) * 104
    d.text((cx, cy), f"{lab(p):<6} {p['beat']}  spoken {p['t0']:6.2f}–{p['t1']:6.2f} s (beat {p['t0_local']:+.2f})  frame {p['frame_t']:5.1f} s", font=fnt(36, True), fill=INK)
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
         [(f"{lab(p)} · {p['beat']} · spoken {p['t0']:.2f}–{p['t1']:.2f} s, beat-local {p['t0_local']:+.2f}–{p['t1_local']:+.2f} s ({p['clock']}) · frame {p['frame_t']:.1f} s (beat {p['frame_local']:+.2f})   “{' '.join(p['balloon_text'])}”",
           ("AUDIO ≠ LOCKED (film item): " + '; '.join(f"locked '{x}', ASR hears '{y}'" for x, y in p['asr_diff']) + '. ' if p['asr_diff'] else '') + 'On screen / moving (our video): ' + p['moves']) for p in P])
sw = open(os.path.join(H, 'STRENGTHS_WEAKNESSES.md')).read().split('\n')
items, sec = [], ''
for l in sw:
    if l.startswith('## '): sec = l[3:]
    elif l[:2].strip('.').isdigit() or (l[:1].isdigit() and '. ' in l[:4]):
        n, rest = l.split('. ', 1); rest = rest.replace('**', ''); h, _, b = rest.partition(' — ')
        items.append((f"{'PROTECT' if 'lands' in sec else 'WEAK'} {n}. {h}", b))
textpage('Strengths & weaknesses (seed for A/B later; default unchanged)', items)
app = [("1. Boundary", "Agreed by Hadi 18:59 EST: opens after the Unit 1 hinge \"Let's try the simplest thing.\" (P1, shown small as hinge-in) on \"One number for every word.\" and runs through B020; ends on B021 sentence 1 \"You guessed it right.\" (P26; v3 mis-cited P25, caught by Noema, NOEMA_XCHECK_U02.md). Unit 3 starts with \"You can add one more number…\" and the camera lift — excluded."),
 ("2. Transcript", "LOCKED by Hadi 19:19 EST (TRANSCRIPT_v1.md), including the B015 arithmetic line after the \"twice\" sentence. 23:02 EST Hadi default fix at the visual stamp: B019 \"by size\" becomes \"by one property\". Since live v97 both lines play in Ravi's voice with the locked words (ravi-b015: 75.04–86.90 s, the arithmetic line 83.02–86.90 s; ravi-b019: 112.97–121.71 s), ASR word-for-word; Hadi clone takes are owed as a one-for-one swap. Balloons are lettered by code from the locked file."),
 ("3. Variants (B wordings on staging, not default)", "B016 \"But we could choose the numbers more carefully…\"; B018 \"…Either move changes what we're saying about size.\"; B020 \"What else could we add to represent the galleon's size and era independently?\" Each gets its own A/B panel row once Unit 2 is at 100%."),
 ("4. Sources", "Frames: our player (capture2.py, scene work/alt-wt root + fragments b006-010/b011-015/b016-020/b021-025), rendered 2026-12-12 19:10–19:17 EST, groundtruth/v1/INDEX.csv; each frame keeps its beat-local offset (frame time minus its beat start in that player) and is shown at live beat start + that offset. Speech: groundtruth/ASR_WORDS_LIVE.json (asr_live_u02.py, faster-whisper small.en word timestamps) on the exact file each live v97 clip plays in mixed mode (work/u234-99/liveclock.json); screen = clip t0 + word time − sourceStart; unchanged files reuse groundtruth/ASR_WORDS.json word times, B015/B019 transcribed fresh. Comic: Unit 1 recipe, prompts in PROMPTS.md, frame as only input; v2 grade_v2.py, v3 felt_v3.py (unchanged since Hadi's stamp). v4: v3 P6 and P7 were pixel-identical frames, so they are one panel (P6–P7) with both B012 balloons and the P7 image is not shown. Cross-check: Noema, NOEMA_XCHECK_U02.md (r-331 answer, 2026-12-13): balloons 26/26 equal the locked text, descriptions 26/26 match the pictures, 2 citation slips fixed in v4 (weakness 5 → P24–P26, Appendix 1 → P26). Earlier Noema credit: " + D['merge_credit']),
 ("5. Score", '; '.join(f"{mark(i['done'])} {i['label']} {i['weight'] * i['done']:.1f}/{i['weight']} ({i['evidence']})" for i in C['items']) + f". Raw {raw_score:.1f}%; visual_gate {'PASS' if GATE_OK else 'FAIL → capped 79'}; total {score:.1f}%."),
 ("6. Film items (not PDF blockers; the film must come to this PDF)", ' '.join(f"({k + 1}) {t}" for k, t in enumerate(C['film_items']))),
 ("7. One clock", "All seconds = " + C['clock'] + ". Beat-local = seconds after the beat's start in the live JSON (beats[].start), so every line stays valid after the beat-local re-compartment. Live beat starts: " + ', '.join(f"{b} {v['beat_start']:.2f} (voice {v['onset_local']:+.2f})" for b, v in D['beats'].items()) + ". Ravi-mode voice times are not used as the screen clock."),
 ("8. visual_gate", ('PASS' if GATE_OK else 'FAIL') + ': ' + '; '.join(f"P{n} {v} std {st['std']} edge {st['edge']}" + (' FAIL ' + ', '.join(w) if w else '') for n, v, st, w in GATE['rows']))]
textpage('Appendix: boundary, transcript, variants, sources, score, film items, clock, gate', app)
pages[0].save(out, save_all=True, append_images=pages[1:], resolution=300)
print('\n'.join(LOG)); print('gate', GATE_OK, GATE['fails']); print(len(pages), 'pages', f'raw {raw_score:.2f} score {score:.2f}')
