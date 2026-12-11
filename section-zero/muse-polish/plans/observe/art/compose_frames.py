#!/usr/bin/env python3
"""P022 concept frames: place <=5 words inside each generated concept image (no boxes),
1080x1920 portrait + 1920x1080 crop, plus palette swatch strips. Concept references only, not assets."""
import glob, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC = '/tmp/p022'
OUT = os.path.expanduser('~/workspace/your_files/section-zero/art')
os.makedirs(OUT, exist_ok=True)
F = '/usr/share/fonts/truetype/noto/'
SANS = F + 'NotoSans-Medium.ttf'
MONO = F + 'NotoSansMono-Regular.ttf' if os.path.exists(F + 'NotoSansMono-Regular.ttf') else SANS

# style: (file glob, font, colours, label points in 0-1000 grid: tip(boat), mid(things people make), violet(ness), tag)
STYLES = {
 'A_cosmic-web': dict(g='a-cosmic', font=SANS, amber='#FFC46B', violet='#B79CFF', ink='#F4E9FF',
     boat=(593, 775), mid=(560, 644), ness=(852, 582), tag='A  ·  cosmic web  ·  concept reference'),
 'B_brainbow': dict(g='b-brainbow', font=SANS, amber='#FFB347', violet='#C77DFF', ink='#F2F2F2',
     boat=(530, 694), mid=(493, 432), ness=(865, 690), tag='B  ·  fluorescent neurons  ·  concept reference'),
 'C_datamatics': dict(g='c-ikeda', font=MONO, amber='#FFB000', violet='#A98BFF', ink='#FFFFFF',
     boat=(542, 903), mid=(590, 511), ness=(907, 682), tag='C  ·  datamatics hairline  ·  concept reference'),
 'D_bioluminescent-glass': dict(g='d-biolum', font=SANS, amber='#FFB86B', violet='#B48CFF', ink='#E6FBFF',
     boat=(466, 822), mid=(603, 420), ness=(106, 688), tag='D  ·  bioluminescent glass  ·  concept reference'),
}
# palettes (hex) chosen per style; doc explains roles
PALETTES = {
 'A_cosmic-web': [('void', '#0B0718'), ('haze', '#1E1440'), ('filament', '#6B4FB3'), ('gold', '#FFC46B'), ('core', '#FFF1D0'), ('ness violet', '#B79CFF')],
 'B_brainbow': [('void', '#000000'), ('cyan', '#3FE0D0'), ('magenta', '#E040A0'), ('yellow', '#FFE45C'), ('amber lit', '#FFB347'), ('ness violet', '#C77DFF')],
 'C_datamatics': [('void', '#000000'), ('hairline', '#8A8A8A'), ('mark', '#E8E8E8'), ('white', '#FFFFFF'), ('amber', '#FFB000'), ('ness violet', '#A98BFF')],
 'D_bioluminescent-glass': [('abyss', '#02101A'), ('midwater', '#0A2A3D'), ('glass', '#7FD6E8'), ('glow cyan', '#2EE6FF'), ('amber lit', '#FFB86B'), ('ness violet', '#B48CFF')],
}

def glow_text(base, xy, text, font, fill, anchor, glow=10):
    layer = Image.new('RGBA', base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.text(xy, text, font=font, fill=fill, anchor=anchor)
    blur = layer.filter(ImageFilter.GaussianBlur(glow))
    shadow = Image.new('RGBA', base.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(shadow)
    ds.text(xy, text, font=font, fill=(0, 0, 0, 230), anchor=anchor, stroke_width=4, stroke_fill=(0, 0, 0, 200))
    shadow = shadow.filter(ImageFilter.GaussianBlur(6))
    base.alpha_composite(shadow); base.alpha_composite(blur); base.alpha_composite(blur); base.alpha_composite(layer)

def P(pt, W, H):
    return (pt[0] / 1000 * W, pt[1] / 1000 * H)

def frame(name, s):
    src = sorted(glob.glob(f"{SRC}/media-generation-{s['g']}*.webp"))[0]
    im = Image.open(src).convert('RGB').resize((1080, 1920), Image.LANCZOS).convert('RGBA')
    W, H = im.size
    big = ImageFont.truetype(s['font'], 54)
    mid = ImageFont.truetype(s['font'], 36)
    tagf = ImageFont.truetype(s['font'], 22)
    bx, by = P(s['boat'], W, H)
    glow_text(im, (bx + 34, by + 4), 'boat', big, s['amber'], 'lm')
    mx, my = P(s['mid'], W, H)
    side = 'rm' if mx > W * 0.5 else 'lm'
    off = -30 if side == 'rm' else 30
    # put category label on the side with more empty space
    glow_text(im, (mx + (30 if mx < W * 0.62 else -30), my), 'things people make', mid,
              s['amber'] + 'D0', 'lm' if mx < W * 0.62 else 'rm', glow=8)
    nx, ny = P(s['ness'], W, H)
    glow_text(im, (nx + (-26 if nx > W * 0.5 else 26), ny - 34), '-ness', big, s['violet'],
              'rm' if nx > W * 0.5 else 'lm')
    d = ImageDraw.Draw(im)
    d.text((W / 2, H - 46), s['tag'], font=tagf, fill=(255, 255, 255, 110), anchor='mm')
    out = f'{OUT}/frame_{name}_1080x1920.png'
    im.convert('RGB').save(out, optimize=True)
    # 16:9 crop centred on the lit lineage
    cy = int((my + by) / 2)
    crop_h = int(1080 * 1080 / 1920)  # 607 px band of the 1080-wide frame
    top = max(0, min(H - crop_h, cy - crop_h // 2))
    c = im.crop((0, top, 1080, top + crop_h)).resize((1920, 1080), Image.LANCZOS)
    c.convert('RGB').save(f'{OUT}/frame_{name}_16x9.jpg', quality=90)
    return out

def swatches():
    f = ImageFont.truetype(SANS, 22)
    fb = ImageFont.truetype(SANS, 28)
    rows = len(PALETTES)
    img = Image.new('RGB', (1500, 60 + rows * 170), '#101014')
    d = ImageDraw.Draw(img)
    for r, (name, pal) in enumerate(PALETTES.items()):
        y = 40 + r * 170
        d.text((30, y), name.replace('_', '  '), font=fb, fill='#EDEDED')
        for i, (role, hx) in enumerate(pal):
            x = 30 + i * 240
            d.rectangle((x, y + 40, x + 220, y + 110), fill=hx)
            d.text((x, y + 116), f'{role}  {hx}', font=f, fill='#BDBDBD')
    img.save(f'{OUT}/palettes_swatch_strip.png')

if __name__ == '__main__':
    for n, s in STYLES.items():
        print(frame(n, s))
    swatches()
