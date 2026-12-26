"""Arc-trace evidence per label: strobe of the actual rendered flight (every 2nd frame) with the screen path overlaid.
Left = v4, right = v5. Run after assembly (uses logs/frame-sources.json for v5 and v4's)."""
import json, numpy as np
from PIL import Image, ImageDraw, ImageFont
V4 = '../unit1-ravi-v4/'
s5 = {int(k): v for k, v in json.load(open('logs/frame-sources.json')).items()}
s4 = {int(k): (v if v.startswith('/') else V4 + v) for k, v in json.load(open(V4 + 'logs/frame-sources.json')).items()}
p4 = json.load(open('logs/paths-v4.json')); p5 = json.load(open('logs/paths-v5.json'))
font = ImageFont.load_default()
LAB = [('B001 | Words', 'WORDS (out of the book)'), ('B001 | Numbers', 'NUMBERS (out of the CRT)'),
       ('B002 | English', 'ENGLISH (out of the book)'), ('B003 | First numbers', '"1, 2, 3..." (out of the CRT)')]
def strobe(src, r, color):
    lf, cf = r['launch_frame'], r['contact_frames'][0]
    bg = np.asarray(Image.open(src[lf - 1]).convert('RGB')).astype(np.int16)
    out = bg.copy()
    for f in range(lf + 1, cf + 1, 2):
        im = np.asarray(Image.open(src[f]).convert('RGB')).astype(np.int16)
        m = np.abs(im - bg).max(2) > 35
        out[m] = (0.55 * im[m] + 0.45 * out[m]).astype(np.int16)
    img = Image.fromarray(out.astype(np.uint8)); d = ImageDraw.Draw(img)
    pts = [tuple(x['px']) for x in r['frames'] if lf <= x['f'] <= cf and x['scale'] > 1e-3 or x['f'] == lf]
    d.line(pts, fill=color, width=3)
    for p in pts: d.ellipse([p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4], fill=color)
    return img, lf, cf
tiles = []
for name, label in LAB:
    a, l4, c4 = strobe(s4, p4[name], (255, 60, 60)); b, l5, c5 = strobe(s5, p5[name], (60, 230, 90))
    t = Image.new('RGB', (1280, 390), (15, 15, 15)); dr = ImageDraw.Draw(t)
    t.paste(a.resize((630, 354)), (0, 32)); t.paste(b.resize((630, 354)), (650, 32))
    dr.text((4, 4), 'BEFORE v4  %s  frames %d-%d (%d)  red = path, dots = 1 per frame' % (label, l4, c4, c4 - l4), fill=(255, 255, 255), font=font)
    dr.text((654, 4), 'AFTER v5  parabolic arc  frames %d-%d (%d)  green = path' % (l5, c5, c5 - l5), fill=(255, 255, 255), font=font)
    t.save('stills/arc-%s.png' % name.split('| ')[1].replace(' ', '-').lower()); tiles.append(t)
sheet = Image.new('RGB', (1280, 390 * len(tiles)))
for i, t in enumerate(tiles): sheet.paste(t, (0, 390 * i))
sheet.save('arc-traces.jpg', quality=85); print('arc-traces.jpg')
