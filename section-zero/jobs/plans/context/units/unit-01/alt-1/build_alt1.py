#!/usr/bin/env python3
"""Row 8434 UALT-U01-1 hook-first: desc_alt1.json + consolidation_alt1.json
+ variants.proposed.json + unit-01-storyboard-ALT-1.pdf (approved Unit 1
format: PANEL_SPEC A4 landscape 2x2, <=2 balloons/panel, grey strips).
Panels P03-P14 = approved desc_v4/frames; P01/P02 NEW VISUAL proposed
from our own frames p10 (sign lit) / p04 (curl arrow), labelled."""
import json, os, textwrap
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); U = os.path.dirname(H)
D = json.load(open(os.path.join(U, 'desc_v4.json')))
panels = [dict(p) for p in D['panels']]
panels[0].update(text='A language model turns words into numbers…', words=7, t0=1.10, t1=3.00,
  frame='p10.jpg', frame_t=29.50, new_visual=True,
  moves='NEW VISUAL (not yet in film), proposed from frame p10: 0.00-1.10 silent payoff - bench lamp up, LANGUAGE MODELS sign lights, WORDS rises from the open book. 1.10 speech starts; WORDS lands front-left on "words", NUMBERS flies from the computer and lands centre on "numbers".',
  balloons=['A **language** **model** turns **words** into **numbers**…'])
panels[1].update(text='…without losing their meaning.', words=4, t0=3.00, t1=4.62,
  frame='p04.jpg', frame_t=10.60, new_visual=True,
  moves='NEW VISUAL (not yet in film), proposed from frame p04: a green curl arrow loops from WORDS into "1, 2, 3...", carrying the word colour into the numbers on "meaning" - meaning pictured, not just spoken. Sign dims back down by 5.30 so B007 can relight it.',
  balloons=['…without losing their **meaning.**'])
panels[2].update(text='How? Suppose I gave you every word in English, and asked you to do one thing.', words=16,
  moves='The question, after the payoff: "How?" lands alone, then three dictionary pages turn (5.74-7.19), ENGLISH rises out of the book and lands beside WORDS on "English" (7.00), as approved.',
  balloons=['**How?**', 'Suppose I gave you every word in **English,** and asked you to do one **thing.**'])
for p in panels[2:]:
    p.setdefault('frame', f"p{p['panel']:02d}.jpg"); p['new_visual'] = False
desc = {'version': 'alt-1', 'unit': 'unit-01', 'lens': 'hook-first (YouTube retention)',
        'default': 'unit-01-APPROVED-v9.pdf (keeps playing)', 'panels': panels,
        'beats': D['beats'], 'clock': D['clock']}
json.dump(desc, open(os.path.join(H, 'desc_alt1.json'), 'w'), indent=1, ensure_ascii=False)

cons = {'unit': 'unit-01', 'version': 'ALT-1', 'eta_final_est': 'on Hadi pick (never blocks)',
 'eta_note': 'alternate only; default v9 approved 100% keeps playing', 'items': [
  {'id': 'frames', 'label': 'Actual visual every panel', 'weight': 15, 'done': 0.85,
   'evidence': 'P03-P14 approved groundtruth/v1 frames; P01/P02 NEW VISUAL proposed from own frames p10/p04, labelled, not yet rendered as film'},
  {'id': 'words', 'label': 'Balloon words exact (alt transcript)', 'weight': 10, 'done': 1.0,
   'evidence': 'desc_alt1.json balloons = alt narration B001/B002 + approved B003-B009 verbatim'},
  {'id': 'fresh_check', 'label': 'Panels vs frames: 0 content, 0 look', 'weight': 14, 'done': 0.0,
   'evidence': 'not yet: fresh-worker check owed before any Hadi showing'},
  {'id': 'description', 'label': 'Every line: spoken time + what moves', 'weight': 15, 'done': 1.0,
   'evidence': 'desc_alt1.json 14 panels, screen clock, P01 silent payoff 0.00-1.10 named'},
  {'id': 'clock', 'label': 'One clock (screen seconds)', 'weight': 10, 'done': 1.0,
   'evidence': 'same screen clock as approved desc_v4; total 40.09 s unchanged'},
  {'id': 'comic', 'label': 'Comic-style panels', 'weight': 15, 'done': 0.5,
   'evidence': 'approved frames reused; P01/P02 not yet comic-restyled'},
  {'id': 'collage', 'label': 'Comic collage pages, 2x2', 'weight': 10, 'done': 1.0,
   'evidence': 'this PDF: 4 storyboard pages 2x2 with panel strips'},
  {'id': 'noema', 'label': 'Cross-check (Noema/fresh)', 'weight': 5, 'done': 0.0, 'evidence': 'owed'},
  {'id': 'reason', 'label': 'REASON.md: outside source + ARC-1', 'weight': 5, 'done': 1.0,
   'evidence': 'REASON.md: YouTube Intro metric sources + ARC-1 cite + risks'},
  {'id': 'approval', 'label': 'Hadi approval / pick', 'weight': 1, 'done': 0.0,
   'evidence': 'never blocks; decided null, default plays'}]}
