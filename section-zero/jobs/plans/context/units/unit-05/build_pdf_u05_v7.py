#!/usr/bin/env python3
"""Unit 5 storyboard v7 (UPDF-99-U05-V7, 2026-12-14: Visual Choreography & Intent pages after page 1; 7 new TARGET panels + 4 re-coloured + full wire set; live clock; flag status page as plain lines; page 1 = pdfscore score; banned drawn words road/highway/transformer refused too). On v6f (v6f: the arrow-count digit removed from the flag pages + two narration lines; EVERY drawn string on EVERY page (text pages, page 1, side blocks) is refused if it carries the count as a number: DIGIT13 guard on ImageDraw.text, planted test --selftest; ids like P13/F13 and dates like 2026-12-13 pass). On v6e: (no 13/thirteen in on-panel captions, notes or panel labels: guard below + compose_v6e.no13; on v6d: P107 caption fit + band() overflow guard; on v6c fix round 2 of fresh_check_v6_independent.md, on v6b fix round 1; from v6 rows 28885/28845, Hadi 21:41 + 21:52 feedback). usage: build_pdf_u05_v6.py <out.pdf>
Page 1 status (score capped 79 until Hadi stamps; changes list) -> storyboard: 2 panels per page, each panel's written
visual description ('## P<n>' block of VISUAL_NARRATION_v6.md) BESIDE it -> VISUAL STORY + WHY IT WORKS text pages
(narr_pages.text_pages, panel blocks stripped there) -> FLAGS_V5 pages -> locked transcript page.
v5 panels reuse their lettered images (balloons unchanged); TARGET panels (v6work/panels) carry no balloons."""
import sys, os, json, re, textwrap, math
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..'))
import narr_pages as NP, visual_gate as VG
from PIL import Image, ImageDraw, ImageFont
DIGIT13 = re.compile(r'(?<![-\w.:/])13(?![\w.:/]|-\d)')   # v6f: the count as a number; not P13/F13/B013, not 2026-12-13, not 313.4, not page counter 13/23
BANW = re.compile(r'\b(road|roads|highway|highways|transformer|transformers)\b', re.I)   # v7: picture words never drawn
def nodigit13(txt):
    if DIGIT13.search(str(txt)): raise ValueError('v6f guard: arrow-count digit in drawn text: %r' % (txt,))
    if BANW.search(str(txt)): raise ValueError('v7 guard: banned word in drawn text: %r' % (txt,))
    return txt
_dt = ImageDraw.ImageDraw.text
def _gt(self, xy, text, *a, **k): nodigit13(text); return _dt(self, xy, text, *a, **k)
ImageDraw.ImageDraw.text = _gt
if sys.argv[1:] == ['--selftest']:
    for bad in ('13 tags crowd the frame', 'the same 13 boats', 'H3 13-wire boat stream', 'the 13 ease'):
        try: nodigit13(bad); raise SystemExit('SELFTEST FAIL: passed %r' % bad)
        except ValueError: pass
    for ok in ('P13 — B052.1', 'flag F13', 'Hadi 2026-12-13 21:41', '313.4 s', 'B013', 'the arrow set', 'storyboard 13/23'): nodigit13(ok)
    try: ImageDraw.Draw(Image.new('RGB', (10, 10))).text((0, 0), 'the 13 tips'); raise SystemExit('SELFTEST FAIL: draw guard off')
    except ValueError: pass
    for bad in ('the reverse highway', 'a road of arrows', 'Transformers'):
        try: nodigit13(bad); raise SystemExit('SELFTEST FAIL: passed %r' % bad)
        except ValueError: pass
    print('selftest ok: 7 planted bad refused (4 digit, 3 banned words), 7 good passed, draw guard on'); sys.exit(0)
out = sys.argv[1]
D = json.load(open(os.path.join(H, 'desc_v7.json'))); C = json.load(open(os.path.join(H, 'consolidation_v7.json')))
MD = open(os.path.join(H, 'VISUAL_NARRATION_v7.md'), encoding='utf-8').read()
for _it in C['items']:
    if isinstance(_it['done'], str):
        _st = json.load(open(os.path.join(H, _it['done']))) if os.path.exists(os.path.join(H, _it['done'])) else {'done': 0.0, 'evidence': 'pending: ' + _it['done']}
        _it['done'] = float(_st['done']); _it['evidence'] = _st['evidence']
