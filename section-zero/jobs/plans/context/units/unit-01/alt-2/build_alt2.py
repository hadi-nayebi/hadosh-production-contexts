#!/usr/bin/env python3
"""Row 8444 UALT-U01-2 question-first cold open: desc_alt2.json +
consolidation_alt2.json + variants.proposed.json (compartment form) +
unit-01-storyboard-ALT-2.pdf (approved Unit 1 format: PANEL_SPEC A4
landscape 2x2, <=2 balloons/panel, grey strips). P01/P02 NEW VISUAL
(workshop revealed under the question) proposed from approved frames
p01/p02, labelled; P03-P14 approved frames, times shifted -1.41 s from
P04 on because the tightened B001/B002 bring the task card sooner."""
import json, os, textwrap
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); U = os.path.dirname(H)
D = json.load(open(os.path.join(U, 'desc_v4.json')))
panels = [dict(p) for p in D['panels']]
SHIFT = -1.407  # B001 5.267->4.46, B002 4.10->3.50
panels[0].update(text='How does a language model turn words into numbers\u2026', words=9, t0=0.10, t1=2.64,
  frame='p01.jpg', frame_t=1.90, new_visual=True,
  moves='NEW VISUAL (not yet in film), proposed from frame p01: cold open - speech starts at 0.10 s on a near-dark workshop, no preamble; bench lamp and room reveal up under "language model"; book opens, WORDS lands front-left on "words", NUMBERS flies from the computer and lands centre on "numbers" - the approved landings, sooner.',
  balloons=['**How** does a **language** **model** turn **words** into **numbers**\u2026'])
panels[1].update(text='\u2026without losing their meaning?', words=4, t0=2.64, t1=4.01,
  frame='p02.jpg', frame_t=4.00, new_visual=True,
  moves='NEW VISUAL (not yet in film), proposed from frame p02: workshop now fully revealed under the question; WORDS and NUMBERS hold either side of the open book on "meaning?" - the question itself is the first thing that lands, the room arrives underneath it. Short tail, then the task.',
  balloons=['\u2026without losing their **meaning?**'])
panels[2].update(text='Suppose I gave you every word in English, and asked for one thing.', words=13, t0=4.51, t1=7.64,
  frame='p03.jpg', frame_t=8.00, new_visual=False,
  moves='Tightened task line ("asked you to do" -> "asked for"), same approved picture: dictionary pages turn, ENGLISH rises out of the book and lands beside WORDS on "English". Task starts 0.79 s sooner than approved.',
  balloons=['Suppose I gave you every word in **English,**', 'and asked for one **thing.**'])
for p in panels[3:]:
    p['t0'] = round(p['t0'] + SHIFT, 2); p['t1'] = round(p['t1'] + SHIFT, 2)
    p['moves'] = p['moves'].replace('Unit 1 ends at 40.09', 'ALT-2 hinge ends at 38.68') + ' (Approved move, 1.41 s sooner: tightened B001/B002.)'
for p in panels:
    p.setdefault('frame', f"p{p['panel']:02d}.jpg"); p.setdefault('new_visual', False)
desc = {'version': 'alt-2', 'unit': 'unit-01', 'lens': 'question-first cold open',
        'default': 'unit-01-APPROVED-v9.pdf (keeps playing)', 'panels': panels,
        'beats': D['beats'], 'clock': D['clock']}
json.dump(desc, open(os.path.join(H, 'desc_alt2.json'), 'w'), indent=1, ensure_ascii=False)

