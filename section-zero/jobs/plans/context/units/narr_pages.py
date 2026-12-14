#!/usr/bin/env python3
"""Visual-narration pages for unit PDFs (VISUAL_NARRATION_STANDARD.md, Hadi 2026-12-13 21:41; rows 28645/28685/28725/28765/28805).
Two modes, both leave every panel/balloon/transcript/stamped-art page BYTE-IDENTICAL (pages are split out of the base PDF
with pdfseparate and re-joined with pdfunite; nothing is re-lettered or re-rendered):
  rebuild : narr_pages.py rebuild <base.pdf> <out.pdf> <VISUAL_NARRATION.md> "<header>" "<page-1 change line>"
            -> page 1 = base page 1 rasterised at 300 dpi + one green change line drawn in the free header strip;
               pages 2..N = base pages unchanged; then the narration rendered as text pages.
  appendix: narr_pages.py appendix <approved.pdf> <out.pdf> <VISUAL_NARRATION.md> "<header>" "<cover line>"
            -> cover page + narration pages only; the approved PDF itself is not touched (approval unchanged).
Optional env NARR_P1_HEADER='<text>' repaints page 1's top-left header strip (e.g. bumped version), NARR_P1_HEADER_PX font px (default 46).
Narration md: '# ' = section (VISUAL STORY / WHY IT WORKS), '## ' = beat heading, '## P<n> — beat time' or '### P<n>' = per-panel block rendered as thumbnail (env NARR_IMG='.../p{n:02d}.jpg') + description beside it (Hadi 21:48), '- ' bullets, '**' stripped.
"""
import sys, os, subprocess, tempfile, textwrap, glob, hashlib
from PIL import Image, ImageDraw, ImageFont
W, HH = 3508, 2480
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fnt = lambda s, b=False: ImageFont.truetype(FB if b else F, s)
INK, GREY, GREEN, AMBER = (25, 25, 25), (105, 105, 105), (30, 110, 50), (150, 95, 10)
MAR, TOP, GUT = 150, 170, 120
COLW = (W - 2 * MAR - GUT) // 2

IMG = os.environ.get('NARR_IMG', '')   # e.g. /path/out/lettered/p{n:02d}.jpg -> thumbnail beside each '## P<n>' block
import re
def parse(md):
    """-> list of blocks: ('h1'|'h2'|'p'|'li'|'note', text) or ('panel', n, title, [paragraph lines])"""
    out, cur = [], None
    for raw in open(md, encoding='utf-8').read().splitlines():
        s = raw.rstrip().replace('**', '').replace('`', '')
        m = re.match(r'^#{2,4}\s*P(\d+)\b(.*)$', s)
        if m: cur = ['panel', int(m.group(1)), ('P' + m.group(1) + m.group(2)).strip(), []]; out.append(cur); continue
        if s.startswith('#'): cur = None
        if cur is not None:
            if s.strip(): cur[3].append(s.strip())
            continue
        if not s.strip(): out.append(('gap', '')); continue
        if s.startswith('# '): out.append(('h1', s[2:].strip()))
        elif re.match(r'^#{2,4} ', s): out.append(('h2', s.lstrip('#').strip()))
        elif s.lstrip().startswith('- '): out.append(('li', s.lstrip()[2:]))
        elif s.startswith('>'): out.append(('note', s.lstrip('> ')))
        else: out.append(('p', s))
    return out

STY = {'h1': (64, True, INK, 90), 'h2': (44, True, AMBER, 60), 'p': (38, False, INK, 54), 'li': (38, False, INK, 54), 'note': (32, False, GREY, 46)}
def wrap(s, f, width):
    avg = f.getlength('abcdefghijklmnopqrstuvwxyz ') / 27
    return textwrap.wrap(s, max(20, int(width / avg))) or ['']
def text_pages(md, header):
    pages = []; full = W - 2 * MAR; BOT = HH - 100
    def newpage():
        pg = Image.new('RGB', (W, HH), 'white'); d = ImageDraw.Draw(pg)
        d.text((MAR, 50), f'{header} · narration p{len(pages) + 1}', font=fnt(40, True), fill=GREY)
        pages.append(pg); return pg, d
    pg, d = newpage(); y = TOP
    for it in parse(md):
        kind = it[0]
        if kind == 'gap': y += 14; continue
        if kind == 'panel':
            _, n, title, paras = it
            tw_, th_ = 1150, round(1150 * 9 / 16); tx = MAR + tw_ + 60; txw = full - tw_ - 60
            ft, fb = fnt(36), fnt(40, True)
            lines = []
            for ptxt in paras: lines += wrap(ptxt, ft, txw) + ['']
            h = max(th_, 60 + len(lines) * 48) + 50
            if y + h > BOT: pg, d = newpage(); y = TOP
            ip = IMG.format(n=n) if IMG else ''
            if ip and os.path.exists(ip):
                pg.paste(Image.open(ip).convert('RGB').resize((tw_, th_), Image.LANCZOS), (MAR, y)); d.rectangle([MAR, y, MAR + tw_, y + th_], outline=INK, width=5)
            else:
                d.rectangle([MAR, y, MAR + tw_, y + th_], outline=GREY, width=3); d.text((MAR + 30, y + 30), f'P{n} (see panel page)', font=fnt(40), fill=GREY)
            d.text((tx, y), title, font=fb, fill=AMBER); yy = y + 60
            for l in lines: d.text((tx, yy), l, font=ft, fill=INK); yy += 48
            y += h; continue
        size, bold, colr, lh = STY[kind]; f = fnt(size, bold)
        lines = wrap(it[1], f, full - (40 if kind == 'li' else 0))
        if kind == 'h1' and y > TOP + 300: pg, d = newpage(); y = TOP
        if kind in ('h1', 'h2') and y + len(lines) * lh + 400 > BOT: pg, d = newpage(); y = TOP
        if kind == 'h2': y += 20
        for i, l in enumerate(lines):
            if y + lh > BOT: pg, d = newpage(); y = TOP
            d.text((MAR + (40 if kind == 'li' and i else 0), y), ('• ' if kind == 'li' and i == 0 else '') + l, font=f, fill=colr); y += lh
        if kind == 'h1': d.line([MAR, y - 10, W - MAR, y - 10], fill=AMBER, width=5); y += 20
    return pages

