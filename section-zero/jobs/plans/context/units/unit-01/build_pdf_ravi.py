#!/usr/bin/env python3
"""Unit 1 storyboard PDF (Ravi build): panel_list.json + frames pNN.jpg + '+os.environ.get('DESC','desc_v0.json')+' -> A4 landscape 2x2 pages + description + appendix.
usage: build_pdf_ravi.py <frames_dir> <out.pdf> <version>"""
import json, sys, textwrap, os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__))
fr, out, ver = sys.argv[1], sys.argv[2], sys.argv[3]
P = json.load(open(os.path.join(H, 'panel_list.json'))); P = P.get('panels', P)
D = json.load(open(os.path.join(H, ''+os.environ.get('DESC','desc_v0.json')+'')))
W, HH = 3508, 2480; MM = W/297
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fnt = lambda s, b=False: ImageFont.truetype(FB if b else F, s)
mar, gut, strip = int(10*MM), int(5*MM), int(7*MM)
pw = (W-2*mar-gut)//2; ph = int(pw*9/16); top = (HH-2*(ph+strip)-gut)//2 + 20

def balloon(img, text, slot):
    d = ImageDraw.Draw(img, 'RGBA'); f = fnt(46, True)
    lines = textwrap.wrap(text.upper(), 24)
    lh = 56; lw = max(d.textlength(l, font=f) for l in lines)
    bw, bh = int(lw+80), int(lh*len(lines)+56)
    x = 36 if slot == 0 else img.width-bw-36; y = 30
    fill = (255, 255, 255, 240); ink = (25, 25, 25, 255)
    d.rounded_rectangle([x-4, y-4, x+bw+4, y+bh+4], 54, fill=ink)
    tx = x+bw//4
    d.polygon([(tx, y+bh), (tx+56, y+bh), (tx-24, y+bh+64)], fill=ink)
    d.rounded_rectangle([x, y, x+bw, y+bh], 50, fill=fill)
    d.polygon([(tx+5, y+bh-4), (tx+50, y+bh-4), (tx-14, y+bh+52)], fill=fill)
    for i, l in enumerate(lines):
        d.text((x+40, y+28+i*lh), l, font=f, fill=ink)

pages = []
newp = lambda: (lambda p: (p, ImageDraw.Draw(p)))(Image.new('RGB', (W, HH), 'white'))
for s in range(0, len(P), 4):
    pg, d = newp()
    d.text((mar, 40), f'Section Zero · Unit 1 · {ver}', font=fnt(40, True), fill=(110, 110, 110))
    for k, p in enumerate(P[s:s+4]):
        n = p['panel']; x = mar+(k % 2)*(pw+gut); y = top+(k//2)*(ph+strip+gut)
        im = Image.open(os.path.join(fr, f'p{n:02d}.jpg')).convert('RGB').resize((pw, ph))
        for j, b in enumerate(p['balloons'][:2]): balloon(im, b['text'], j)
        pg.paste(im, (x, y)); d.rectangle([x, y, x+pw, y+ph], outline=(20, 20, 20), width=7)
        d.text((x+4, y+ph+14), f"{n}   {p['beat']}   {D[str(n)]['t']}", font=fnt(34), fill=(120, 120, 120))
    pages.append(pg)

def textpage(title, items):
    pg, d = newp(); y = 70
    d.text((mar, y), title, font=fnt(50, True), fill='black'); y += 110
    for head, body in items:
        for l in textwrap.wrap(head, 105): d.text((mar, y), l, font=fnt(38, True), fill='black'); y += 50
        for l in textwrap.wrap(body, 120): d.text((mar+40, y), l, font=fnt(35), fill=(45, 45, 45)); y += 46
        y += 22
        if y > HH-260: pages.append(pg); pg, d = newp(); y = 70
    pages.append(pg)

seen = []; items = []
for p in P:
    de = D[str(p['panel'])]; key = p['beat']
    if key in seen: continue
    seen.append(key)
    words = ' '.join(b['text'] for q in P if q['beat'] == key for b in q['balloons']).replace(' -- -- ', ' ').replace(' --', '').replace('-- ', '')
    items.append((f"{de['t']}  {key}   \u201c{words}\u201d", 'On screen / moving: ' + de['moves'] + '   [source: ' + de['src'] + ']'))
textpage('Written description: what is said, and what moves while it is said', items)
textpage('Appendix: status, open items, variants, metadata', [('•', a) for a in D['_appendix']])
pages[0].save(out, save_all=True, append_images=pages[1:], resolution=300)
print(out, len(pages), 'pages')
