#!/usr/bin/env python3
"""Unit 3 APPROVED v5 — visual narration appendix (row 28805 UPDF-NARR-U03, Hadi 21:41 + 21:48 standard).
Approval, panels, balloons, transcript unchanged: this is a separate appendix PDF. Each panel image (panels_v5, the same
comic frames as the approved PDF) is shown with its written visual description beside it (VISUAL_NARRATION_v5.md
'## P<n>' blocks), then the VISUAL STORY and WHY IT WORKS sections, rendered verbatim from the same md.
usage: build_appendix_u02_v5.py <out.pdf>"""
import json, os, re, sys, textwrap
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1]
MD = open(os.path.join(H, 'VISUAL_NARRATION_v5.md'), encoding='utf-8').read()
D = json.load(open(os.path.join(H, 'desc_v5.json'))); P = D['panels']; FR = os.path.join(H, 'panels_v5')
W, HH = 3508, 2480; MM = W / 297; mar = int(10 * MM)
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fnt = lambda s, b=False: ImageFont.truetype(FB if b else F, s)
GREY, INK = (105, 105, 105), (25, 25, 25)
pages = []
def newp(t):
    pg = Image.new('RGB', (W, HH), 'white'); d = ImageDraw.Draw(pg)
    d.text((mar, 36), f'Section Zero · Unit 3 · APPROVED v5 · visual narration appendix · {t}', font=fnt(40, True), fill=GREY); return pg, d
def wrap_px(d, text, f, width):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= width: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines
# sections of the md
head, rest = MD.split('# VISUAL STORY', 1)
vs, rest = rest.split('# WHY IT WORKS', 1)
why, panels_md = rest.split('# PANEL BY PANEL', 1)
blocks = {m.group(1): (m.group(0).split('\n', 1)[0].strip('# '), m.group(2).strip()) for m in re.finditer(r'(?m)^## P(\d+[a-z]?)\b[^\n]*\n(.*?)(?=^## |\Z)', panels_md, re.S)}
intro = panels_md.split('## P', 1)[0].strip()
# page 1: what this is
pg, d = newp('cover')
d.text((mar, 140), 'Unit 3 — visual narration appendix', font=fnt(110, True), fill=INK)
d.rounded_rectangle([mar, 330, W - mar, 520], 30, fill=(232, 245, 232), outline=(40, 130, 60), width=6)
d.text((mar + 50, 370), 'APPROVED 100% by Hadi 2026-12-13 21:27 EST (v5). This appendix does not change the approval,', font=fnt(48, True), fill=(30, 100, 45))
d.text((mar + 50, 440), 'the panels, the balloons or the transcript.', font=fnt(48, True), fill=(30, 100, 45))
y = 600
for para in [l.strip() for l in head.split('\n\n')[1:] if l.strip()] + [intro,
        'Contents: 1) every panel with its written description beside it (what moves, how, camera, timing inside the beat); 2) VISUAL STORY — continuous narration per beat; 3) WHY IT WORKS — how picture and words land the idea together.',
        'TARGET = the stamped picture/motion the film is to match but does not yet show: the P31 cleared low tray (live v97 still carries the tag fan through the drop) and the B035.1 shimmer/glint proposal (appendix 1), which is not in the film. Panel ids P23/P28 are retired (merged into P22/P27).']:
    for l in wrap_px(d, para, fnt(44), W - 2 * mar): d.text((mar, y), l, font=fnt(44), fill=(45, 45, 45)); y += 60
    y += 30
pages.append(pg)
# panel pages: 3 rows per page, image left, description right
IW, IH = 1280, 720; ROW = 760; tx = mar + IW + 70; tw = W - mar - tx
ids = [p['panel'] for p in P]
order = list(P)
for k, p in enumerate(order):
    if k % 3 == 0: pg, d = newp(f'panels ({k // 3 + 1}/{(len(order) + 2) // 3})'); pages.append(pg)
    y = 120 + (k % 3) * ROW
    im = Image.open(os.path.join(FR, p['img'])).convert('RGB').resize((IW, IH))
    pg.paste(im, (mar, y)); d.rectangle([mar, y, mar + IW, y + IH], outline=INK, width=5)
    n = str(p['panel']); title, body = blocks[n]
    # P30 = live frozen frame, only the B035.1 shimmer is TARGET (re-check round 3 note, row 28805)
    tag = 'LIVE FRAME + TARGET SHIMMER' if str(p['panel']) == '30' else 'NEW VISUAL (TARGET)'
    label = title + (f'  ·  {tag}' if p.get('new_visual') else '')
    yy = y
    for l in wrap_px(d, label, fnt(46, True), tw): d.text((tx, yy), l, font=fnt(46, True), fill=INK); yy += 62
    yy += 4
    if 'balloon_text' in p:
        for l in wrap_px(d, '“' + ' '.join(p['balloon_text']) + '”', fnt(36, True), tw)[:2]: d.text((tx, yy), l, font=fnt(36, True), fill=(120, 80, 10)); yy += 46
        yy += 10
    f = fnt(37)
    lines = wrap_px(d, body, f, tw)
    if yy + 48 * len(lines) > y + ROW - 20: f = fnt(33); lines = wrap_px(d, body, f, tw)
    for l in lines: d.text((tx, yy), l, font=f, fill=(45, 45, 45)); yy += 48 if f.size == 37 else 43
    assert yy <= y + ROW - 10, f'P{n} text overflows its row'
def textpage(title, paras):
    pg, d = newp(title); y = 120; d.text((mar, y), title, font=fnt(60, True), fill=INK); y += 110
    for para in paras:
        m = re.match(r'\*\*(.+?)\*\*\s*(.*)', para, re.S); hd, bd = (m.group(1), m.group(2)) if m else ('', para)
        hl = wrap_px(d, hd, fnt(42, True), W - 2 * mar) if hd else []; bl = wrap_px(d, bd.replace('\n', ' '), fnt(39), W - 2 * mar - 50)
        if y + 56 * len(hl) + 52 * len(bl) > HH - 80: pages.append(pg); pg, d = newp(title + ' (cont.)'); y = 120
        for l in hl: d.text((mar, y), l, font=fnt(42, True), fill=INK); y += 56
        for l in bl: d.text((mar + 50, y), l, font=fnt(39), fill=(45, 45, 45)); y += 52
        y += 34
    pages.append(pg)
textpage('VISUAL STORY', [x.strip() for x in vs.split('\n\n') if x.strip()])
textpage('WHY IT WORKS', [x.strip() for x in why.split('\n\n') if x.strip()])
pages[0].save(out, save_all=True, append_images=pages[1:], resolution=300)
print(len(pages), 'pages;', len(order), 'panel rows; panel ids', ids)