cons = {'unit': 'unit-01', 'version': 'ALT-2', 'eta_final_est': 'on Hadi pick (never blocks)',
 'eta_note': 'alternate only; default v9 approved 100% keeps playing', 'items': [
  {'id': 'frames', 'label': 'Actual visual every panel', 'weight': 15, 'done': 0.85,
   'evidence': 'P03-P14 approved groundtruth/v1 frames; P01/P02 NEW VISUAL proposed from own frames p01/p02, labelled, reveal not yet rendered as film'},
  {'id': 'words', 'label': 'Balloon words exact (alt transcript)', 'weight': 10, 'done': 1.0,
   'evidence': 'desc_alt2.json balloons = alt narration B001/B002 + approved B003-B009 verbatim'},
  {'id': 'fresh_check', 'label': 'Panels vs frames: 0 content, 0 look', 'weight': 14, 'done': 0.0,
   'evidence': 'not yet: fresh-worker check owed before any Hadi showing'},
  {'id': 'description', 'label': 'Every line: spoken time + what moves', 'weight': 15, 'done': 1.0,
   'evidence': 'desc_alt2.json 14 panels, screen clock, cold-open reveal + sooner task card named'},
  {'id': 'clock', 'label': 'One clock (screen seconds)', 'weight': 10, 'done': 1.0,
   'evidence': 'approved desc_v4 clock shifted -1.407 s from B003; hinge ends 38.68 s vs 40.09 s'},
  {'id': 'comic', 'label': 'Comic-style panels', 'weight': 15, 'done': 0.5,
   'evidence': 'approved frames reused; P01/P02 reveal not yet comic-restyled'},
  {'id': 'collage', 'label': 'Comic collage pages, 2x2', 'weight': 10, 'done': 1.0,
   'evidence': 'this PDF: 4 storyboard pages 2x2 with panel strips'},
  {'id': 'noema', 'label': 'Cross-check (Noema/fresh)', 'weight': 5, 'done': 0.0, 'evidence': 'owed'},
  {'id': 'reason', 'label': 'REASON.md: outside source + ARC-1', 'weight': 5, 'done': 1.0,
   'evidence': 'REASON.md: information-gap / question-hook sources + ARC-1 cite + risks'},
  {'id': 'approval', 'label': 'Hadi approval / pick', 'weight': 1, 'done': 0.0,
   'evidence': 'never blocks; decided null, default plays'}]}
json.dump(cons, open(os.path.join(H, 'consolidation_alt2.json'), 'w'), indent=1)
score = sum(i['weight'] * i['done'] for i in cons['items'])
assert sum(i['weight'] for i in cons['items']) == 100

# compartment form: option beats carry timing.hold_s only; no stored
# fork/rejoin/length/start/end seconds anywhere (JSON_COMPARTMENTS.md)
holds = [('B001', 4.46), ('B002', 3.50), ('B003', 4.733), ('B004', 2.167),
 ('B005', 4.033), ('B006', 3.6), ('B007', 9.578), ('B008', 5.1)]
alt_text = {'B001': 'How does a language model turn words into numbers without losing their meaning?',
 'B002': 'Suppose I gave you every word in English, and asked for one thing.'}
variants = {'variants': {'alt-u01-2': {
  'scope': 'unit', 'unit': 'unit-01',
  '_proposed': 'row 8444 UALT-U01-2 question-first cold open; Ravi TTS only, no clone voice (final run only); audio/nodes owed by ALT-ADD rows 25897/25937',
  'fork_beat': 'B001', 'rejoin_beat': 'B009',
  'default': 'a', 'decided': None,
  'options': [
    {'id': 'a', 'label': 'A \u00b7 approved v9 (default)', 'inline': True,
     'beats': [b for b, _ in holds]},
    {'id': 'b', 'label': 'B \u00b7 question first (cold open, task card sooner)', 'picture': 'own',
     'beats': [{'id': b, 'timing': {'hold_s': h},
                'written': {'narration': alt_text.get(b, D['beats'][b]['text'])},
                'visual': {'layers': []},
                'src': 'plans/context/units/unit-01/alt-2/REASON.md' if b in alt_text
                       else 'plans/context/units/unit-01/desc_v4.json (approved v9, unchanged)',
                **({'_changed': True} if b in alt_text else {})} for b, h in holds],
     'clips': [
       {'beat': 'B001', 'at': 0.10, 'voices': {'ravi': {'asset': 'alt-u01-2-b001-ravi'}},
        'src': 'row 25897 ALT-ADD-U01-2-B001 (Ravi TTS take owed, pace 4.8-5.4 measured)'},
       {'beat': 'B002', 'at': 0.05, 'voices': {'ravi': {'asset': 'alt-u01-2-b002-ravi'}},
        'src': 'row 25937 ALT-ADD-U01-2-B002 (Ravi TTS take owed, pace 4.8-5.4 measured)'}],
     'nodes': [],
     '_owed': 'workshop-reveal nodes B001 + Ravi TTS takes B001/B002 via ALT-ADD rows 25897/25937, staging only (stage_writer.py), validator 0 errors + identity frames before playable; unchanged B003-B008 reuse approved takes/nodes at build'}]}}}
