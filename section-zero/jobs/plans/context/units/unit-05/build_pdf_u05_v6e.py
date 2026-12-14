#!/usr/bin/env python3
"""Unit 5 storyboard v6e (no 13/thirteen in on-panel captions, notes or panel labels: guard below + compose_v6e.no13; on v6d: P107 caption fit + band() overflow guard; on v6c fix round 2 of fresh_check_v6_independent.md, on v6b fix round 1; from v6 rows 28885/28845, Hadi 21:41 + 21:52 feedback). usage: build_pdf_u05_v6.py <out.pdf>
Page 1 status (score capped 79 until Hadi stamps; changes list) -> storyboard: 2 panels per page, each panel's written
visual description ('## P<n>' block of VISUAL_NARRATION_v6.md) BESIDE it -> VISUAL STORY + WHY IT WORKS text pages
(narr_pages.text_pages, panel blocks stripped there) -> FLAGS_V5 pages -> locked transcript page.
v5 panels reuse their lettered images (balloons unchanged); TARGET panels (v6work/panels) carry no balloons."""
import sys, os, json, re, textwrap, math
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..'))
import narr_pages as NP, visual_gate as VG
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]
D = json.load(open(os.path.join(H, 'desc_v6e.json'))); C = json.load(open(os.path.join(H, 'consolidation_v6e.json')))
MD = open(os.path.join(H, 'VISUAL_NARRATION_v6e.md'), encoding='utf-8').read()
W, HH = 3508, 2480; F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fnt = lambda s, b=False: ImageFont.truetype(FB if b else F, s); INK, GREY, RED, BLUE, GREEN = (25, 25, 25), (105, 105, 105), (185, 40, 40), (30, 90, 200), (30, 110, 50)
blocks = {}
BAN13 = re.compile(r'\b(13|thirteen)\b', re.I)   # v6e: banned in captions/labels/balloons (narration blocks may say thirteen)
for _p in D['panels']:
    for _t in (_p.get('balloon_text') or []):
        if BAN13.search(_t): raise ValueError('banned 13/thirteen in balloon: %r' % _t)
for m in re.finditer(r'(?ms)^## P(\d+)\s*—\s*([^\n]*)\n(.*?)(?=^#{1,2} |\Z)', MD): blocks[int(m.group(1))] = (m.group(2).strip(), m.group(3).strip())
raw = sum(i['weight'] * i['done'] for i in C['items']); score = min(79.0, raw)
pages = []
def newp(t):
    pg = Image.new('RGB', (W, HH), 'white'); d = ImageDraw.Draw(pg); d.text((150, 40), f'Section Zero · Unit 5 · v6e · {t}', font=fnt(40, True), fill=GREY); return pg, d
pg, d = newp('status')
d.rounded_rectangle([150, 110, W - 150, 560], 40, fill=(250, 244, 226), outline=(200, 160, 60), width=8)
d.text((210, 140), f'Consolidated: {score:.0f}%', font=fnt(150, True), fill=INK)
d.text((210, 340), f"raw {raw:.1f} · HARD CAP 79 until Hadi stamps the visual layer (L-465)", font=fnt(46, True), fill=RED)
d.text((210, 410), C['cover_note'], font=fnt(38, True), fill=RED)
NT = sum(1 for p in D['panels'] if p.get('visual') == 'target'); d.text((210, 470), f"{len(D['panels'])} panels: {len(D['panels']) - NT} v5 panels (balloons unchanged, 0 diffs vs TRANSCRIPT_LOCKED) + {NT} TARGET panels (blue, 'TARGET — not yet in film')", font=fnt(36, True), fill=BLUE)
y = 610; d.text((150, y), 'Changed in v6e', font=fnt(56, True), fill=INK); y += 85
for c in C['changes']:
    for i, l in enumerate(textwrap.wrap(c, 150)): d.text((150, y), ('• ' if i == 0 else '   ') + l, font=fnt(34), fill=GREEN); y += 44
    y += 8
y += 20; d.text((150, y), "What's left to 99%", font=fnt(56, True), fill=INK); y += 85
for c in C['left']:
    for i, l in enumerate(textwrap.wrap(c, 150)): d.text((150, y), ('• ' if i == 0 else '   ') + l, font=fnt(34), fill=(50, 50, 50)); y += 44
    y += 8
