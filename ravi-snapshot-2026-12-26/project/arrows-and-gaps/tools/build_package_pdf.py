"""Build the large-print lock package PDF from PACKAGE.md.
Usage: python3 build_package_pdf.py   (rebuild after editing PACKAGE.md or replacing proof images)
Side-by-side images are split into stacked halves so each reads at full page width;
any proof with a -phone.png twin also gets its phone-width strip.
"""
import re, html, os, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont
FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 44)

SMALL = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)

def captioned(im, text, q, small=False):
    w, h = im.size; top = 34 if small else 70
    c = Image.new('RGB', (w, h + top), 'white'); c.paste(im.convert('RGB'), (0, top))
    ImageDraw.Draw(c).text((4, 5) if small else (8, 10), text, fill='#111111', font=SMALL if small else FONT); c.save(q)
AG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(AG, 'PACKAGE.md')
OUT = os.path.expanduser('~/workspace/goals/section-zero-blender-film/files/Lock-Package-Units-1-6.pdf')
TMP = '/tmp/lockpkg'
shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP)

def inl(t):
    t = html.escape(t, quote=False)
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)

PHONE_W = 400  # px at 96 dpi = 10.6 cm: the true phone-strip width, one frame per row

def image_block(rel):
    p = os.path.join(AG, rel); k = os.path.basename(p)[:-4]
    im = Image.open(p); w, h = im.size
    out = ''
    if k == 'label-choice':
        # top: two full frames (A | B); bottom: each phone-width strip at x 16 / 1318, y 847-1071
        top = im.crop((0, 0, w, 792))
        for i, c in enumerate(('A: axis names 24 px, boat names 16 px', 'B: axis names 16 px, boat names 20 px')):
            q = f'{TMP}/{k}-{i}.png'; captioned(top.crop((i * w // 2, 76, (i + 1) * w // 2, 792)), c, q)
            out += f'<p><img src="file://{q}" width="100%"></p>'
        for i, (x, c) in enumerate(((16, 'A at phone size'), (1318, 'B at phone size'))):
            q = f'{TMP}/{k}-phone-{i}.png'; captioned(im.crop((x, 847, x + 398, 1071)), c, q, small=True)
            out += f'<p><img src="file://{q}" width="{PHONE_W}"></p>'
        return out
    for i, c in enumerate(('Before (old)', 'After (new)')):
        q = f'{TMP}/{k}-{i}.png'; captioned(im.crop((i * w // 2, 0, (i + 1) * w // 2, h)), c, q)
        out += f'<p><img src="file://{q}" width="100%"></p>'
    ph = p[:-4] + '-phone.png'
    if os.path.exists(ph):
        pim = Image.open(ph); pw, phh = pim.size
        for i, c in enumerate(('Phone size, old', 'Phone size, new')):
            q = f'{TMP}/{k}-phone-{i}.png'
            captioned(pim.crop((i * pw // 2, 28, (i + 1) * pw // 2, phh)), c, q, small=True)
            out += f'<p><img src="file://{q}" width="{PHONE_W}"></p>'
    return out

o = ['<html><head><meta charset="utf-8"><style>body{font-family:"DejaVu Sans";font-size:15pt;line-height:1.35;color:#111} h1{font-size:26pt} h2{font-size:21pt;color:#132B39;page-break-before:always;margin-top:0} h3{font-size:17pt;color:#7a4510;margin-top:18pt} p,li{font-size:15pt;margin-top:2pt;margin-bottom:4pt} li{margin-bottom:3pt} td,th{font-size:14pt;border:1px solid #888;padding:4pt} table{border-collapse:collapse}</style></head><body>']
inlist = intable = False; first_h2 = True
for s in (l.rstrip() for l in open(SRC).read().split('\n')):
    if s.startswith('> '):
        o.append('<p style="background:#FBEFD6;border:2px solid #7a4510;padding:6pt;margin:0">' + inl(s[2:]) + '</p>'); continue
    if s.startswith('- '):
        if not inlist: o.append('<ul>'); inlist = True
        o.append('<li>' + inl(s[2:]) + '</li>'); continue
    if inlist: o.append('</ul>'); inlist = False
    if s.startswith('|'):
        cells = [c.strip() for c in s.strip('|').split('|')]
        if all(re.fullmatch(r'-+', c) for c in cells): continue
        tag = 'td' if intable else 'th'
        if not intable: o.append('<table width="100%">'); intable = True
        o.append('<tr>' + ''.join(f'<{tag}>{inl(c)}</{tag}>' for c in cells) + '</tr>'); continue
    if intable: o.append('</table>'); intable = False
    m = re.match(r'!\[(.*?)\]\((.*?)\)', s)
    if m: o.append(image_block(m.group(2))); continue
    if s.startswith('### '): o.append('<h3>' + inl(s[4:]) + '</h3>'); continue
    if s.startswith('## '):
        o.append(('<h2 style="page-break-before:auto">' if first_h2 else '<h2>') + inl(s[3:]) + '</h2>'); first_h2 = False; continue
    if s.startswith('# '): o.append('<h1>' + inl(s[2:]) + '</h1>'); continue
    if s.startswith('**Proof'): o.append('<p style="page-break-before:always">' + inl(s) + '</p>'); continue
    if s: o.append('<p>' + inl(s) + '</p>')
if inlist: o.append('</ul>')
if intable: o.append('</table>')
o.append('</body></html>')
hp = f'{TMP}/Lock-Package-Units-1-6.html'; open(hp, 'w').write('\n'.join(o))
subprocess.run(['soffice', '--headless', '--infilter=HTML (StarWriter)', '--convert-to', 'pdf:writer_pdf_Export', '--outdir', TMP, hp], check=True, capture_output=True, timeout=240)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
shutil.copy(f'{TMP}/Lock-Package-Units-1-6.pdf', OUT)
pages = subprocess.run(['pdfinfo', OUT], capture_output=True, text=True).stdout
print(OUT, [l for l in pages.splitlines() if l.startswith('Pages')])
