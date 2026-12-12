#!/usr/bin/env python3
"""Unit 1 storyboard PDF, Ravi build v4 (merged with Noema v2; lettering per LETTERING_STANDARD.md).
inputs: desc_v2.json (panels: words from captions.json, spoken times, keep-out boxes, what moves),
        consolidation.json (weighted score, computed here), groundtruth/v1 frames, groundtruth/captions.json.
usage: build_pdf_ravi.py <frames_dir> <out.pdf> <version>     (DESC env = description json, default desc_v2.json)
Layout (PANEL_SPEC.md): A4 landscape 300 dpi, cover/status page, 2x2 storyboard pages, timeline strip,
written description, appendix. Max 2 balloons/panel, balloons only inside the still top band and never
over a keep-out box (props / on-screen words); every placement is checked and printed.
(v0/v1 builder kept as build_pdf_ravi_v1.py, v2 as _v2.py, v3 as _v3.py)"""
import json, sys, textwrap, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lettering as Lt
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__))
fr, out, ver = sys.argv[1], sys.argv[2], sys.argv[3]
D = json.load(open(os.path.join(H, os.environ.get('DESC', 'desc_v2.json'))))
C = json.load(open(os.path.join(H, 'consolidation.json')))
P = D['panels']
W, HH = 3508, 2480; MM = W / 297
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fnt = lambda s, b=False: ImageFont.truetype(FB if b else F, s)
mar, gut, strip = int(10 * MM), int(5 * MM), int(8 * MM)
pw = (W - 2 * mar - gut) // 2; ph = int(pw * 9 / 16)
GREY, INK = (105, 105, 105), (25, 25, 25)
BAND = 0.27   # balloons must end above this fraction of panel height (still background band)

score = sum(i['weight'] * i['done'] for i in C['items']); assert sum(i['weight'] for i in C['items']) == 100
mark = lambda d: '✓' if d >= 1 else ('◐' if d > 0 else '✗')

def overlap(a, b): return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])

def cloud(d, box, fill, ink):
    x0, y0, x1, y1 = box; r = 26
    nx = max(1, int((x1 - x0) / (r * 1.5))); ny = max(1, int((y1 - y0) / (r * 1.5)))
    pts = [(x0 + i * (x1 - x0) / nx, yy) for i in range(nx + 1) for yy in (y0, y1)]
    pts += [(xx, y0 + j * (y1 - y0) / ny) for j in range(ny + 1) for xx in (x0, x1)]
    for (x, y) in pts: d.ellipse([x - r - 5, y - r - 5, x + r + 5, y + r + 5], fill=ink)
    d.rounded_rectangle([x0 - 5, y0 - 5, x1 + 5, y1 + 5], 30, fill=ink)
    for (x, y) in pts: d.ellipse([x - r, y - r, x + r, y + r], fill=fill)
    d.rounded_rectangle([x0, y0, x1, y1], 30, fill=fill)

LOG = []
def balloon(img, p):
    """place one narration cloud in the top band avoiding keep-outs"""
    d = ImageDraw.Draw(img, 'RGBA'); iw, ih = img.size
    for size in (40, 36):
        f = fnt(size, True); lh = int(size * 1.22)
        for wrap in (30, 36, 42, 46):
            lines = textwrap.wrap(p['text'].upper(), wrap)
            lw = max(d.textlength(l, font=f) for l in lines)
            bw, bh = int(lw + 70), int(lh * len(lines) + 46)
            if bh > (BAND - 0.06) * ih or bw > 0.74 * iw: continue
            for cx in [0.035, 0.5 - bw / iw / 2, 0.965 - bw / iw] + [0.035 + 0.02 * k for k in range(48) if 0.035 + 0.02 * k + bw / iw <= 0.965]:
                x, y = int(cx * iw), int(0.04 * ih)
                fb = (x / iw, y / ih, (x + bw) / iw, (y + bh) / ih)
                if any(overlap(fb, k) for k in p['keepout']): continue
                cloud(d, (x, y, x + bw, y + bh), (255, 255, 255, 244), INK)
                for i, l in enumerate(lines): d.text((x + 35, y + 23 + i * lh), l, font=f, fill=INK)
                LOG.append(f"P{p['panel']}: font {size}, box {tuple(round(v, 2) for v in fb)}, area {bw * bh / (iw * ih):.0%}, keep-outs clear")
                return
    raise SystemExit(f"P{p['panel']}: no clear balloon spot")