y += 20
for it in C['items']:
    d.text((150, y), f"{'✓' if it['done'] >= 1 else ('◐' if it['done'] > 0 else '✗')} {it['label']} ({it['weight'] * it['done']:.1f}/{it['weight']})", font=fnt(32), fill=INK); y += 42
pages.append(pg)
# storyboard with description beside each panel
IW = 1900; IH = int(IW * 9 / 16); TX = 150 + IW + 70; TW = W - 150 - TX
for s in range(0, len(D['panels']), 2):
    pg, d = newp(f'storyboard {s // 2 + 1}/{math.ceil(len(D["panels"]) / 2)}')
    for k, p in enumerate(D['panels'][s:s + 2]):
        y0 = 130 + k * (IH + 90); n = p['panel']; tgt = p.get('visual') == 'target'
        im = Image.open(os.path.join(H, p['img_v6'])).convert('RGB').resize((IW, IH), Image.LANCZOS); pg.paste(im, (150, y0))
        d.rectangle([150, y0, 150 + IW, y0 + IH], outline=BLUE if tgt else INK, width=14 if tgt else 7)
        cap = f"P{n} · {p['beat']}" + (f" · TARGET — not yet in film ({p.get('target_for')})" if tgt else f" · v5 panel · frame {p.get('frame_t', 0):.1f} s")
        if BAN13.search(cap): raise ValueError('banned 13/thirteen in panel label: %r' % cap)   # v6e guard
        d.text((150, y0 + IH + 14), cap, font=fnt(36, True), fill=BLUE if tgt else GREY)
        t, body = blocks.get(n, ('', '(missing description)'))
        d.text((TX, y0), f'P{n} — {t}', font=fnt(38, True), fill=BLUE if tgt else (150, 95, 10)); yy = y0 + 62
        f = fnt(33); avg = f.getlength('abcdefghijklmnopqrstuvwxyz ') / 27
        for l in textwrap.wrap(body, int(TW / avg)):
            if yy > y0 + IH + 40: break
            d.text((TX, yy), l, font=f, fill=INK); yy += 44
        if p.get('balloon_text'):
            yy += 14; d.text((TX, yy), 'Spoken (locked in Unit 4, hinge):' if p['beat'] == 'B048' else 'Spoken (locked):', font=fnt(30, True), fill=GREY); yy += 40
            for l in textwrap.wrap('“' + ' '.join(p['balloon_text']) + '”', int(TW / (avg * 0.92))): d.text((TX, yy), l, font=fnt(30), fill=GREY); yy += 40
    pages.append(pg)
# narration sections (panel blocks stripped: they sit beside their panels above)
md2 = re.sub(r'(?ms)^## P\d+[^\n]*\n.*?(?=^#{1,2} |\Z)', '', MD); tmp = os.path.join(H, 'v6ework', 'narr_sections_only.md'); open(tmp, 'w', encoding='utf-8').write(md2)
pages += NP.text_pages(tmp, 'Section Zero · Unit 5 · v6e · VISUAL STORY / WHY IT WORKS')
pages += NP.text_pages(os.path.join(H, 'FLAGS_V5.md'), 'Section Zero · Unit 5 · v6e · Ravi flags on v5 (FLAGS_V5.md)')
_bt = [(b, v) for b, v in D['beats'].items() if v['text'] and not v['text'].startswith('None')]   # v6c: B048 is the Unit 4 hinge, locked in unit-04
tr = ('# UNIT 4 HINGE (unit-04 lock, unit-04/TRANSCRIPT_LOCKED.md)\n' + '\n'.join(f"- {b} (hinge-in, locked in Unit 4): {v['text']}" for b, v in _bt if b == 'B048')
      + '\n# CONSOLIDATED TRANSCRIPT, UNIT 5 (locked by Hadi 2026-12-12 22:25, unchanged; begins at B049)\n' + '\n'.join(f"- {b}: {v['text']}" for b, v in _bt if b != 'B048'))
tp = os.path.join(H, 'v6ework', 'transcript_page.md'); open(tp, 'w', encoding='utf-8').write(tr); pages += NP.text_pages(tp, 'Section Zero · Unit 5 · v6e · transcript')
pages[0].save(out, 'PDF', resolution=300, save_all=True, append_images=pages[1:])
print(len(pages), 'pages', f'raw {raw:.1f} score {score:.1f}', 'blocks', len(blocks))
