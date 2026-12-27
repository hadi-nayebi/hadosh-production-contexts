"""U1-LETTER-PROOF contact sheet (plain Python + PIL). One row per proof frame:
  full frames  OLD (shipped Unit 1, what Hadi screenshotted) | FIX1 | GEN
  zoom crops   subject word x3 for OLD | FIX1 | GEN, and WORDS x3 likewise
Plus GEN-vs-FIX1 difference inside each crop (GEN should match FIX1: same fixes, same scene settings).
Missing images are drawn as labelled grey boxes so the sheet can be dry-run before the render.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
OUT = os.path.join(ROOT, 'unit1-build', 'proof', 'letters')
plan = json.load(open(os.path.join(OUT, 'frames.json')))
SRC = ['OLD', 'FIX1', 'GEN']
TW = 426                      # thumbnail width of a full frame
Z = 2                         # crop zoom
try:
    FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
except OSError:
    FONT = ImageFont.load_default()


def img(src, f):
    p = os.path.join(OUT, f'{src}-f{f:04d}.png')
    if os.path.isfile(p):
        return Image.open(p).convert('RGB'), True
    im = Image.new('RGB', (1280, 720), (90, 90, 90))
    ImageDraw.Draw(im).text((40, 340), f'{src} f{f} not rendered yet', fill=(255, 255, 255), font=FONT)
    return im, False


def pad_box(b, pad=0.12):
    w, h = b[2] - b[0], b[3] - b[1]
    x0, y0 = max(0, b[0] - pad * w), max(0, b[1] - pad * h * 2)
    x1, y1 = min(1280, b[2] + pad * w), min(720, b[3] + pad * h * 2)
    return tuple(int(round(v)) for v in (x0, y0, x1, y1))


rows, report = [], []
for p in plan['plan']:
    f = p['frame']
    ims = {s: img(s, f) for s in SRC}
    thumbs = [ims[s][0].resize((TW, int(TW * 720 / 1280))) for s in SRC]
    crops = []
    for word in (p['subject'], 'WORDS'):
        b = p['screen_boxes'].get(word)
        if not b:
            continue
        box = pad_box(b)
        cs = [ims[s][0].crop(box) for s in SRC]
        if ims['GEN'][1] and ims['FIX1'][1]:
            a = np.asarray(cs[1], float); g = np.asarray(cs[2], float)
            report.append(dict(frame=f, word=word, box=box, gen_vs_fix1_mean=round(float(np.abs(a - g).mean()), 3),
                               gen_vs_fix1_max=int(np.abs(a - g).max())))
        crops.append((word, [c.resize((c.width * Z, c.height * Z), Image.LANCZOS) for c in cs]))
    # assemble the row
    th_h = thumbs[0].height
    cw = max([sum(c.width for c in cc) + 20 for _, cc in crops] + [3 * TW + 20])
    hgt = 34 + th_h + sum(cc[0].height + 34 for _, cc in crops) + 10
    row = Image.new('RGB', (cw, hgt), (245, 242, 235))
    d = ImageDraw.Draw(row)
    d.text((8, 6), f"{p['id']}  frame {f}  {p['subject']}: {p['why']}", fill=(20, 20, 20), font=FONT)
    x = 0
    for s, t in zip(SRC, thumbs):
        row.paste(t, (x, 34)); d.text((x + 6, 38), s, fill=(255, 255, 0), font=FONT); x += TW + 10
    y = 34 + th_h + 6
    for word, cc in crops:
        d.text((8, y), f'{word}  x{Z}   OLD | FIX1 | GEN', fill=(20, 20, 20), font=FONT); y += 26
        x = 0
        for c in cc:
            row.paste(c, (x, y)); x += c.width + 10
        y += cc[0].height + 8
    rows.append(row)

W = max(r.width for r in rows); Ht = sum(r.height for r in rows)
sheet = Image.new('RGB', (W, Ht), (255, 255, 255)); y = 0
for r in rows:
    sheet.paste(r, (0, y)); y += r.height
path = os.path.join(OUT, 'letters-contact-sheet.png')
sheet.save(path)
json.dump(dict(sheet=path, diffs=report), open(os.path.join(OUT, 'contact-sheet.json'), 'w'), indent=1)
print('SHEET', path, sheet.size, 'diffs', report)
