"""The reference board, round 2 (review-bible-v1 4.2): outside references as links and written descriptions of the
specific quality we take from each (no copied images), our own targets (the best frames of this round), and the
working palette cut to 14 film colours and 4 meaning colours, each with its L* on a value strip.
usage: python3.13 ref_board.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import compose as C

B = '/home/claude/q4/wt/studio/04-style/bible'
R = B+'/renders/v2'
REFS = [
    ('Spring (Blender Studio, 2019)', 'https://studio.blender.org/films/spring/',
     'Painted skies and mountain clouds: cloud masses grouped into two or three values, soft alpha edges against the sky, light that falls off by distance. We take: the value grouping of our cumulus (lit, mid, base) and the soft silhouette edge.'),
    ('Project Gold, cloud brushstrokes (Blender Studio)', 'https://studio.blender.org/projects/gold/production-log/279/',
     'A production log on painting clouds as stylised 3D forms with brushstroke breakup. We take: breakup inside a value group by broad dabs, never noise or speckle.'),
    ('Wing It! shading (Blender Studio, 2023)', 'https://studio.blender.org/films/wing-it/production-log/233',
     'Shading notes: colour-led surfaces, a limited number of shadow shapes, painted texture in the shader. We take: one painted ramp per material with a soft terminator and few shadow shapes; paper grain as a quiet overlay.'),
    ('Partly Cloudy (Pixar, 2009)', 'https://en.wikipedia.org/wiki/Partly_Cloudy',
     'Clouds as characters: soft, bright cumulus with readable lit tops and gentle shaded bases, appealing to a general audience. We take: the cloud as a warm, friendly presence, never a threat.'),
    ('The Wild Robot (DreamWorks, 2024): painterly look', 'https://www.creativebloq.com/3d/3d-animation/creating-the-artisan-aesthetic-for-the-wild-robot',
     'A 3D feature that reads as painted: shapes simplified into brush-defined masses, texture where it helps the read, quiet backgrounds. We take: simplify inside a shape, keep detail for silhouettes.'),
    ('Stylized Organic Environments in The Wild Robot (SIGGRAPH 2025 talk)', 'https://history.siggraph.org/?p=227388',
     'How foliage and environments were made to read as painted. We take: trees as a few painted clusters with a lit and a shaded side, never a ball of noise.'),
    ('Kazuo Oga, background art (Studio Ghibli)', 'https://gurneyjourney.blogspot.com/2018/05/painting-in-ghibli-style.html',
     'Painted cumulus with crisp cauliflower tops and soft, cool bases; towns as quiet value shapes under big skies. We take: the cumulus silhouette (crisp tops, soft flat base) and the background as a quiet stage.'),
    ('What Kazuo Oga thinks about when he thinks about backgrounds', 'https://animationobsessive.substack.com/p/what-kazuo-oga-thinks-about-when',
     'An essay on how a background serves the characters. We take: the stage is quieter than the character in value and saturation; the token cloud and the words own the brightest, warmest pixels.'),
]
FILM = [('sky zenith', '#5F5B86'), ('sky low', '#C2A9B6'), ('afterglow', '#F0BE98'), ('haze', '#A99CB4'), ('shade (act 1)', '#B8A8C4'),
        ('brick', '#A86C5A'), ('cream plaster', '#D6C6A8'), ('ochre plaster', '#BCA58A'), ('pale stone', '#C8BCA8'), ('slate', '#5C5A66'),
        ('cobble', '#7C7280'), ('foliage', '#5E7A56'), ('cloud top', '#F8EADF'), ('cloud base', '#4E4058')]
MEANING = [('words (cream)', '#FCF3E0'), ('tokens (honey)', '#E8A94A'), ('current (electric)', '#CFE0F2'), ('ink', '#3A2E26')]


def Lstar(hx):
    r, g, b = [int(hx[i:i+2], 16)/255 for i in (1, 3, 5)]
    lin = [c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4 for c in (r, g, b)]
    Y = 0.2126*lin[0]+0.7152*lin[1]+0.0722*lin[2]
    return 116*Y**(1/3)-16 if Y > 0.008856 else 903.3*Y


def palette(w=2800):
    ent = FILM + MEANING
    sw, gap = 130, 22
    im = Image.new('RGB', (w, 520), C.PAPER); d = ImageDraw.Draw(im)
    f = C.font(C.SANS, 18); fb = C.font(C.SANSB, 18)
    d.text((0, 0), 'Working palette: 14 film colours, 4 meaning colours (one meaning each), with L*', font=C.font(C.LORA, 28), fill=C.INK)
    for i, (n, hx) in enumerate(ent):
        x = i*(sw+gap)
        if x+sw > w:
            break
        rgb = tuple(int(hx[k:k+2], 16) for k in (1, 3, 5))
        d.rounded_rectangle((x, 50, x+sw, 150), radius=10, fill=rgb, outline=(200, 190, 180) if i >= len(FILM) else None, width=3)
        d.text((x, 156), n, font=fb, fill=C.INK)
        d.text((x, 178), f'{hx}  L* {Lstar(hx):.0f}', font=f, fill=C.MUTED)
    # value strip: every colour placed at its L*
    y0 = 250
    def grey_of(L):  # sRGB grey whose L* is L (so the strip is a true L* scale)
        Y = ((L+16)/116)**3 if L > 8 else L/903.3
        c = 12.92*Y if Y <= 0.0031308 else 1.055*Y**(1/2.4)-0.055
        return int(round(255*min(1, max(0, c))))
    for v in range(0, 101):
        g = grey_of(v)
        d.rectangle((v*(w-40)/100, y0, (v+1)*(w-40)/100, y0+40), fill=(g, g, g))
    # labels: sorted by L*, each on the first level whose last label ends left of it
    spans = []  # per level: label spans; labels drawn last on a paper box, so ticks pass behind them
    placed = []
    for (n, hx) in sorted(ent, key=lambda e: Lstar(e[1])):
        x = Lstar(hx)*(w-40)/100
        tw = d.textlength(n, font=f)+14
        lv = 0
        while lv < len(spans) and any(a-4 <= x+tw and x-4 <= b for (a, b) in spans[lv]):
            lv += 1
        if lv == len(spans):
            spans.append([])
        spans[lv].append((x, x+4+tw))
        placed.append((n, x, lv, tw))
    for (n, x, lv, tw) in placed:
        d.line((x, y0+40, x, y0+60+lv*24), fill=C.INK, width=2)
    for (n, x, lv, tw) in placed:
        d.rectangle((x+3, y0+46+lv*24, x+tw-6, y0+66+lv*24), fill=C.PAPER)
        d.text((x+4, y0+44+lv*24), n, font=f, fill=C.INK)
    return im


def ref_panel(title, url, text, w=900):
    tmp = Image.new('RGB', (10, 10)); d = ImageDraw.Draw(tmp)
    f = C.font(C.SANS, 22); ft = C.font(C.LORA, 28); fu = C.font(C.SANS, 19)
    lines = C.wrap(d, text, f, w-40)
    H = 40 + 36 + 30 + len(lines)*30 + 30
    im = Image.new('RGB', (w, H), (246, 242, 234)); d = ImageDraw.Draw(im)
    while d.textlength(title, font=ft) > w-40 and ft.size > 18:
        ft = C.font(C.LORA, ft.size-1)
    d.text((20, 18), title, font=ft, fill=C.INK)
    d.text((20, 60), url, font=fu, fill=(80, 96, 150))
    for k, ln in enumerate(lines):
        d.text((20, 98+k*30), ln, font=f, fill=C.INK)
    return im


P = [dict(img=ref_panel(t, u, x), caption='') for (t, u, x) in REFS]
ours = [(R+'/hero/hero_v2.png', 'Our target: the hero frame, round 2 (the lighter key, the deck over the city, her contact shadow, the word over the shaded wall).'),
        (R+'/cloud/final/v2_face.png', 'Our target: the cumulus face (cream tops, lavender mid, mauve-grey base).'),
        (R+'/chars/faces.png', 'Our target: her expressions.'),
        (R+'/city/skyline.png', 'Our target: the skyline under the deck.')]
for p, c in ours:
    if os.path.exists(p):
        P.append(dict(img=p, caption=c))
out, h = C.sheet(B+'/reference-board.jpg', 'Reference board, round 2: what "finished" means',
                 'Outside references as links with the one quality we take from each (no images copied); then our own target frames from this round. Paint-over keys come next round.',
                 P, cols=3, panel_w=900, extra_h=460)
pal = palette(out.width-96)
out.paste(pal, (48, out.height-460))
out.save(B+'/reference-board.jpg', quality=90)
print('REF ok', out.size)
