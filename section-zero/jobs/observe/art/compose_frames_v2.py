#!/usr/bin/env python3
"""P022 v2 (Hadi 00:03): 'inside the tree of origins' frames. Labels: boat (amber parent origin),
-ness (violet parent origin), boatness (the node both feed). <=3 words, no boxes. Concept references only."""
import glob, os
from PIL import Image, ImageDraw, ImageFont
from compose_frames import glow_text, P, SANS, MONO, OUT

SRC = '/tmp/p022/v2'
S = {
 'A_cosmic-web': dict(g='a2-cosmic', font=SANS, amber='#FFC46B', violet='#B79CFF', ink='#FFF1D0',
     node=(500, 461), boat=(240, 111), ness=(840, 235), tag='A  ·  cosmic web  ·  inside the tree  ·  concept reference'),
 'B_brainbow': dict(g='b2-brainbow', font=SANS, amber='#FFB347', violet='#C77DFF', ink='#FFF4E0',
     node=(512, 446), boat=(264, 367), ness=(845, 289), tag='B  ·  fluorescent neurons  ·  inside the tree  ·  concept reference'),
 'C_datamatics': dict(g='c2-datamatics', font=MONO, amber='#FFB000', violet='#A98BFF', ink='#FFFFFF',
     node=(503, 400), boat=(284, 252), ness=(665, 292), tag='C  ·  datamatics hairline  ·  inside the tree  ·  concept reference'),
 'D_bioluminescent-glass': dict(g='d2-biolum', font=SANS, amber='#FFB86B', violet='#B48CFF', ink='#FFF4E6',
     node=(522, 479), boat=(248, 340), ness=(836, 266), tag='D  ·  bioluminescent glass  ·  inside the tree  ·  concept reference'),
}

for name, s in S.items():
    src = sorted(glob.glob(f"{SRC}/media-generation-{s['g']}*.webp"))[0]
    im = Image.open(src).convert('RGB').resize((1080, 1920), Image.LANCZOS).convert('RGBA')
    W, H = im.size
    big = ImageFont.truetype(s['font'], 58)
    med = ImageFont.truetype(s['font'], 44)
    tagf = ImageFont.truetype(s['font'], 22)
    nx, ny = P(s['node'], W, H)
    glow_text(im, (nx, ny + 92), 'boatness', big, s['ink'], 'mm', glow=12)
    bx, by = P(s['boat'], W, H)
    glow_text(im, (bx, by + 70), 'boat', med, s['amber'], 'mm')
    vx, vy = P(s['ness'], W, H)
    glow_text(im, (min(vx, W - 90), vy + 70), '-ness', med, s['violet'], 'mm')
    ImageDraw.Draw(im).text((W / 2, H - 46), s['tag'], font=tagf, fill=(255, 255, 255, 110), anchor='mm')
    out = f'{OUT}/frame_{name}_inside_1080x1920.png'
    im.convert('RGB').save(out, optimize=True)
    crop_h = 607
    top = int(max(0, min(H - crop_h, (by + vy) / 2 + (ny - (by + vy) / 2) / 2 - crop_h / 2)))
    im.crop((0, top, 1080, top + crop_h)).resize((1920, 1080), Image.LANCZOS).convert('RGB').save(
        f'{OUT}/frame_{name}_inside_16x9.jpg', quality=90)
    print(out)