json.dump(cons, open(os.path.join(H, 'consolidation_alt1.json'), 'w'), indent=1)
score = sum(i['weight'] * i['done'] for i in cons['items'])
assert sum(i['weight'] for i in cons['items']) == 100

beats_win = [('B001', 0.0, 5.267), ('B002', 5.267, 9.367), ('B003', 9.367, 14.1),
 ('B004', 14.1, 16.267), ('B005', 16.267, 20.3), ('B006', 20.3, 23.9),
 ('B007', 23.9, 33.478), ('B008', 33.478, 38.578)]
alt_text = {'B001': 'A language model turns words into numbers — without losing their meaning.',
 'B002': 'How? Suppose I gave you every word in English, and asked you to do one thing.'}
variants = {'variants': {'alt-u01-1': {
  'scope': 'unit', '_proposed': 'row 8434 UALT-U01-1; unit scope waits on row 8464 (UALT-ABUNIT); audio/nodes owed by ALT-ADD rows 25222/25262; Ravi TTS only, no clone voice',
  'fork_beat': 'B001', 'rejoin_beat': 'B009', 'fork': 0.0, 'rejoin': 38.578,
  'default': 'a', 'decided': None,
  'options': [
    {'id': 'a', 'label': 'A · approved v9 (default)', 'inline': True,
     'beats': [b for b, _, _ in beats_win]},
    {'id': 'b', 'label': 'B · hook first (payoff, then How?)', 'picture': 'own', 'length': 38.578,
     'beats': [{'id': b, 'start': s, 'end': e,
                'written': {'narration': alt_text.get(b, D['beats'][b]['text'])},
                'visual': {'layers': []},
                **({'_changed': True} if b in alt_text else {})} for b, s, e in beats_win],
     'nodes': [], 'audio': [],
     '_owed': 'nodes (sign/curl payoff layer) + Ravi TTS takes B001/B002 via ALT-ADD rows 25222/25262, staging only (stage_writer.py), validator 0 errors + identity frames before playable'}]}}}
json.dump(variants, open(os.path.join(H, 'variants.proposed.json'), 'w'), indent=1, ensure_ascii=False)

# structural validation vs VARIANTS.md fields
g = variants['variants']['alt-u01-1']; errs = []
if g['fork_beat'] != 'B001' or g['rejoin_beat'] != 'B009': errs.append('fork/rejoin beats')
inl = [o for o in g['options'] if o.get('inline')]
if len(inl) != 1: errs.append('exactly one inline')
if inl and inl[0]['beats'] != [b for b, _, _ in beats_win]: errs.append('inline span B001..B008')
if g['default'] not in [o['id'] for o in g['options']]: errs.append('default names an option')
if g['decided'] is not None: errs.append('decided must be null until Hadi picks')
b = g['options'][1]
if not (0 < b['length'] and abs(b['length'] - (g['rejoin'] - g['fork'])) < 1e-9): errs.append('length = rejoin-fork')
t = 0.0
for bt in b['beats']:
    if abs(bt['start'] - t) > 1e-9 or bt['end'] <= bt['start'] or not bt['written']['narration']:
        errs.append(f"beat {bt['id']} contiguous/narration")
    t = bt['end']
if abs(t - b['length']) > 1e-9: errs.append('beats end at length')
for p in panels:
    if len(p['balloons']) > 2: errs.append(f"P{p['panel']} >2 balloons")
    if sum(len(x.replace('*', '').split()) for x in p['balloons']) > 30: errs.append(f"P{p['panel']} >30 words")
