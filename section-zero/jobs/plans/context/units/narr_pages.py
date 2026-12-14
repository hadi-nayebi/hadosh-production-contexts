#!/usr/bin/env python3
"""Visual-narration pages for unit PDFs (VISUAL_NARRATION_STANDARD.md, Hadi 2026-12-13 21:41; rows 28645/28685/28725/28765/28805).
Two modes, both leave every panel/balloon/transcript/stamped-art page BYTE-IDENTICAL (pages are split out of the base PDF
with pdfseparate and re-joined with pdfunite; nothing is re-lettered or re-rendered):
  rebuild : narr_pages.py rebuild <base.pdf> <out.pdf> <VISUAL_NARRATION.md> "<header>" "<page-1 change line>"
            -> page 1 = base page 1 rasterised at 300 dpi + one green change line drawn in the free header strip;
               pages 2..N = base pages unchanged; then the narration rendered as text pages.
  appendix: narr_pages.py appendix <approved.pdf> <out.pdf> <VISUAL_NARRATION.md> "<header>" "<cover line>"
            -> cover page + narration pages only; the approved PDF itself is not touched (approval unchanged).
Narration md: '# ' = section (VISUAL STORY / WHY IT WORKS), '## ' = beat heading, '- ' bullets, '**' stripped.
"""
import sys, os, subprocess, tempfile, textwrap, glob, hashlib
from PIL import Image, ImageDraw, ImageFont
W, HH = 3508, 2480
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fnt = lambda s, b=False: ImageFont.truetype(FB if b else F, s)
INK, GREY, GREEN, AMBER = (25, 25, 25), (105, 105, 105), (30, 110, 50), (150, 95, 10)
MAR, TOP, GUT = 150, 170, 120
COLW = (W - 2 * MAR - GUT) // 2

def parse(md):
    out = []
    for raw in open(md, encoding='utf-8').read().splitlines():
        s = raw.rstrip().replace('**', '').replace('`', '')
        if not s.strip(): out.append(('gap', '')); continue
        if s.startswith('# '): out.append(('h1', s[2:].strip()))
        elif s.startswith('## '): out.append(('h2', s[3:].strip()))
        elif s.startswith('### '): out.append(('h2', s[4:].strip()))
        elif s.lstrip().startswith('- '): out.append(('li', s.lstrip()[2:]))
        elif s.startswith('>'): out.append(('note', s.lstrip('> ')))
        else: out.append(('p', s))
    return out

STY = {'h1': (64, True, INK, 30), 'h2': (42, True, AMBER, 34), 'p': (37, False, INK, 52), 'li': (37, False, INK, 52), 'note': (32, False, GREY, 52)}
def text_pages(md, header):
    items = parse(md); pages = []
    def newpage():
        pg = Image.new('RGB', (W, HH), 'white'); d = ImageDraw.Draw(pg)
        d.text((MAR, 50), f'{header} · narration p{len(pages) + 1}', font=fnt(40, True), fill=GREY)
        pages.append(pg); return d
    d = newpage(); col, y = 0, TOP
    def place(lines, size, bold, colr, lh, before=0, indent=0, bullet=False):
        nonlocal d, col, y
        need = before + len(lines) * lh
        if y + need > HH - 110:
            if col == 0: col, y = 1, TOP
            else: d = newpage(); col, y = 0, TOP
            before = 0
        y += before; x = MAR + col * (COLW + GUT)
        for i, l in enumerate(lines):
            if y + lh > HH - 110:
                if col == 0: col, y = 1, TOP
                else: d = newpage(); col, y = 0, TOP
                x = MAR + col * (COLW + GUT)
            d.text((x + indent + (0 if i == 0 or not bullet else 34), y), (('• ' if bullet and i == 0 else '') + l), font=fnt(size, bold), fill=colr); y += lh
    for kind, s in items:
        if kind == 'gap': y += 16; continue
        size, bold, colr, extra = STY[kind]
        f = fnt(size, bold); avg = f.getlength('abcdefghijklmnopqrstuvwxyz ') / 27
        wrapw = max(20, int((COLW - (40 if kind == 'li' else 0)) / avg))
        lines = textwrap.wrap(s, wrapw) or ['']
        if kind == 'h1':
            if y > TOP + 200 or col == 1:  # each section starts a fresh page
                d = newpage(); col, y = 0, TOP
            place(lines, size, bold, colr, size + 26, 0); d.line([MAR + col * (COLW + GUT), y + 4, MAR + col * (COLW + GUT) + COLW, y + 4], fill=AMBER, width=5); y += 30
        elif kind == 'h2': place(lines, size, bold, colr, size + 14, 26)
        else: place(lines, size, bold, colr, extra, 0, 0, kind == 'li')
    return pages

def save_pdf(imgs, path):
    imgs[0].save(path, 'PDF', resolution=300, save_all=True, append_images=imgs[1:])

def rebuild(base, out, md, header, change):
    t = tempfile.mkdtemp()
    subprocess.run(['pdftoppm', '-r', '300', '-f', '1', '-l', '1', '-png', base, os.path.join(t, 'p1')], check=True)
    p1 = Image.open(sorted(glob.glob(os.path.join(t, 'p1*.png')))[0]).convert('RGB').resize((W, HH))
    d = ImageDraw.Draw(p1); f = fnt(34, True); tw = d.textlength(change, font=f)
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