json.dump(variants, open(os.path.join(H, 'variants.proposed.json'), 'w'), indent=1, ensure_ascii=False)

g = variants['variants']['alt-u01-2']; errs = []
if g['fork_beat'] != 'B001' or g['rejoin_beat'] != 'B009': errs.append('fork/rejoin beats')
inl = [o for o in g['options'] if o.get('inline')]
if len(inl) != 1: errs.append('exactly one inline')
if inl and inl[0]['beats'] != [b for b, _ in holds]: errs.append('inline span B001..B008')
if g['default'] not in [o['id'] for o in g['options']]: errs.append('default names an option')
if g['decided'] is not None: errs.append('decided must be null until Hadi picks')
def walk(o, path=''):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ('start', 'end', 'length', 'fork', 'rejoin', 'duration', 'duration_s'):
                errs.append(f'stored seconds key {path}.{k}')
            walk(v, path + '.' + k)
    elif isinstance(o, list):
        for i, v in enumerate(o): walk(v, f'{path}[{i}]')
walk(variants)
b = g['options'][1]
for bt in b['beats']:
    if not (bt['timing']['hold_s'] > 0 and bt['written']['narration'] and bt['src']):
        errs.append(f"beat {bt['id']} hold/narration/src")
for c in b['clips']:
    if set(c['voices']) != {'ravi'}: errs.append(f"clip {c['beat']} not Ravi-only")
# pace targets: B001 20 syl / 3.91 s, B002 16 syl / 3.13 s
for syl, sec in [(20, 3.91), (16, 3.13)]:
    if not (4.8 <= syl / sec <= 5.4): errs.append(f'pace {syl}/{sec} out of band')
for p in panels:
    if len(p['balloons']) > 2: errs.append(f"P{p['panel']} >2 balloons")
    if sum(len(x.replace('*', '').split()) for x in p['balloons']) > 30: errs.append(f"P{p['panel']} >30 words")