pages = []
def newp(): pg = Image.new('RGB', (W, HH), 'white'); return pg, ImageDraw.Draw(pg)
def header(d, t): d.text((mar, 36), f'Section Zero · Unit 1 · {ver} · {t}', font=fnt(40, True), fill=GREY)

# ---------- page 1: score + checklist + change log + transcript ----------
pg, d = newp(); header(d, 'status')
d.rounded_rectangle([mar, 110, W - mar, 520], 40, fill=(250, 244, 226), outline=(200, 160, 60), width=8)
d.text((mar + 60, 140), f"Consolidated: {score:.0f}%", font=fnt(150, True), fill=(30, 30, 30))
d.text((mar + 60, 340), f"final (100%) est. {C['eta_final_est']}  ·  {C['eta_note']}", font=fnt(54, True), fill=(120, 80, 10))
if C.get('cover_note'): d.text((mar + 60, 425), C['cover_note'], font=fnt(42, True), fill=(30, 110, 50))
bx0, bx1 = mar + 1900, W - mar - 60
d.rounded_rectangle([bx0, 190, bx1, 290], 30, fill=(230, 225, 210))
d.rounded_rectangle([bx0, 190, bx0 + int((bx1 - bx0) * score / 100), 290], 30, fill=(214, 160, 40))
y = 570
d.text((mar, y), 'Checklist (weights add to 100)', font=fnt(54, True), fill=INK); y += 85
for k, it in enumerate(C['items']):
    cx = mar + (k % 2) * (W // 2 - mar // 2); cy = y + (k // 2) * 78
    m = mark(it['done']); colr = (30, 130, 50) if m == '✓' else ((190, 130, 20) if m == '◐' else (180, 40, 40))
    d.text((cx, cy), m, font=fnt(56, True), fill=colr)
    d.text((cx + 80, cy + 6), f"{it['label']}  ({it['weight']})", font=fnt(44), fill=INK)
y += 5 * 78 + 40
d.rounded_rectangle([mar, y, W // 2 - 40, HH - 90], 24, outline=(150, 150, 150), width=4)
d.text((mar + 40, y + 30), 'Change log', font=fnt(48, True), fill=INK)
cl = ["v1 vs v0: frames now from OUR player, not ChatGPT's cut; sign corrected to LANGUAGE MODELS; camera drop moved into the last line; unit end 40.09 s.",
      "v2 vs v1: B007 balloons corrected to the wording that actually plays (Hadi's revert, '...language model that researchers at Google built.'); every panel time is the real spoken time; every line re-described from the JSON timeline; balloons moved off props and on-screen words; linked balloons read with '...'; empty half page filled with a unit timeline; bigger panel captions; score added.",
      "v3 vs v2: all 14 panels restyled as comic panels from our own frames (96% of details kept, 135/140 checklist points; drift only in effects: lamp reads as a bulb in P10/P11, flash glow spreads in P5, enlarged numbers turn yellow in P9, tray paler in P14 - being fixed).",
      ][:0] + ["v0-v4: see earlier PDFs (unit-01-storyboard-v0...v4.pdf) for their change notes."] + [open(os.path.join(H, f'changelog_v{n}.txt')).read().strip() for n in range(max(4, int(ver.lstrip('v')) - 2), int(ver.lstrip('v')) + 1) if os.path.exists(os.path.join(H, f'changelog_v{n}.txt'))]
yy = y + 100
for c in cl:
    for i, l in enumerate(textwrap.wrap(c, 88)): d.text((mar + 40, yy), ('• ' if i == 0 else '   ') + l, font=fnt(26), fill=(50, 50, 50)); yy += 33
    yy += 9
tx = W // 2 + 20
d.text((tx, y + 30), 'Consolidated transcript (spoken times, s)', font=fnt(48, True), fill=INK)
yy = y + 100
for b, v in D['beats'].items():
    s = f"{v['t0']:5.2f}–{v['t1']:5.2f}  {b}  {v['text']}"
    for i, l in enumerate(textwrap.wrap(s, 70)): d.text((tx + (0 if i == 0 else 40), yy), l, font=fnt(34), fill=(40, 40, 40)); yy += 44
    yy += 8
pages.append(pg)

# ---------- storyboard pages ----------
def panel_at(pg, d, p, x, y):
    im = Image.open(os.path.join(fr, f"p{p['panel']:02d}.jpg")).convert('RGB').resize((pw, ph))
    log, _ = Lt.place(im, p.get('balloons', [p['text']]), p['keepout']); LOG.append(f"P{p['panel']}: " + ' | '.join(log))
    pg.paste(im, (x, y)); d.rectangle([x, y, x + pw, y + ph], outline=INK, width=7)
    d.text((x + 4, y + ph + 16), f"P{p['panel']} · {p['beat']} · spoken {p['t0']:.2f}–{p['t1']:.2f} s · frame {p['frame_t']:.2f} s",
           font=fnt(44), fill=GREY)

def draw_timeline(d, ty):
    d.text((mar, ty), 'Unit 1 timeline (screen seconds): beats, spoken lines, what moves, panel moments', font=fnt(48, True), fill=INK)
    x0, x1, T = mar + 230, W - mar - 20, 41.5
    X = lambda t: x0 + (x1 - x0) * t / T
    rows = {'beats': ty + 110, 'speech': ty + 230, 'moves': ty + 350, 'panels': ty + 700}
    for name, ry in rows.items(): d.text((mar, ry + 12), name, font=fnt(40, True), fill=GREY)
    for t in range(0, 42, 5):
        d.line([X(t), ty + 95, X(t), ty + 800], fill=(225, 225, 225), width=3); d.text((X(t) - 20, ty + 810), f"{t}s", font=fnt(34), fill=GREY)
    palette = [(238, 214, 170), (205, 225, 240)]
    for i, (b, v) in enumerate(D['beats'].items()):
        a, z = v['win']; z = min(z, 40.09)
        d.rectangle([X(a), rows['beats'], X(z), rows['beats'] + 80], fill=palette[i % 2], outline=(150, 150, 150), width=2)
        lf = fnt(34, True); tw = d.textlength(b, font=lf)
        if tw + 16 <= X(z) - X(a): d.text((X(a) + 8, rows['beats'] + 20), b, font=lf, fill=INK)
        else: d.text((X(z) - tw - 6, rows['beats'] - 46), b, font=lf, fill=INK)   # narrow window: label above, right-aligned to the bar
        d.rectangle([X(v['t0']), rows['speech'], X(v['t1']), rows['speech'] + 60], fill=(120, 150, 110))
    ev = [(1.2, 'LLM'), (1.72, 'WORDS'), (2.47, 'NUMBERS'), (6.27, 'ENGLISH'), (9.6, '1,2,3 + curl'), (12.15, 'flash'),
          (14.71, 'card'), (19.40, 'fork'), (22.36, 'CRT fork'), (25.59, 'pulses'), (28.77, 'LANGUAGE MODELS'),
          (31.73, 'Google'), (34.23, 'props leave'), (37.53, 'tray'), (38.74, 'camera drop')]
    for i, (t, lab) in enumerate(ev):
        yy = rows['moves'] + (i % 4) * 75
        d.ellipse([X(t) - 12, yy + 10, X(t) + 12, yy + 34], fill=(200, 110, 30)); d.text((X(t) + 18, yy), lab, font=fnt(34), fill=INK)
    d.rectangle([X(38.74), rows['moves'] - 20, X(41.10), rows['moves'] - 5], fill=(200, 110, 30))
    for p in P:
        d.polygon([(X(p['frame_t']), rows['panels']), (X(p['frame_t']) - 16, rows['panels'] + 30), (X(p['frame_t']) + 16, rows['panels'] + 30)], fill=INK)
        lab = f"{p['panel']}"; tw = d.textlength(lab, font=fnt(30, True))
        lx = X(p['frame_t']) - tw / 2
        if lx + tw > X(40.09) - 14: lx = X(40.09) - 14 - tw   # keep the number clear of the unit-end line
        d.text((lx, rows['panels'] + 36), lab, font=fnt(30, True), fill=INK)
    d.line([X(40.09), ty + 95, X(40.09), rows['panels'] - 14], fill=(200, 40, 40), width=6)   # stops above the panel markers
    d.line([X(40.09), rows['panels'] + 80, X(40.09), ty + 800], fill=(200, 40, 40), width=6)
    ul = 'unit ends 40.09'; d.line([X(40.09), ty + 800, X(40.09), ty + 860], fill=(200, 40, 40), width=6); d.text((X(40.09) - d.textlength(ul, font=fnt(34, True)) - 10, ty + 860), ul, font=fnt(34, True), fill=(200, 40, 40))

top = 120 + (HH - 120 - 2 * (ph + strip) - gut) // 2 - 60
if os.environ.get('COLLAGE'):
    import collage
    pages += collage.pages(P, fr, newp, header, fnt, LOG, Lt)
    pg, d = newp(); header(d, 'timeline'); draw_timeline(d, 160); pages.append(pg)
else:
  for s in range(0, len(P), 4):
      pg, d = newp(); header(d, f'storyboard {s // 4 + 1}/{math.ceil(len(P) / 4)}')
      chunk = P[s:s + 4]
      for k, p in enumerate(chunk):
          panel_at(pg, d, p, mar + (k % 2) * (pw + gut), top + (k // 2) * (ph + strip + gut))
      if len(chunk) <= 2: draw_timeline(d, top + ph + strip + gut + 40)
      pages.append(pg)

# ---------- written description ----------
def textpage(title, items, hw=100, bw=112):
    pg, d = newp(); header(d, title); y = 120
    d.text((mar, y), title, font=fnt(54, True), fill=INK); y += 100
    for head, body in items:
        if len(head) <= 4: body, head = head + ' ' + body, ''
        need = 52 * len(textwrap.wrap(head, hw)) + 48 * len(textwrap.wrap(body, bw)) + 30
        if y + need > HH - 80: pages.append(pg); pg, d = newp(); header(d, title + ' (cont.)'); y = 120
        for l in (textwrap.wrap(head, hw) if head else []): d.text((mar, y), l, font=fnt(40, True), fill=INK); y += 52
        for l in textwrap.wrap(body, bw): d.text((mar + 50, y), l, font=fnt(37), fill=(45, 45, 45)); y += 48
        y += 30
    pages.append(pg)

textpage('Written description: what is said, and what moves while it is said',
         [(f"P{p['panel']} · {p['beat']} · spoken {p['t0']:.2f}–{p['t1']:.2f} s   “{p['text']}”", 'Moving: ' + p['moves']) for p in P])
app = [
    "Source: frames rendered by our own player from the scene JSON (local checkout work/alt-wt). Hash proof (HASH_PROOF.md): fragments b001-005.json and b006-010.json are byte-identical to live (blobs 31f27ca, f67dce6); the root file differs only after 240 s, so B001–B008 = live, PROVEN. Words and spoken times from speech-to-text on each voice file (captions.json).",
    "B007 wording: what plays now is Hadi's 2026-12-11 02:35 revert, '...behind the language model that researchers at Google built.', in Ravi's placeholder voice until the cloned take arrives. v0/v1 balloons used an older JSON copy ('...built on the transformer that researchers at Google introduced.'); v2 fixes that.",
    "Sign: our video reads LANGUAGE MODELS (old U01 notes describing the cut said TRANSFORMER).",
    "One clock: every time in this PDF (panel strips, description, timeline) is SCREEN time, what the viewer sees and hears. Where a JSON key time differs, the next page lists both (59 rows, CLOCK_TABLE.md). Main causes: the film clock slows 29.4–33.47 s (+2.13 s after it: camera push JSON 36.60 = screen 38.74); B008 handoff/tray group +2.90; B007 group +0.57; early label groups run 0.2–0.73 s ahead. The JSON fix is job row 7004 (UPDF-APPLY-U01), released by Hadi's approval; this PDF is the anchor.",
    "Panel moments: P6 frame is 15.9 s, after its line ends (15.39), so the pencil line (15.15–15.76) shows. P11 frame is 32.8 s, just after its line ends (31.50), because Google only appears at 31.73–32.23. P13 frame is 38.3 s, after its line ends (37.72), to show the tray landed (37.53–38.08).",
    "Layout standard (PANEL_SPEC.md): A4 landscape, 2x2, 16:9 panels; at most 2 balloons and 30 words per panel, 20 words per balloon; balloons only on still background, never on a prop or on-screen word; linked balloons continue with '...'. Sources: Dark Horse script guide; Mort Weisinger via Alan Moore.",
    "Comic test result: frame-to-comic keeps 96% of details in v3 and all 4 named effect drifts are fixed in v4 (comic_test/RETENTION.md). Variants: none in Unit 1 yet; A/B versions get their own panel row.",
] + json.load(open(os.path.join(H, 'appendix_v4.json'))) + [
    "Score (computed from consolidation.json): " + '; '.join(f"{mark(i['done'])} {i['label']} {i['weight'] * i['done']:.0f}/{i['weight']}" for i in C['items']) + f". Total {score:.0f}%.",
]
textpage('Appendix: sources, open items, metadata', [(f"{i + 1}.", a) for i, a in enumerate(app)])
ap = os.path.join(H, 'appendix_apply_v7.json')
if os.path.exists(ap) and int(ver.lstrip('v')) >= 7:
    textpage('Appendix: what approval releases', [tuple(x) for x in json.load(open(ap))])
ct = os.path.join(H, 'CLOCK_TABLE.json')
if os.path.exists(ct):
    rows = json.load(open(ct))
    textpage('Appendix: one clock - screen time vs JSON key time (every key that differs)',
             [(f"screen {r['screen'][0]:.2f}–{r['screen'][1]:.2f} s  ·  JSON {r['json'][0]:.2f}–{r['json'][1]:.2f} s  ·  {r['offset']:+.2f} s", ', '.join(r['items'])) for r in rows], hw=110, bw=120)
ba = os.path.join(H, 'comic_test', 'lettering_before_after.png')
if os.path.exists(ba):
    pg, d = newp(); header(d, 'appendix: lettering before / after')
    d.text((mar, 120), 'Balloon lettering, P3: before (v3) and after (v4+, LETTERING_STANDARD.md, Noema\'s hand, toned down)', font=fnt(48, True), fill=INK)
    im = Image.open(ba).convert('RGB'); sc = min((W - 2 * mar) / im.width, (HH - 320) / im.height); im = im.resize((int(im.width * sc), int(im.height * sc)))
    pg.paste(im, (mar, 220)); d.text((mar, 230 + im.height), 'top: before   ·   bottom: after', font=fnt(40), fill=GREY); pages.append(pg)
pages[0].save(out, save_all=True, append_images=pages[1:], resolution=300)
print(out, len(pages), 'pages, score', round(score)); print('\n'.join(LOG))
