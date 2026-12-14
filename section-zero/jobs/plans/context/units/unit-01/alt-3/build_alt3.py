#!/usr/bin/env python3
"""Row 8454 UALT-U01-3 opening camera move: desc_alt3.json +
consolidation_alt3.json + variants.proposed.json (compartment form) +
unit-01-storyboard-ALT-3.pdf (approved Unit 1 format: PANEL_SPEC A4
landscape 2x2, <=2 balloons/panel, grey strips).
One change only: a slow push-in over B001-B002, starting wider than the
approved framing (scale 0.94) and landing exactly on it (scale 1.00) by
the end of B002, so B003-B008 and the B009 hinge are unchanged and the
rejoin is seamless. Narration word-for-word approved; Ravi TTS only.
P01-P03 visuals are NEW VISUAL (proposed framing, simulated by insetting
our own approved frames p01-p03); P04-P14 are the approved frames."""
import json, os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); U = os.path.dirname(H)
D = json.load(open(os.path.join(U, 'desc_v4.json')))
panels = [dict(p) for p in D['panels']]
CAM = {
 1: ('NEW VISUAL (not yet in film), proposed framing simulated from frame p01: '
     'the shot opens WIDER than approved (camera scale 0.94, more workshop '
     'around the table) and a slow push-in begins at the first word, '
     'easing in; no cut. Then as approved: '),
 2: ('NEW VISUAL (not yet in film), proposed framing simulated from frame p02: '
     'push-in continues through B001 (scale 0.94 -> 0.975 across the beat, '
     'beat-local), WORDS/NUMBERS still land on their spoken words. Then as approved: '),
 3: ('NEW VISUAL (not yet in film), proposed framing simulated from frame p03: '
     'push-in eases out across B002 (scale 0.975 -> 1.00, beat-local) and '
     'settles exactly on the approved framing as "one thing" lands; from '
     'B003 the picture is the approved unit, frame for frame. Then as approved: '),
}
for p in panels:
    p.setdefault('frame', f"p{p['panel']:02d}.jpg")
    if p['panel'] in CAM:
        p['moves'] = CAM[p['panel']] + p['moves']
        p['new_visual'] = True
        p['camera_scale'] = {1: 0.94, 2: 0.962, 3: 0.99}[p['panel']]
    else:
        p['new_visual'] = False
        p['camera_scale'] = 1.00
desc = {'version': 'alt-3', 'unit': 'unit-01',
        'lens': 'opening camera move (ARC-1 separate camera move)',
        'default': 'unit-01-APPROVED-v9.pdf (keeps playing)', 'panels': panels,
        'beats': D['beats'], 'clock': D['clock']}
json.dump(desc, open(os.path.join(H, 'desc_alt3.json'), 'w'), indent=1, ensure_ascii=False)

cons = {'unit': 'unit-01', 'version': 'ALT-3', 'eta_final_est': 'on Hadi pick (never blocks)',
 'eta_note': 'alternate only; default v9 approved 100% keeps playing', 'items': [
  {'id': 'frames', 'label': 'Actual visual every panel', 'weight': 15, 'done': 0.85,
   'evidence': 'P04-P14 approved groundtruth/v1 frames; P01-P03 NEW VISUAL proposed framing simulated from own frames p01-p03, labelled, not yet rendered as film'},
  {'id': 'words', 'label': 'Balloon words exact (approved transcript)', 'weight': 10, 'done': 1.0,
   'evidence': 'desc_alt3.json balloons = approved desc_v4 verbatim; narration unchanged B001-B009'},
  {'id': 'fresh_check', 'label': 'Panels vs frames: 0 content, 0 look', 'weight': 14, 'done': 0.0,
   'evidence': 'not yet: fresh-worker check owed before any Hadi showing'},
  {'id': 'description', 'label': 'Every line: spoken time + what moves', 'weight': 15, 'done': 1.0,
   'evidence': 'desc_alt3.json 14 panels, screen clock, camera move named beat-local in P01-P03'},
  {'id': 'clock', 'label': 'One clock (screen seconds)', 'weight': 10, 'done': 1.0,
   'evidence': 'same screen clock as approved desc_v4; total 40.09 s unchanged, 0 s delta'},
  {'id': 'comic', 'label': 'Comic-style panels', 'weight': 15, 'done': 0.5,
   'evidence': 'approved frames reused; P01-P03 proposed framing not yet comic-restyled'},
  {'id': 'collage', 'label': 'Comic collage pages, 2x2', 'weight': 10, 'done': 1.0,
   'evidence': 'this PDF: 4 storyboard pages 2x2 with panel strips'},
  {'id': 'noema', 'label': 'Cross-check (Noema/fresh)', 'weight': 5, 'done': 0.0,
   'evidence': 'owed'},
  {'id': 'reason', 'label': 'REASON.md: outside source + ARC-1', 'weight': 5, 'done': 1.0,
   'evidence': 'REASON.md: push-in sources + ARC-1 separate camera move + risks'},
  {'id': 'approval', 'label': 'Hadi approval / pick', 'weight': 1, 'done': 0.0,
   'evidence': 'never blocks; decided null, default plays'}]}
