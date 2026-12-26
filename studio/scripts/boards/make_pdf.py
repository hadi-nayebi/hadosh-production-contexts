"""Contact sheet: studio/02-boards/boards.pdf, 4 boards per page, each with its script
line and time underneath. Key frames first, then one board per script line."""
import json
import os
import re
import sys
from reportlab.lib.pagesizes import landscape, A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = '/home/claude/q4/wt/studio/02-boards'
FD = '/mnt/skills/examples/canvas-design/canvas-fonts/'
pdfmetrics.registerFont(TTFont('WS', FD+'WorkSans-Regular.ttf'))
pdfmetrics.registerFont(TTFont('WSB', FD+'WorkSans-Bold.ttf'))

# script lines from the locked script table
lines = {}
for row in open('/home/claude/q4/wt/studio/01-script/script-v8.md', encoding='utf-8'):
    m = re.match(r'\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|', row)
    if m:
        lines[m.group(1)] = m.group(2)
lines['pre'] = '(music fades in; she types and presses Enter)'

log = json.load(open(os.path.join(OUT, 'render-log-all.json')))


def mmss(t):
    m = int(t // 60)
    return f'{m}:{t-60*m:04.1f}'


def wrap(c, text, font, size, width):
    words, out, cur = text.split(), [], ''
    for w in words:
        trial = (cur+' '+w).strip()
        if c.stringWidth(trial, font, size) <= width:
            cur = trial
        else:
            out.append(cur); cur = w
    if cur:
        out.append(cur)
    return out


import campath   # noqa: E402

pw, ph = landscape(A4)
c = canvas.Canvas(os.path.join(OUT, 'boards.pdf'), pagesize=(pw, ph))
c.setTitle('Quadrillion storyboards (shot plan rev 5)')
M = 22
cw, chh = (pw-3*M)/2, (ph-3*M-16)/2
iw = cw
ih = iw*1440/2304
sections = [('Key frames (shot plan §6, K1-K13)', [r for r in log if r['id'].startswith('K')]),
            ('One board per script line (v8)', [r for r in log if r['id'].startswith('L')])]
for title, items in sections:
    for p0 in range(0, len(items), 4):
        c.setFont('WSB', 10)
        c.drawString(M, ph-M+4, f'QUADRILLION storyboards  |  {title}  |  shot plan rev 5, times on the recorded v8 take')
        for k, r in enumerate(items[p0:p0+4]):
            col, row = k % 2, k // 2
            x = M+col*(cw+M)
            ytop = ph-M-12-row*(chh+M)
            from PIL import Image
            im = Image.open(r['path']).convert('RGB').resize((1400, 875), Image.LANCZOS)
            tmp = '/tmp/pdf_'+r['id']+'.jpg'
            im.save(tmp, quality=88)
            c.drawImage(ImageReader(tmp), x, ytop-ih, width=iw, height=ih)
            ln = str(r['line'])
            seg = campath.segment(r['t'])
            c.setFont('WSB', 9)
            cap = f"{r['id']}   Line {ln}   {mmss(r['t'])}   {seg}   {r['title']}"
            if c.stringWidth(cap, 'WSB', 9) > iw:          # keep the caption inside its column
                while c.stringWidth(cap+'...', 'WSB', 9) > iw:
                    cap = cap[:-1]
                cap = cap.rstrip()+'...'
            c.drawString(x, ytop-ih-12, cap)
            c.setFont('WS', 8.5)
            for i, t in enumerate(wrap(c, '"'+lines.get(ln, '')+'"', 'WS', 8.5, iw)[:3]):
                c.drawString(x, ytop-ih-24-i*10.5, t)
        c.showPage()
c.save()
print('pages written')