# v7: every balloon must be locked text (normalized words of TRANSCRIPT_LOCKED.md)
_nz = lambda t: ' '.join(re.sub(r'[^a-z0-9 ]', ' ', t.lower().replace('-', ' ')).split())
_LOCK = _nz(open(os.path.join(H, 'TRANSCRIPT_LOCKED.md'), encoding='utf-8').read()) + ' ' + _nz(open(os.path.join(H, '..', 'unit-04', 'TRANSCRIPT_LOCKED.md'), encoding='utf-8').read())
for _p in D['panels']:
    for _t in (_p.get('balloon_text') or []):
        if _nz(_t) not in _LOCK: raise ValueError('balloon not in TRANSCRIPT_LOCKED: P%s %r' % (_p['panel'], _t))
    if len(_p.get('balloon_text') or []) > 2: raise ValueError('more than 2 balloons on P%s' % _p['panel'])
W, HH = 3508, 2480; F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fnt = lambda s, b=False: ImageFont.truetype(FB if b else F, s); INK, GREY, RED, BLUE, GREEN = (25, 25, 25), (105, 105, 105), (185, 40, 40), (30, 90, 200), (30, 110, 50)
blocks = {}
BAN13 = re.compile(r'\b(13|thirteen)\b', re.I)   # v6e: banned in captions/labels/balloons (narration blocks may say thirteen)
for _p in D['panels']:
    for _t in (_p.get('balloon_text') or []):
        if BAN13.search(_t): raise ValueError('banned 13/thirteen in balloon: %r' % _t)
for m in re.finditer(r'(?ms)^## P(\d+)\s*—\s*([^\n]*)\n(.*?)(?=^#{1,2} |\Z)', MD): blocks[int(m.group(1))] = (m.group(2).strip(), m.group(3).strip())
raw = sum(i['weight'] * i['done'] for i in C['items'])   # fresh_check is 0 here: pdfscore counts it only from fresh_status_v7.json with this PDF's sha
FW_ = next(i['weight'] for i in C['items'] if i['id'] == 'fresh_check'); score = raw + FW_   # finalized BEFORE the fresh check (M-01); valid only if that check passes on these bytes
pages = []
def newp(t):
    pg = Image.new('RGB', (W, HH), 'white'); d = ImageDraw.Draw(pg); d.text((150, 40), f'Section Zero · Unit 5 · v7 · {t}', font=fnt(40, True), fill=GREY); return pg, d
pg, d = newp('status')
d.rounded_rectangle([150, 110, W - 150, 560], 40, fill=(250, 244, 226), outline=(200, 160, 60), width=8)
d.text((210, 140), f'Consolidated: {score:.0f}%', font=fnt(150, True), fill=INK)
d.text((210, 330), f"= {raw:.0f} done + fresh check {FW_} (pdfscore.py counts it only when fresh_status_v7.json carries this PDF's sha256) · Hadi's last 1% open", font=fnt(40, True), fill=RED)
d.text((1900, 160), 'Visual grammar: VISUAL_GRAMMAR_STANDARD.md (Hadi 04:06)', font=fnt(34, True), fill=(30, 60, 150))
d.text((1900, 205), 'Choreography & Intent: pages 2+ (Gemini V4 item 1)', font=fnt(34, True), fill=(30, 60, 150))
d.text((210, 410), C['cover_note'], font=fnt(38, True), fill=GREEN)
NT = sum(1 for p in D['panels'] if p.get('visual') == 'target'); d.text((210, 470), f"{len(D['panels'])} panels: {len(D['panels']) - NT} v5 panels (balloons unchanged, 0 diffs vs TRANSCRIPT_LOCKED) + {NT} TARGET panels (blue, waiting AUDIO-BASE-100)", font=fnt(36, True), fill=BLUE)
# v6f: page 1 overflowed since v6e (the "What's left" list and the checklist ran off the page bottom).
# Fit: shrink the body text step by step until the whole page fits above HH - 60; the checklist sits in the right column.
def _p1(dr, k):
    fs = int(34 * k); lh = int(44 * k); wrapc = int(150 / k * 0.98); y = 610
    if dr: d.text((150, y), 'Changed in v7', font=fnt(56, True), fill=INK)
    y += 85
    for c in C['changes']:
        for i, l in enumerate(textwrap.wrap(c, wrapc)):
            if dr: d.text((150, y), ('• ' if i == 0 else '   ') + l, font=fnt(fs), fill=GREEN)
            y += lh
        y += int(8 * k)
    y += 20
    if dr: d.text((150, y), "What's left to 100%", font=fnt(56, True), fill=INK)
    y += 85
    for c in C['left']:
        for i, l in enumerate(textwrap.wrap(c, wrapc)):
            if dr: d.text((150, y), ('• ' if i == 0 else '   ') + l, font=fnt(fs), fill=(50, 50, 50))
            y += lh
        y += int(8 * k)
    y += 20
    for it in C['items']:
        _ln = (f"→ {it['label']} ({it['weight']}): counted by pdfscore.py only from fresh_status_v7.json carrying this PDF's sha256" if it['id'] == 'fresh_check'
               else f"{'✓' if it['done'] >= 1 else ('◐' if it['done'] > 0 else '✗')} {it['label']} ({it['weight'] * it['done']:.1f}/{it['weight']})")
        if dr: d.text((150, y), _ln, font=fnt(int(32 * k)), fill=INK)
        y += int(42 * k)
    return y