json.dump(cons, open(os.path.join(H, 'consolidation_alt3.json'), 'w'), indent=1)
score = sum(i['weight'] * i['done'] for i in cons['items'])
assert sum(i['weight'] for i in cons['items']) == 100

# ---- variants.proposed.json, compartment form ----
# No stored film seconds: no fork/rejoin/length/start/end keys anywhere.
# Each option beat is a closed compartment: written.narration (approved,
# unchanged), timing.lead_s + timing.hold_s (pause after speech, a value
# derived from the approved desc_v4 window), src on every beat/layer.
# The camera move lives beat-local in the B001/B002 compartments only.
CAMERA = {
 'B001': {'layer': 'camera', 'why': 'ARC-1 opening camera move: slow push-in from wider than approved, easing in across B001',
          'move': {'kind': 'push-in', 'anchor': {'beat': 'B001', 'from_frac': 0.0, 'to_frac': 1.0},
                   'scale_from': 0.94, 'scale_to': 0.975, 'pan_x_from': -0.01, 'pan_x_to': -0.005,
                   'ease': 'smooth-in-out', 'src': 'plans/context/units/unit-01/alt-3/REASON.md#the-one-change'}},
 'B002': {'layer': 'camera', 'why': 'push-in eases out and settles exactly on the approved framing by the end of B002, so B003 rejoins frame-for-frame',
          'move': {'kind': 'push-in', 'anchor': {'beat': 'B002', 'from_frac': 0.0, 'to_frac': 1.0},
                   'scale_from': 0.975, 'scale_to': 1.00, 'pan_x_from': -0.005, 'pan_x_to': 0.0,
                   'ease': 'smooth-in-out', 'src': 'plans/context/units/unit-01/alt-3/REASON.md#the-one-change'}},
}
beat_ids = [f'B00{i}' for i in range(1, 9)]
opt_beats = []
for b in beat_ids:
    bt = D['beats'][b]; w0, w1 = bt['win']
    lead = round(bt['t0'] - w0, 3); hold = round(w1 - bt['t1'], 3)
    assert abs(lead + (bt['t1'] - bt['t0']) + hold - (w1 - w0)) < 0.002, b
    opt_beats.append({
        'id': b,
        'src': f'plans/context/units/unit-01/transcript-beats.md#{b}',
        'written': {'narration': bt['text']},
        'timing': {'lead_s': lead, 'hold_s': hold},
        'visual': {'layers': [CAMERA[b]] if b in CAMERA else [],
                   **({} if b in CAMERA else {'_unchanged': 'approved v9 picture, frame for frame'})},
        'audio': {'voices': {'hadi': None,
                             'ravi': f'owed: Ravi TTS take {b} (ALT-ADD rows 25977/26017; wording unchanged, no clone voice)'}},
        **({'_changed': True} if b in CAMERA else {}),
    })
