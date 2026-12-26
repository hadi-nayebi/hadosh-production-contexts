"""Before/after stills, diff boxes and hold checks for every change. Writes stills/ and logs/verify.json and the comparison sheet."""
import json, os, time
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
os.makedirs('stills/pairs', exist_ok=True)
src = {int(k): v for k, v in json.load(open('logs/frame-sources.json')).items()}
def new(f): return Image.open(src[f]).convert('RGB')
def old(f): return Image.open('work/orig/%04d.png' % f).convert('RGB')
def diffbox(a, b, thr=40):
    d = np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).max(2).astype(np.uint8)
    d = np.asarray(Image.fromarray(d).filter(ImageFilter.MedianFilter(5)))
    ys, xs = np.nonzero(d > thr)
    if len(xs) == 0: return None, 0.0
    return (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())), round(100 * len(xs) / d.size, 3)
font = ImageFont.load_default()
# (id, label, old frame, new frame, region where change is allowed (x0,y0,x1,y1) or None=anywhere)
CASES = [
 ('A1', 'WORDS rises out of the book', 74, 74, (180, 150, 620, 520)),
 ('A1', 'WORDS mid-flight', 79, 79, (180, 150, 620, 600)),
 ('A2', 'NUMBERS pops out of the CRT', 97, 97, (600, 150, 1100, 470)),
 ('A2', 'NUMBERS mid-flight', 100, 100, (600, 150, 1100, 470)),
 ('A3', 'ENGLISH rises out of the book (page turning)', 239, 239, (180, 150, 900, 560)),
 ('A3', 'ENGLISH mid-flight', 246, 246, (180, 150, 900, 560)),
 ('A4', '"1, 2, 3..." pops out of the CRT', 356, 356, (600, 150, 1100, 470)),
 ('A4', '"1, 2, 3..." mid-flight', 361, 361, (600, 150, 1100, 470)),
 ('B1', 'NUMBERS leaving (new) vs still there (old)', 205, 205, (600, 150, 1100, 470)),
 ('B1', 'pages turning: NUMBERS already gone', 215, 215, (600, 150, 1100, 470)),
 ('B2', 'curly arrow still on screen (new)', 430, 430, (380, 400, 760, 560)),
 ('B3', 'dot NOT yet out at "move" (was out)', 745, 811, None),
 ('B3', 'dot out on "next"', 760, 826, None),
 ('P', 'sign LANGUAGE MODELS still lands on its words', 945, 1038, None),
 ('B4', 'window daylight pulse removed', 945, 1038, None),
 ('B5', 'orange ring glow removed', 676, 742, None),
 ('B6', 'WORDS dim removed', 717, 783, None),
]
res = []; tiles = []
for cid, label, of, nf, allowed in CASES:
    t0 = time.perf_counter()
    a, b = old(of), new(nf)
    box, pct = diffbox(a, b)
    fine_box, fine_pct = diffbox(a, b, 10)
    inside = box is None or allowed is None or (box[0] >= allowed[0] and box[1] >= allowed[1] and box[2] <= allowed[2] and box[3] <= allowed[3])
    pair = Image.new('RGB', (1280, 380), (20, 20, 20))
    for i, (im, t) in enumerate(((a, 'BEFORE  Cut 13 frame %d' % of), (b, 'AFTER  v4 frame %d' % nf))):
        th = im.resize((630, 354)); dr = ImageDraw.Draw(th)
        if box and i == 1: dr.rectangle([c * 630 / 1280 if j % 2 == 0 else c * 354 / 720 for j, c in enumerate(box)], outline=(255, 40, 40), width=2)
        pair.paste(th, (i * 650, 26)); ImageDraw.Draw(pair).text((i * 650 + 4, 6), t, fill=(255, 255, 255), font=font)
    ImageDraw.Draw(pair).text((420, 6), '%s  %s' % (cid, label), fill=(255, 220, 90), font=font)
    p = 'stills/pairs/%s-%04d.png' % (cid, nf); pair.save(p); tiles.append(pair)
    res.append(dict(id=cid, label=label, old_frame=of, new_frame=nf, changed_box=box, changed_pct=pct, faint_box=fine_box, faint_pct=fine_pct,
                    change_inside_allowed_region=inside, verify_s=round(time.perf_counter() - t0, 2), still=p))
# hold checks: inserted frames are exact copies of the frame before them
holds = {}
for name, first, n in (('after "mean." (+13)', 493, 13), ('after "next move." (+27)', 777 + 66, 27), ('after "series." (+13)', 1213 + 93, 13)):
    same = all(src[f] == src[first - 1] for f in range(first, first + n)) or all(src[f] == src[first] for f in range(first, first + n))
    holds[name] = same
res_all = dict(cases=res, holds=holds)
json.dump(res_all, open('logs/verify.json', 'w'), indent=1)
sheet = Image.new('RGB', (1280, 380 * len(tiles)), (0, 0, 0))
for i, t in enumerate(tiles): sheet.paste(t, (0, 380 * i))
sheet.save('comparison-sheet.png'); sheet.convert('RGB').save('comparison-sheet.jpg', quality=82)
for r in res: print(r['id'], r['new_frame'], r['changed_box'], r['changed_pct'], r['faint_box'], r['faint_pct'], 'inside' if r['change_inside_allowed_region'] else 'OUTSIDE')
print(holds)