print('variants structural check:', 'OK' if not errs else errs, '| score', score)
assert not errs

# ---------- PDF (approved format) ----------
W, HH = 3508, 2480; MM = W / 297
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fnt = lambda s, bold=False: ImageFont.truetype(FB if bold else F, s)
mar, gut, strip = int(10 * MM), int(5 * MM), int(8 * MM)
pw = (W - 2 * mar - gut) // 2; ph = int(pw * 9 / 16)
GREY, INK = (105, 105, 105), (25, 25, 25)
pages = []
def newp(t):
    pg = Image.new('RGB', (W, HH), 'white'); d = ImageDraw.Draw(pg)
    d.text((mar, 36), f'Section Zero · Unit 1 · ALT-1 hook-first · {t}', font=fnt(40, True), fill=GREY)
    return pg, d
def wrap(d, s, f, width):
    out = []
    for para in s.split('\n'):
        line = ''
        for w in para.split():
            if d.textlength(line + ' ' + w, font=f) > width and line: out.append(line); line = w
            else: line = (line + ' ' + w).strip()
        out.append(line)
    return out
def cloud(d, box):
    x0, y0, x1, y1 = box; r = 24
    for x in range(x0, x1, 44):
        for y in (y0, y1): d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255), outline=INK, width=4)
    for y in range(y0, y1, 44):
        for x in (x0, x1): d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255), outline=INK, width=4)
    d.rounded_rectangle(box, 26, fill=(255, 255, 255), outline=INK, width=4)