def save_pdf(imgs, path):
    imgs[0].save(path, 'PDF', resolution=300, save_all=True, append_images=imgs[1:])

def rebuild(base, out, md, header, change):
    t = tempfile.mkdtemp()
    subprocess.run(['pdftoppm', '-r', '300', '-f', '1', '-l', '1', '-png', base, os.path.join(t, 'p1')], check=True)
    p1 = Image.open(sorted(glob.glob(os.path.join(t, 'p1*.png')))[0]).convert('RGB').resize((W, HH))
    d = ImageDraw.Draw(p1); f = fnt(34, True); tw = d.textlength(change, font=f)
    hdr = os.environ.get('NARR_P1_HEADER', '')   # optional: repaint the base page-1 top-left header (e.g. new version number)
    if hdr:
        d.rectangle([110, 28, 1900, 104], fill='white')
        d.text((118, 38), hdr, font=fnt(int(os.environ.get('NARR_P1_HEADER_PX', '46')), True), fill=GREY)
    x0 = W - 120 - tw - 40
    d.rounded_rectangle([x0, 22, W - 120, 92], 18, fill=(226, 242, 228), outline=GREEN, width=4)
    d.text((x0 + 20, 38), change, font=f, fill=GREEN)
    save_pdf([p1], os.path.join(t, 'a_p1.pdf'))
    subprocess.run(['pdfseparate', '-f', '2', base, os.path.join(t, 'b_%03d.pdf')], check=True)
    save_pdf(text_pages(md, header), os.path.join(t, 'z_narr.pdf'))
    parts = [os.path.join(t, 'a_p1.pdf')] + sorted(glob.glob(os.path.join(t, 'b_*.pdf'))) + [os.path.join(t, 'z_narr.pdf')]
    subprocess.run(['pdfunite'] + parts + [out], check=True)

def appendix(base, out, md, header, cover):
    sha = hashlib.sha256(open(base, 'rb').read()).hexdigest()
    pg = Image.new('RGB', (W, HH), 'white'); d = ImageDraw.Draw(pg)
    d.text((MAR, 50), header, font=fnt(40, True), fill=GREY)
    d.rounded_rectangle([MAR, 200, W - MAR, 900], 40, fill=(232, 244, 234), outline=GREEN, width=8)
    d.text((MAR + 80, 260), 'APPROVED — unchanged', font=fnt(120, True), fill=GREEN)
    d.text((MAR + 80, 440), f'Appendix to {os.path.basename(base)}', font=fnt(60, True), fill=INK)
    d.text((MAR + 80, 540), f'sha256 {sha}', font=fnt(38), fill=GREY)
    yy = 640
    for l in textwrap.wrap(cover, 110): d.text((MAR + 80, yy), l, font=fnt(40), fill=INK); yy += 56
    yy = 1000
    for l in ['This appendix adds two written sections required by VISUAL_NARRATION_STANDARD.md (Hadi 2026-12-13 21:41):',
              '1. VISUAL STORY — per beat with film time: camera, every asset, frame position, how it appears, moves, transforms, leaves.',
              '2. WHY IT WORKS — what the picture carries that the words do not; setups, payoffs, recall, reveals.',
              'It describes the approved visuals only. Panels, balloons, transcript and stamped art live in the approved PDF and are not re-issued here.']:
        for i, w in enumerate(textwrap.wrap(l, 120)): d.text((MAR + (0 if i == 0 else 40), yy), w, font=fnt(44), fill=INK); yy += 62
        yy += 20
    save_pdf([pg] + text_pages(md, header), out)

if __name__ == '__main__':
    mode, base, out, md, header, line = sys.argv[1:7]
    (rebuild if mode == 'rebuild' else appendix)(base, out, md, header, line)
    print(out, hashlib.sha256(open(out, 'rb').read()).hexdigest())
