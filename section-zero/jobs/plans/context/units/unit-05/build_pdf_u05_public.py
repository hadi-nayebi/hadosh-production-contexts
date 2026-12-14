#!/usr/bin/env python3
"""PUBLIC EDITION builder, Unit 5 (U05-RELEASE-0605, 2026-12-14). Same layout code as build_pdf_u05_v7.py (the approved
v7, SHA cb3f9141..., never rebuilt), with internal tracking removed, Unit 4 public method (unit-04/build_pdf_u04_public.py):
- dropped: page 1 status/score, flag status pages;
- kept: VISUAL CHOREOGRAPHY & INTENT, storyboard (2 panels per page, written visual description beside each), VISUAL STORY /
  WHY IT WORKS, transcript;
- SAN(): no beat ids (story words), no live/beat-local timings, no TARGET/flag/version/row/staging/file/commit notes;
- film panels: the approved lettered images byte for byte; rendered target panels: same composition code + renders
  re-run by compose_public_u05.py clean (no TARGET badge, captions SAN'd; pictures identical: raw mode reproduces the
  approved panels at mean abs diff 0.000);
- every panel caption is just 'P<n>', plain ink border; 13-digit + road/highway/transformer draw guards kept.
usage: build_pdf_u05_public.py <clean_target_panels_dir> <out.pdf>"""
import sys, os, json, re, textwrap, math
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..'))
import narr_pages as NP
from PIL import Image, ImageDraw, ImageFont
DIGIT13 = re.compile(r'(?<![-\w.:/])13(?![\w.:/]|-\d)')
BANW = re.compile(r'\b(road|roads|highway|highways|transformer|transformers)\b', re.I)
def nodigit13(txt):
    if DIGIT13.search(str(txt)): raise ValueError('guard: arrow-count digit in drawn text: %r' % (txt,))
    if BANW.search(str(txt)): raise ValueError('guard: banned word in drawn text: %r' % (txt,))
    return txt
_dt = ImageDraw.ImageDraw.text
DRAWN = []
def _gt(self, xy, text, *a, **k): nodigit13(text); DRAWN.append(str(text)); return _dt(self, xy, text, *a, **k)
ImageDraw.ImageDraw.text = _gt
TD, out = sys.argv[1], sys.argv[2]
D = json.load(open(os.path.join(H, 'desc_v7.json')))
MD = open(os.path.join(H, 'VISUAL_NARRATION_v7.md'), encoding='utf-8').read()
CH = open(os.path.join(H, 'CHOREOGRAPHY_v7.md'), encoding='utf-8').read()

# beat -> story title, from the VISUAL STORY section headings ("## B050 · speed, and the second print (0.1–6.6 s)")
TITLE = {}
for m in re.finditer(r'(?m)^## (B0\d\d(?:\.\d)?)(?: → (B0\d\d(?:\.\d)?))? · (.+?) \([^()]*\)\s*$', MD):
    TITLE[m.group(1)] = m.group(3)
    if m.group(2): TITLE[m.group(1) + '→' + m.group(2)] = m.group(3)
TITLE.setdefault('B048', 'into the computer, both prints recalled')

PHRASE = [  # specific beat references -> story words (longest first)
    ("(B033's photograph, B040's 3D speed pattern)", "(the workshop photograph and the 3D speed pattern)"),
    ("Boats → boatness (B051–B056, here) is reveal 1 of 4.", "Boats → boatness (here) is reveal 1 of 4."),
    ("houses → house (B066–B071), concepts → language (B082.5–B082.8, then B085.1), and the backward pull from the center → token space with its phantom origins (B088–B088.7)",
     "houses → house, concepts → language, and the backward pull from the center → token space with its phantom origins"),
    ("in Unit 5 (P111–P114, P141) and Unit 10 B088.3:", "in Unit 5 (P111–P114, P141) and in Unit 10:"),
    ("They are recalled at B048–B049, the speed print is used at B050, and its pattern comes back at B056 (P141).",
     "They are recalled on the way in, the speed print is used for the speed line, and its pattern comes back at the end (P141)."),
    ("from B049 to B056", "from the first lift to the end of the unit"),
    ("persists from B055 into B056 with no fade, and its look is reused in Unit 10 (B091.2).", "persists into the last line with no fade, and its look is reused in Unit 10."),
    ("carry from B055 into B056 and leave together", "carry into the last line and leave together"),
    ("Unit 10 names it: B088.2 \"To show more, we move the origin\", B088.3 \"phantom origins", "Unit 10 names it: \"To show more, we move the origin\", \"phantom origins"),
    ("and B088.6 \"still one straight direction\". B088.3's recall works", "and \"still one straight direction\". That recall works"),
    ("B056 brings the same marker back, so \"toward the local origin\" pays off the B053.1 setup", "The last line brings the same marker back, so \"toward the local origin\" pays off the earlier setup"),
    ("that Unit 10 (B091.2) recalls", "that Unit 10 recalls"),
    ("the photo ghost at B056", "the photo ghost at the end"),
    ("the lift its own breath", "the lift its own breath"),
]
BEATW = {'B033': 'the tray photograph', 'B040': 'the speed print', 'B048': 'the way in', 'B049.1': 'the silent lift', 'B049': 'the first lift',
         'B050': 'the speed line', 'B051': 'the orbit', 'B052.1': 'the slow reveal', 'B052': '"one more direction"', 'B053.1': '"straight or local"',
         'B053': 'the zoom out', 'B054': '"same way all along"', 'B055': 'the boatness line', 'B056': 'the last line',
         'B088.2': 'Unit 10', 'B088.3': 'Unit 10', 'B088.6': 'Unit 10', 'B091.2': 'Unit 10'}