_k = 1.0
while _p1(False, _k) > HH - 60 and _k > 0.55: _k = round(_k - 0.025, 3)
_yend = _p1(True, _k)
if _yend > HH - 60: raise ValueError('page 1 still overflows at k=%.3f (y=%d)' % (_k, _yend))
print('page1 fit k=%.3f y_end=%d of %d' % (_k, _yend, HH))
pages.append(pg)
pages += NP.text_pages(os.path.join(H, 'CHOREOGRAPHY_v7.md'), 'Section Zero · Unit 5 · v7 · VISUAL CHOREOGRAPHY & INTENT')
# storyboard with description beside each panel
IW = 1900; IH = int(IW * 9 / 16); TX = 150 + IW + 70; TW = W - 150 - TX
for s in range(0, len(D['panels']), 2):
    pg, d = newp(f'storyboard {s // 2 + 1}/{math.ceil(len(D["panels"]) / 2)}')
    for k, p in enumerate(D['panels'][s:s + 2]):
        y0 = 130 + k * (IH + 90); n = p['panel']; tgt = p.get('visual') == 'target'
        im = Image.open(os.path.join(H, p['img_v6'])).convert('RGB').resize((IW, IH), Image.LANCZOS); pg.paste(im, (150, y0))
        d.rectangle([150, y0, 150 + IW, y0 + IH], outline=BLUE if tgt else INK, width=14 if tgt else 7)
        cap = f"P{n} · {p['beat']}" + (f" · TARGET — not yet in film ({p.get('target_for')})" if tgt else f" · v5 panel · staging ref frame {p.get('frame_t', 0):.1f} s (staging clock)")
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
md2 = re.sub(r'(?ms)^## P\d+[^\n]*\n.*?(?=^#{1,2} |\Z)', '', MD); tmp = os.path.join(H, 'v7work', 'narr_sections_only.md'); open(tmp, 'w', encoding='utf-8').write(md2)
pages += NP.text_pages(tmp, 'Section Zero · Unit 5 · v7 · VISUAL STORY / WHY IT WORKS')
pages += NP.text_pages(os.path.join(H, 'FLAGS_V7_STATUS.md'), 'Section Zero · Unit 5 · v7 · flag status (FLAGS_V5.md flags + Hadi items + Gemini V4)')
_bt = [(b, v) for b, v in D['beats'].items() if v['text'] and not v['text'].startswith('None')]   # v6c: B048 is the Unit 4 hinge, locked in unit-04
tr = ('# UNIT 4 HINGE (unit-04 lock, unit-04/TRANSCRIPT_LOCKED.md)\n' + '\n'.join(f"- {b} (hinge-in, locked in Unit 4): {v['text']}" for b, v in _bt if b == 'B048')
      + '\n# CONSOLIDATED TRANSCRIPT, UNIT 5 (locked by Hadi 2026-12-12 22:25, unchanged; begins at B049)\n' + '\n'.join(f"- {b}: {v['text']}" for b, v in _bt if b != 'B048'))
tp = os.path.join(H, 'v7work', 'transcript_page.md'); open(tp, 'w', encoding='utf-8').write(tr); pages += NP.text_pages(tp, 'Section Zero · Unit 5 · v7 · transcript')
pages[0].save(out, 'PDF', resolution=300, save_all=True, append_images=pages[1:])
print(len(pages), 'pages', f'raw {raw:.1f} score {score:.1f}', 'blocks', len(blocks))
