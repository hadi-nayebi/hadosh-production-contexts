# python3 sbs.py before.png after.png out_stem "title" [crop x0,y0,x1,y1]
import sys
from PIL import Image, ImageDraw, ImageFont
b, a, stem, title = sys.argv[1:5]
crop = tuple(map(int, sys.argv[5].split(','))) if len(sys.argv) > 5 else None
B, A = Image.open(b).convert('RGB'), Image.open(a).convert('RGB')
try:
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
except Exception:
    F = ImageFont.load_default()
def pair(B, A, gap=16, head=56, f=F):
    w, h = B.size
    im = Image.new('RGB', (w * 2 + gap, h + head), (250, 247, 240))
    im.paste(B, (0, head)); im.paste(A, (w + gap, head))
    d = ImageDraw.Draw(im)
    d.text((12, 10), 'BEFORE', fill=(30, 30, 30), font=f)
    d.text((w + gap + 12, 10), 'AFTER (arrow standard)', fill=(30, 30, 30), font=f)
    return im
pair(B, A).save(stem + '.png')
# phone: each frame shown at 390 px wide (a phone held upright, full-width video)
pw = 390
pb, pa = (x.resize((pw, round(x.height * pw / x.width)), Image.LANCZOS) for x in (B, A))
try:
    f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
except Exception:
    f2 = F
pair(pb, pa, 8, 26, f2).save(stem + '-phone.png')
if crop:
    pair(B.crop(crop), A.crop(crop)).save(stem + '-zoom.png')
print('ok', stem)