print('variants compartment check:', 'OK' if not errs else errs, '| score', score,
      '| option hold sum', round(sum(h for _, h in holds), 3))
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
    d.text((mar, 36), f'Section Zero · Unit 1 · ALT-2 question-first · {t}', font=fnt(40, True), fill=GREY)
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
d.text((mar + 60, 140), f'ALT-2 consolidated: {score:.0f}%', font=fnt(140, True), fill=INK)
d.text((mar + 60, 320), 'Question first: cold open at 0.10 s, workshop revealed under it, task card 1.92 s sooner. Hinge ends 38.68 s.', font=fnt(54), fill=(120, 80, 10))
d.text((mar + 60, 400), 'Default = approved v9 (100%, Hadi 2026-12-12 18:26) and keeps playing; decided: null.', font=fnt(48), fill=(30, 110, 50))
y = 560; d.text((mar, y), 'Checklist (weights add to 100, computed)', font=fnt(54, True), fill=INK); y += 85
for k, it in enumerate(cons['items']):
    cx = mar + (k % 2) * (W // 2 - mar // 2); cy = y + (k // 2) * 76
    mark = '✓' if it['done'] >= 1 else ('◐' if it['done'] > 0 else '✗')
    d.text((cx, cy), f"{mark} {it['label']}  {it['weight']*it['done']:.0f}/{it['weight']}", font=fnt(44), fill=INK)
y += 5 * 76 + 30
d.text((mar, y), 'Why (full text: REASON.md)', font=fnt(54, True), fill=INK); y += 80
for s in ['Loewenstein information-gap: a posed, unanswered question is the curiosity trigger; question hooks',
          'confirm the click and open the gap in the first sentence, no preamble. ALT-2 asks the film question',
          'itself at 0.10 s and reveals the workshop under it - ARC-1 Opening. Only B001-B002 change.']:
    d.text((mar, y), s, font=fnt(46), fill=INK); y += 62
y += 20; d.text((mar, y), 'Alternate transcript (spoken times, s)', font=fnt(54, True), fill=INK); y += 80
_t = 0.0; beats_win = []
for _b, _h in holds: beats_win.append((_b, _t, _t + _h)); _t += _h
for bid, s, e in beats_win + [('B009', _t, _t + 1.51)]:
    txt = alt_text.get(bid, D['beats'][bid]['text'])
    tag = '  <-- ALT' if bid in alt_text else ''
    _sp = {'B001': (0.10, 4.01), 'B002': (4.51, 7.64)}
    _a, _b = _sp.get(bid, (round(D['beats'][bid]['t0'] + SHIFT, 2), round(D['beats'][bid]['t1'] + SHIFT, 2)))
    for ln in wrap(d, f"{bid}  {_a:.2f}-{_b:.2f}  {txt}{tag}", fnt(42), W - 2 * mar):
        d.text((mar, y), ln, font=fnt(42), fill=INK); y += 56
y += 24; d.text((mar, y), 'Timeline (screen s) — fork B001, rejoin B009, default a plays', font=fnt(54, True), fill=INK); y += 90
tx0, tx1 = mar, W - mar
for bid, s, e in beats_win + [('B009', _t, _t + 1.51)]:
    x0 = tx0 + (tx1 - tx0) * s / 38.68; x1 = tx0 + (tx1 - tx0) * e / 38.68
    col = (200, 120, 30) if bid in alt_text else (150, 170, 190)
    d.rectangle([x0, y, x1 - 4, y + 90], fill=col, outline=INK, width=3)
    d.text((x0 + 10, y + 24), bid, font=fnt(38, True), fill='white')
d.text((mar, y + 110), 'orange = changed (B001 cold-open question + B002 tightened task)   blue = approved, unchanged   B001 speech 0.10-4.01', font=fnt(42), fill=GREY)
y += 230; d.text((mar, y), 'Risks (REASON.md): colder open loses "have you ever wondered" warmth; reveal must not dim WORDS/NUMBERS', font=fnt(44), fill=INK); y += 60
d.text((mar, y), 'landings; tightened B002 must still read as an invitation, not an order.', font=fnt(44), fill=INK)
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
for s in ['Variant: alt-u01-2, fork_beat B001 rejoin_beat B009, default a = approved v9, decided null.',
          'Compartment form: option beats timing.hold_s (sum 37.17 s), no stored fork/rejoin/length seconds;',
          'clips {beat, at} Ravi TTS only. Changed beats B001/B002 only; B003-B008 approved, sooner.',
          'Owed before playable: ALT-ADD rows 25897/25937 (Ravi TTS takes, reveal nodes, validator, identity).',
          'Staging only via stage_writer.py; never live.']:
    for ln in wrap(d, s, fnt(42, True), W - 2 * mar):
        d.text((mar, y), ln, font=fnt(42, True), fill=INK); y += 58
pages.append(pg)
out = os.path.join(H, 'unit-01-storyboard-ALT-2.pdf')
pages[0].save(out, save_all=True, append_images=pages[1:], resolution=300.0)
print(out, len(pages), 'pages', os.path.getsize(out), 'bytes')