variants = {'variants': {'alt-u01-3': {
  'scope': 'unit', 'unit': 'unit-01',
  '_proposed': 'row 8454 UALT-U01-3 opening camera move; compartment form, no stored film seconds; '
               'camera nodes + Ravi TTS takes owed by ALT-ADD rows 25977/26017; Ravi TTS only, no clone voice; '
               'unit scope machinery row 8464 (UALT-ABUNIT)',
  'fork_beat': 'B001', 'rejoin_beat': 'B009',
  'default': 'a', 'decided': None,
  'options': [
    {'id': 'a', 'label': 'A · approved v9 (default)', 'inline': True, 'beats': beat_ids},
    {'id': 'b', 'label': 'B · opening camera move (slow push-in B001-B002)', 'picture': 'own',
     'beats': opt_beats, 'nodes': [],
     '_owed': 'camera move nodes for B001/B002 + Ravi TTS takes via ALT-ADD rows 25977/26017, '
              'staging only (stage_writer.py), validator 0 errors + identity frames (B003 onward '
              'identical to default) before playable'}]}}}
json.dump(variants, open(os.path.join(H, 'variants.proposed.json'), 'w'), indent=1, ensure_ascii=False)

# structural validation (compartment form)
g = variants['variants']['alt-u01-3']; errs = []
if g['fork_beat'] != 'B001' or g['rejoin_beat'] != 'B009': errs.append('fork/rejoin beats')
inl = [o for o in g['options'] if o.get('inline')]
if len(inl) != 1 or inl[0]['beats'] != beat_ids: errs.append('inline span B001..B008')
if g['default'] != 'a' or g['decided'] is not None: errs.append('default a / decided null')
def keys(o):
    if isinstance(o, dict):
        for k, v in o.items():
            yield k; yield from keys(v)
    elif isinstance(o, list):
        for v in o: yield from keys(v)
forbidden = {'fork', 'rejoin', 'length', 'start', 'end'} & set(keys(variants))
if forbidden: errs.append(f'stored seconds keys present: {forbidden}')
for bt in g['options'][1]['beats']:
    if 'hold_s' not in bt['timing']: errs.append(f"{bt['id']} missing timing.hold_s")
    if bt['written']['narration'] != D['beats'][bt['id']]['text']: errs.append(f"{bt['id']} narration changed")
    if not bt.get('src'): errs.append(f"{bt['id']} missing src")
    if bt['audio']['voices']['hadi'] is not None: errs.append(f"{bt['id']} clone voice present")
    has_cam = any(l.get('layer') == 'camera' for l in bt['visual']['layers'])
    if has_cam != (bt['id'] in ('B001', 'B002')): errs.append(f"{bt['id']} camera layer scope")
for p in panels:
    if len(p['balloons']) > 2: errs.append(f"P{p['panel']} >2 balloons")
    if sum(len(x.replace('*', '').split()) for x in p['balloons']) > 30: errs.append(f"P{p['panel']} >30 words")