SENT_DROP = re.compile(r"[^.\n]*(?:\bHadi item \d\w*|Hadi rejected|Hadi's v\d\w* verdict|ChatGPT computer|as there was in the cut|later ALT|Gemini V4|VISUAL_GRAMMAR_STANDARD|grammar is the standard|LIVE clock|Times inside a beat|Panels marked TARGET|v5 storyboard with balloons|every flag fix that|TARGET for |\bSuperseded\b|In the film, staging|Timing from the planned)[^.\n]*\.(?:md\)?[^.\n]*\.)?(?:md[^.\n]*\.)?[ \t]*")
def SAN(t):
    t = t or ''
    for a, b in PHRASE: t = t.replace(a, b)
    t = t.replace('In v5 the print turns and tilts the opposite way here, and that turn is the flip Hadi rejected.', 'An earlier version turned and tilted the print the opposite way here; that flip is gone.')
    t = re.sub(r"(?ms)^Unit 5, B048–B056, on the LIVE clock.*?(?=\n\n)", "", t)
    for a_, b_ in [(' (B048–B056)', ''), ('B049–B049.1:', 'The first lift:'), ('B048–B049.1, entering', 'The way in, entering'), ('B052.1–B053:', 'The slow reveal and the zoom out:'),
                   ('(first at B049–B049.1,', '(first at the first lift,'), (' (VISUAL_REQUIREMENTS.md, kept word for word in intent)', ''),
                   ('of the tray from B033', 'of the tray from the workshop'), ('the speed print from B040', 'the speed print from the workshop'), (' (B040)', ''), (' Balloon unchanged: "We gave each boat word two numbers…".', ''), (' Balloons unchanged.', ''), ('"We made it up." are unchanged.', '"We made it up."'), (' It reads well. Balloons "', ' Balloons: "'), ('\nv7 additions. Recalling', '\nRecalling'), ('Rendered in Blender from photo_print.png,', 'Rendered in Blender from the print photograph,'), (' These declarations answer Gemini V4 §6 item 6.', ''), (' Timing from the planned coincidence at 363.40 s (B055.md:171).', ''), (' (B033)', '')]:
        t = t.replace(a_, b_)
    t = re.sub(r"\.md\b", "_md", t)
    for _ in range(3): t = SENT_DROP.sub('', t)
    t = re.sub(r"[^.\n]*_md[^.\n]*\.[ \t]*", "", t)
    t = re.sub(r"\(the (B0\d\d) ([^()]*)\)", lambda m: '(' + BEATW.get(m.group(1), '') + ', ' + m.group(2) + ')' if m.group(1) in ('B033', 'B040') else '(' + m.group(2) + ')', t)
    t = re.sub(r"\((B033|B040), ", lambda m: '(' + BEATW[m.group(1)] + ': ', t)
    t = re.sub(r"\b(?:the |this )?B0\d\d(?:\.\d)?\s*[–→-]\s*B0\d\d(?:\.\d)?\b", 'this unit', t)
    t = re.sub(r"\b(?:the )?(B0\d\d(?:\.\d)?) card look", lambda m: 'tray-photo card look', t)
    t = re.sub(r"\b(?:in |at |for |into |from )?(?:the )?(B0\d\d(?:\.\d)?)\b", lambda m: (m.group(0).split(m.group(1))[0].replace('the ', '') + BEATW.get(m.group(1), 'this moment')), t)
    # whole sentences that are production notes
    t = re.sub(r"[^.\n]*\b(?:Hadi's v\d\w* verdict|later ALT|answer Gemini V4|Gemini V4 item|kept word for word in intent)\b[^.\n]*\.\s*", lambda m: '' if 'Shared-pack core' not in m.group(0) else m.group(0), t)
    t = re.sub(r"\(Hadi, 2026-12-14 04:06; [^()]*\)", "", t)
    t = re.sub(r"\s*\((?:[^()]*(?:\w+\.(?:md|py|json)|Noema|row \d|rows \d|staging|commit|fresh|v\d+[a-f]?\b|cut frame|AUDIO-BASE)[^()]*)\)", "", t)
    t = re.sub(r"\s*\(TARGET\)", "", t)
    t = re.sub(r"\bTARGET flag F\d+(?:,\s*F\d+)*(?: payoff| setup)?\.\s*", "", t)
    t = re.sub(r"\bTARGET[^.]*\.\s*", "", t)
    t = re.sub(r"\s*\((?:flags? )?F\d+(?:[,/ ]+(?:and )?F\d+)*\)", "", t)
    t = re.sub(r"\b(?:flags? )?F\d{1,2}\b[,:]?\s*", "", t)
    t = re.sub(r"\s*\((?:[^()]*\bv\d+[a-f]?\b[^()]*)\)", "", t)
    t = re.sub(r"[^.\n]*\bv\d+[a-f]?\b[^.\n]*(?:\.|$)", lambda m: re.sub(r"\s*(?:\(|; |, )?(?:the busier |the )?v\d+[a-f]?(?: version| panels?)?\)?", "", m.group(0)), t)
    t = re.sub(r"\s*\(\s*\)", "", t)
    # timings: live / beat-local ranges and point times
    t = re.sub(r"\s*\((?:B0\d\d(?:\.\d)? )?\d+(?:\.\d+)?–\d+(?:\.\d+)? s(?:,? B0\d\d(?:\.\d)? \d+(?:\.\d+)?–\d+(?:\.\d+)? s)?(?: silent)?\)", "", t)
    t = re.sub(r"\s*\(?\b\d+(?:\.\d+)?–\d+(?:\.\d+)? s\b(?: beat-local)?(?:, live clock)?\)?", "", t)
    t = re.sub(r"\b(?:at|by) (?:about )?\+?\d+(?:\.\d+)? s\b", "", t)
    t = t.replace('beat-local', '').replace('live clock', '')
    # beat ids
    t = re.sub(r"(?m)^(\d+\.\s*)B0\d\d(?:\.\d)?(?:–B0\d\d(?:\.\d)?)?:\s*", r"\1", t)
    t = re.sub(r"(?m)^(-\s*)B0\d\d(?:\.\d)?(?:–B0\d\d(?:\.\d)?)?[,:]\s*", r"\1", t)
    t = re.sub(r"\bB0\d\d(?:\.\d)?(?:\s*[–→-]\s*B0\d\d(?:\.\d)?)?\b", "this moment", t)
    t = re.sub(r"\s+([.,;:)])", r"\1", t); t = re.sub(r"\(\s+", "(", t); t = re.sub(r"[ \t]{2,}", " ", t)
    t = re.sub(r"(?m)^\s*[,;]\s*", "", t)
    t = re.sub(r"([a-z0-9)\"])\.([A-Z])", r"\1. \2", t)
    t = re.sub(r",\s*\)", ")", t); t = re.sub(r"\)\.([A-Z\"])", r"). \1", t)
    t = re.sub(r"(?m)^(\d+\.\s+|-\s+|•\s+)([a-z])", lambda m: m.group(1) + m.group(2).upper(), t)
    t = re.sub(r"(?m)^(\d+\.\s+|-\s+)\"([a-z])", lambda m: m.group(1) + '"' + m.group(2).upper(), t)
    return t.strip()