pg, d = newp('status — alternate, default v9 keeps playing')
d.rounded_rectangle([mar, 110, W - mar, 500], 40, fill=(250, 244, 226), outline=(200, 160, 60), width=8)
d.text((mar + 60, 140), f'ALT-1 consolidated: {score:.0f}%', font=fnt(140, True), fill=INK)
d.text((mar + 60, 320), 'Hook first: payoff image, then "How?", then the task. Total 40.09 s (0 s delta).', font=fnt(54), fill=(120, 80, 10))
d.text((mar + 60, 400), 'Default = approved v9 (100%, Hadi 2026-12-12 18:26) and keeps playing; decided: null.', font=fnt(48), fill=(30, 110, 50))
y = 560; d.text((mar, y), 'Checklist (weights add to 100, computed)', font=fnt(54, True), fill=INK); y += 85
for k, it in enumerate(cons['items']):
    cx = mar + (k % 2) * (W // 2 - mar // 2); cy = y + (k // 2) * 76
    mark = '✓' if it['done'] >= 1 else ('◐' if it['done'] > 0 else '✗')
    d.text((cx, cy), f"{mark} {it['label']}  {it['weight']*it['done']:.0f}/{it['weight']}", font=fnt(44), fill=INK)
y += 5 * 76 + 30
d.text((mar, y), 'Why (full text: REASON.md)', font=fnt(54, True), fill=INK); y += 80
for s in ['YouTube names the first 30 s "Intro" (viewers still watching at 0:30); a weak Intro is fixed by bringing',
          'compelling content forward. ALT-1 opens on the payoff (sign lit, word curling into numbers, meaning',
          'carried in colour), then asks "How?" — ARC-1 Opening. Only B001-B002 change; B003-B009 approved.']:
    d.text((mar, y), s, font=fnt(46), fill=INK); y += 62
y += 20; d.text((mar, y), 'Alternate transcript (spoken times, s)', font=fnt(54, True), fill=INK); y += 80
for bid, s, e in beats_win + [('B009', 38.578, 40.09)]:
    txt = alt_text.get(bid, D['beats'][bid]['text'])
    tag = '  <-- ALT' if bid in alt_text else ''
    for ln in wrap(d, f"{bid}  {D['beats'][bid]['t0']:.2f}-{D['beats'][bid]['t1']:.2f}  {txt}{tag}", fnt(42), W - 2 * mar):
        d.text((mar, y), ln, font=fnt(42), fill=INK); y += 56
y += 24; d.text((mar, y), 'Timeline (screen s) — fork B001, rejoin B009, default a plays', font=fnt(54, True), fill=INK); y += 90
tx0, tx1 = mar, W - mar
for bid, s, e in beats_win + [('B009', 38.578, 40.09)]:
    x0 = tx0 + (tx1 - tx0) * s / 40.09; x1 = tx0 + (tx1 - tx0) * e / 40.09
    col = (200, 120, 30) if bid in alt_text else (150, 170, 190)
    d.rectangle([x0, y, x1 - 4, y + 90], fill=col, outline=INK, width=3)
    d.text((x0 + 10, y + 24), bid, font=fnt(38, True), fill='white')
d.text((mar, y + 110), 'orange = changed (B001 payoff + B002 "How?")   blue = approved, unchanged   B001 speech 1.10-4.62 after 0.00-1.10 silent payoff', font=fnt(42), fill=GREY)
y += 230; d.text((mar, y), 'Risks (REASON.md): sign lit at 0 s spends the B007 reveal — it dims after B001 and relights on "language";', font=fnt(44), fill=INK); y += 60
d.text((mar, y), 'statement opener counterweighted by "How?"; silent 1.10 s carried by lamp/sign/curl motion.', font=fnt(44), fill=INK)
pages.append(pg)

for pg_i in range(4):
    pg, d = newp(f'storyboard {pg_i+1}/4')
    for k in range(4):
        if pg_i * 4 + k >= len(panels): break
        p = panels[pg_i * 4 + k]
        x = mar + (k % 2) * (pw + gut); yy = 120 + (k // 2) * (ph + strip + gut)
        im = Image.open(os.path.join(U, 'groundtruth/v1', p['frame'])).convert('RGB').resize((pw, ph))
        pg.paste(im, (x, yy)); d.rectangle([x, yy, x + pw, yy + ph], outline=INK, width=5)
        by = yy + 26
        for bal in p['balloons']:
            txt = bal.replace('*', '').replace('~', '')
            lines = wrap(d, txt.upper(), fnt(38, True), int(pw * 0.62))
            bw = int(max(d.textlength(l, font=fnt(38, True)) for l in lines)) + 64
            bh = len(lines) * 48 + 36
            cloud(d, [x + 30, by, x + 30 + bw, by + bh])
            for i, l in enumerate(lines):
                d.text((x + 62, by + 18 + i * 48), l, font=fnt(38, True), fill=INK)
            by += bh + 22
        if p.get('new_visual'):
            d.rectangle([x + pw - 560, yy + ph - 64, x + pw - 16, yy + ph - 14], fill=(180, 40, 40))
            d.text((x + pw - 544, yy + ph - 58), 'NEW VISUAL (not yet in film)', font=fnt(34, True), fill='white')
        d.text((x + 4, yy + ph + 14),
               f"P{p['panel']} · {p['beat']} · spoken {p['t0']:.2f}-{p['t1']:.2f} s · frame {p['frame']} {p['frame_t']:.2f} s",
               font=fnt(38), fill=GREY)
    pages.append(pg)

pg, d = newp('written description + variant')
y = 130
for p in panels:
    for ln in wrap(d, f"P{p['panel']} {p['beat']} {p['t0']:.2f}-{p['t1']:.2f} \"{p['text']}\" — {p['moves']}", fnt(38), W - 2 * mar):
        if y > HH - 160: pages.append(pg); pg, d = newp('written description (cont.)'); y = 130
        d.text((mar, y), ln, font=fnt(38), fill=INK); y += 50
    y += 14
y += 10
for s in ['Variant: alt-u01-1, fork B001 (0.00) rejoin B009 (38.578), default a = approved v9, decided null.',
          'Option b length 38.578 s, beats B001-B008 contiguous; changed beats B001/B002 only.',
          'Owed before playable: ALT-ADD rows 25222/25262 (Ravi TTS takes, payoff nodes, validator, identity).',
          'Unit scope waits on row 8464. Staging only via stage_writer.py; never live.']:
    for ln in wrap(d, s, fnt(42, True), W - 2 * mar):
        d.text((mar, y), ln, font=fnt(42, True), fill=INK); y += 58
pages.append(pg)
out = os.path.join(H, 'unit-01-storyboard-ALT-1.pdf')
pages[0].save(out, save_all=True, append_images=pages[1:], resolution=300.0)
print(out, len(pages), 'pages', os.path.getsize(out), 'bytes')
