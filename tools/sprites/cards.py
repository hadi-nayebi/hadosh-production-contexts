"""Asset tool: the small job cards that fill the 'billions of searches' grid and the work river (U2).
Four distinct kinds (variety means variety): search, voice to text, long document to summary, translation.
Drawn at 512 x 320 with alpha, 4x supersampled. Run once; output in assets/sprites/card_*.png."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'assets', 'sprites'); S = 4; W, H = 512, 320
NAVY, EDGE, AMBER, CREAM, DIM = (16, 26, 48, 255), (242, 166, 74, 200), (242, 166, 74, 255), (243, 231, 211, 255), (243, 231, 211, 110)
MONO = os.path.join(ROOT, 'assets', 'fonts', 'IBMPlexMono-Medium.ttf')
def card(kind):
    im = Image.new('RGBA', (W*S, H*S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = lambda v: int(v*S)
    d.rounded_rectangle([s(6), s(6), s(W-6), s(H-6)], radius=s(28), fill=NAVY, outline=EDGE, width=s(5))
    if kind == 'search':
        d.rounded_rectangle([s(36), s(36), s(W-36), s(96)], radius=s(30), outline=CREAM, width=s(5))
        d.ellipse([s(54), s(50), s(84), s(80)], outline=AMBER, width=s(5)); d.line([s(80), s(76), s(92), s(88)], fill=AMBER, width=s(6))
        for i, w in enumerate([400, 360, 390, 250]): d.rounded_rectangle([s(40), s(128+i*42), s(40+w), s(146+i*42)], radius=s(9), fill=CREAM if i == 0 else DIM)
    if kind == 'voice':
        import math
        for i in range(22):
            h = 18 + 44*abs(math.sin(i*0.9)*math.cos(i*0.37)); x = 44 + i*20
            d.rounded_rectangle([s(x), s(90-h/2), s(x+10), s(90+h/2)], radius=s(5), fill=AMBER)
        for i, w in enumerate([410, 380, 300]): d.rounded_rectangle([s(40), s(170+i*42), s(40+w), s(188+i*42)], radius=s(9), fill=CREAM if i == 0 else DIM)
    if kind == 'doc':
        for k in range(3): d.rounded_rectangle([s(40+k*14), s(36+k*10), s(220+k*14), s(280-k*6)], radius=s(10), fill=(236, 227, 210, 255 - k*60))
        for i in range(9): d.rounded_rectangle([s(70), s(70+i*22), s(220), s(78+i*22)], radius=s(4), fill=(120, 110, 96, 200))
        d.polygon([s(262), s(140), s(300), s(160), s(262), s(180)], fill=AMBER)
        for i, w in enumerate([150, 130, 100]): d.rounded_rectangle([s(322), s(120+i*36), s(322+w), s(138+i*36)], radius=s(9), fill=CREAM)
    if kind == 'translate':
        f = ImageFont.truetype(MONO, s(64))
        d.rounded_rectangle([s(36), s(60), s(220), s(180)], radius=s(20), outline=CREAM, width=s(5)); d.text((s(88), s(82)), 'EN', font=f, fill=CREAM)
        d.rounded_rectangle([s(292), s(140), s(476), s(260)], radius=s(20), fill=AMBER); d.text((s(344), s(162)), 'ES', font=f, fill=NAVY)
        d.line([s(226), s(150), s(286), s(190)], fill=AMBER, width=s(6))
    im = im.resize((W, H), Image.LANCZOS); im.save(os.path.join(OUT, f'card_{kind}.png'))
for k in ['search', 'voice', 'doc', 'translate']: card(k)
print('cards written')