print('variants compartment check:', 'OK' if not errs else errs, '| score', score)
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
    d.text((mar, 36), f'Section Zero · Unit 1 · ALT-3 opening camera move · {t}', font=fnt(40, True), fill=GREY)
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
d.text((mar + 60, 140), f'ALT-3 consolidated: {score:.0f}%', font=fnt(140, True), fill=INK)
d.text((mar + 60, 320), 'Slow push-in over B001-B002 only; words and everything else approved. Total 40.09 s (0 s delta).', font=fnt(54), fill=(120, 80, 10))
d.text((mar + 60, 400), 'Default = approved v9 (100%, Hadi 2026-12-12 18:26) and keeps playing; decided: null.', font=fnt(48), fill=(30, 110, 50))
y = 560; d.text((mar, y), 'Checklist (weights add to 100, computed)', font=fnt(54, True), fill=INK); y += 85
for k, it in enumerate(cons['items']):
    cx = mar + (k % 2) * (W // 2 - mar // 2); cy = y + (k // 2) * 76
    mark = '✓' if it['done'] >= 1 else ('◐' if it['done'] > 0 else '✗')
    d.text((cx, cy), f"{mark} {it['label']}  {it['weight']*it['done']:.0f}/{it['weight']}", font=fnt(44), fill=INK)
y += 5 * 76 + 30
d.text((mar, y), 'Why (full text: REASON.md)', font=fnt(54, True), fill=INK); y += 80
for s in ['ARC-1 Opening is "its own camera move", separate from the 1D move — but the approved unit holds one',
          'locked wide shot for 38.7 s. ALT-3 opens wider (scale 0.94) and pushes in slowly across B001-B002,',
          'settling exactly on the approved framing (1.00) so B003-B009 rejoin frame for frame.']:
    d.text((mar, y), s, font=fnt(46), fill=INK); y += 62
y += 20; d.text((mar, y), 'Transcript (approved, unchanged; spoken times, s)', font=fnt(54, True), fill=INK); y += 80
for bid in beat_ids + ['B009']:
    bt = D['beats'][bid]
    tag = '  <-- camera push-in' if bid in ('B001', 'B002') else ''
    for ln in wrap(d, f"{bid}  {bt['t0']:.2f}-{bt['t1']:.2f}  {bt['text']}{tag}", fnt(42), W - 2 * mar):
        d.text((mar, y), ln, font=fnt(42), fill=INK); y += 56
y += 24; d.text((mar, y), 'Timeline (screen s) — fork B001, rejoin B009, default a plays', font=fnt(54, True), fill=INK); y += 90
tx0, tx1 = mar, W - mar
for bid in beat_ids + ['B009']:
    s, e = D['beats'][bid]['win'] if bid != 'B009' else (38.578, 40.09)
    x0 = tx0 + (tx1 - tx0) * s / 40.09; x1 = tx0 + (tx1 - tx0) * e / 40.09
    col = (200, 120, 30) if bid in ('B001', 'B002') else (150, 170, 190)
    d.rectangle([x0, y, x1 - 4, y + 90], fill=col, outline=INK, width=3)
    d.text((x0 + 10, y + 24), bid, font=fnt(38, True), fill='white')
d.text((mar, y + 110), 'orange = camera move (B001 scale 0.94->0.975, B002 0.975->1.00, beat-local)   blue = approved, unchanged', font=fnt(42), fill=GREY)
y += 230; d.text((mar, y), 'Risks (REASON.md): wider opening needs room/wall beyond the approved frame edge; move must stay', font=fnt(44), fill=INK); y += 60
d.text((mar, y), 'slow enough not to fight the WORDS/NUMBERS landings; Ravi TTS only, no clone voice.', font=fnt(44), fill=INK)
pages.append(pg)

for pg_i in range(4):
    pg, d = newp(f'storyboard {pg_i+1}/4')
    for k in range(4):
        if pg_i * 4 + k >= len(panels): break
        p = panels[pg_i * 4 + k]
        x = mar + (k % 2) * (pw + gut); yy = 120 + (k // 2) * (ph + strip + gut)
        im = Image.open(os.path.join(U, 'groundtruth/v1', p['frame'])).convert('RGB')
        sc = p.get('camera_scale', 1.0)
        if sc < 1.0:  # simulate wider proposed framing: inset on dark room surround
            d.rectangle([x, yy, x + pw, yy + ph], fill=(38, 34, 30))
            iw, ih = int(pw * sc), int(ph * sc)
            pg.paste(im.resize((iw, ih)), (x + (pw - iw) // 2, yy + (ph - ih) // 2))
        else:
            pg.paste(im.resize((pw, ph)), (x, yy))
        d.rectangle([x, yy, x + pw, yy + ph], outline=INK, width=5)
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
               f"P{p['panel']} · {p['beat']} · spoken {p['t0']:.2f}-{p['t1']:.2f} s · frame {p['frame']} {p['frame_t']:.2f} s · camera scale {sc:.3f}",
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
for s in ['Variant: alt-u01-3, scope unit, fork B001 rejoin B009, default a = approved v9, decided null.',
          'Compartment form: option beats B001-B008 with timing.lead_s/hold_s, no stored film seconds;',
          'camera move beat-local in B001/B002 compartments only (scale 0.94 -> 0.975 -> 1.00).',
          'Owed before playable: ALT-ADD rows 25977/26017 (camera nodes, Ravi TTS takes, validator, identity).',
          'Staging only via stage_writer.py; never live. Ravi TTS only, no clone voice.']:
    for ln in wrap(d, s, fnt(42, True), W - 2 * mar):
        d.text((mar, y), ln, font=fnt(42, True), fill=INK); y += 58
pages.append(pg)
out = os.path.join(H, 'unit-01-storyboard-ALT-3.pdf')
pages[0].save(out, save_all=True, append_images=pages[1:], resolution=300.0)
print(out, len(pages), 'pages', os.path.getsize(out), 'bytes')