# choreography: drop internal-convention lines, add the public reading key
ch = SAN(re.sub(r"(?m)^- \*\*v5 panels\*\*.*\n?|^- \*\*Blue TARGET panels\*\*.*\n?|^- Times are .*\n?", "", CH))
ch = ch.replace('# VISUAL CHOREOGRAPHY & INTENT · Unit 5 (this moment)', '# VISUAL CHOREOGRAPHY & INTENT · Unit 5')
ch += ("\n- Panels with speech balloons show the film as built, with the locked words.\n"
       "- Panels without balloons are rendered from the unit's own data and show the intended picture for that moment.\n")
blocks = {}
for m in re.finditer(r'(?ms)^## P(\d+)\s*—\s*([^\n]*)\n(.*?)(?=^#{1,2} |\Z)', MD):
    hd = m.group(2); bm = re.match(r'(B0\d\d(?:\.\d)?(?:→B0\d\d(?:\.\d)?)?)', hd)
    title = TITLE.get(bm.group(1), TITLE.get(bm.group(1).split('→')[0], '')) if bm else ''
    blocks[int(m.group(1))] = (title[:1].upper() + title[1:], SAN(m.group(3).strip()))
md2 = re.sub(r'(?ms)^## P\d+[^\n]*\n.*?(?=^#{1,2} |\Z)', '', MD)
md2 = re.sub(r'(?m)^## B0\d\d(?:\.\d)?(?: → B0\d\d(?:\.\d)?)? · (.+?) \([^()]*\)\s*$', lambda m: '## ' + m.group(1)[0].upper() + m.group(1)[1:], md2)
md2 = SAN(md2)
WK = os.path.join(H, 'public_work'); os.makedirs(WK, exist_ok=True)
open(os.path.join(WK, 'choreography_public.md'), 'w', encoding='utf-8').write(ch)
open(os.path.join(WK, 'narr_public.md'), 'w', encoding='utf-8').write(md2)
json.dump(blocks, open(os.path.join(WK, 'panel_blocks_public.json'), 'w'), indent=1, ensure_ascii=False)

W, HH = 3508, 2480; F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fnt = lambda s, b=False: ImageFont.truetype(FB if b else F, s); INK, GREY = (25, 25, 25), (105, 105, 105)
HDR = 'Section Zero · Unit 5 · approved storyboard (public edition)'
pages = []
def newp(t):
    pg = Image.new('RGB', (W, HH), 'white'); d = ImageDraw.Draw(pg); d.text((150, 40), f'{HDR} · {t}', font=fnt(40, True), fill=GREY); return pg, d
pages += NP.text_pages(os.path.join(WK, 'choreography_public.md'), HDR + ' · VISUAL CHOREOGRAPHY & INTENT')
IW = 1900; IH = int(IW * 9 / 16); TX = 150 + IW + 70; TW = W - 150 - TX
IMG = {}
for p in D['panels']:
    IMG[p['panel']] = os.path.join(TD, 'p%d.jpg' % p['panel']) if p.get('visual') == 'target' else os.path.join(H, p['img_v6'])
for s in range(0, len(D['panels']), 2):
    pg, d = newp(f'storyboard {s // 2 + 1}/{math.ceil(len(D["panels"]) / 2)}')
    for k, p in enumerate(D['panels'][s:s + 2]):
        y0 = 130 + k * (IH + 90); n = p['panel']
        im = Image.open(IMG[n]).convert('RGB').resize((IW, IH), Image.LANCZOS); pg.paste(im, (150, y0))
        d.rectangle([150, y0, 150 + IW, y0 + IH], outline=INK, width=7)
        d.text((150, y0 + IH + 14), f'P{n}', font=fnt(36, True), fill=GREY)
        t, body = blocks.get(n, ('', '(missing description)'))
        d.text((TX, y0), f'P{n} — {t}', font=fnt(38, True), fill=(150, 95, 10)); yy = y0 + 62
        f = fnt(33); avg = f.getlength('abcdefghijklmnopqrstuvwxyz ') / 27
        for l in textwrap.wrap(body, int(TW / avg)):
            if yy > y0 + IH + 40: break
            d.text((TX, yy), l, font=f, fill=INK); yy += 44
        if p.get('balloon_text'):
            yy += 14; d.text((TX, yy), 'Spoken (end of Unit 4):' if p['beat'] == 'B048' else 'Spoken:', font=fnt(30, True), fill=GREY); yy += 40
            for l in textwrap.wrap('“' + ' '.join(p['balloon_text']) + '”', int(TW / (avg * 0.92))): d.text((TX, yy), l, font=fnt(30), fill=GREY); yy += 40
    pages.append(pg)
pages += NP.text_pages(os.path.join(WK, 'narr_public.md'), HDR + ' · VISUAL STORY / WHY IT WORKS')
_bt = [(b, v) for b, v in D['beats'].items() if v['text'] and not v['text'].startswith('None')]
tr = ('# THE LINE BEFORE (end of Unit 4)\n' + '\n'.join(f"- {v['text']}" for b, v in _bt if b == 'B048')
      + '\n# TRANSCRIPT, UNIT 5 (locked)\n' + '\n'.join(f"- {v['text']}" for b, v in _bt if b != 'B048'))
tp = os.path.join(WK, 'transcript_public.md'); open(tp, 'w', encoding='utf-8').write(tr); pages += NP.text_pages(tp, HDR + ' · transcript')
pages[0].save(out, 'PDF', resolution=300, save_all=True, append_images=pages[1:])
json.dump(DRAWN, open(os.path.join(WK, 'drawn_text_public.json'), 'w'), indent=0, ensure_ascii=False)
print(len(pages), 'pages', len(blocks), 'blocks')
