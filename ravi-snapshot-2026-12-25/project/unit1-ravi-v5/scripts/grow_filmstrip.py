import json
from PIL import Image, ImageDraw, ImageFont
s5 = {int(k): v for k, v in json.load(open('logs/frame-sources.json')).items()}
p5 = json.load(open('logs/paths-v5.json')); font = ImageFont.load_default()
LAB = [('B001 | Words', 'WORDS'), ('B001 | Numbers', 'NUMBERS'), ('B002 | English', 'ENGLISH'), ('B003 | First numbers', '"1, 2, 3..."')]
rows = []
for n, lab in LAB:
    r = p5[n]; L, C = r['launch_frame'], r['contact_frames'][0]
    pts = [x['px'] for x in r['frames'] if L <= x['f'] <= C]
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    x0 = int(max(0, min(1280 - 420, cx - 210))); y0 = int(max(0, min(720 - 300, cy - 150)))
    fr = [L, L + 1, L + 2, L + 3, L + 4, L + 6, L + 8, C]
    row = Image.new('RGB', (8 * 210, 172), (15, 15, 15)); d = ImageDraw.Draw(row)
    d.text((4, 2), lab + ': grows from a dot (frame %d) to full size at the apex (frame %d), lands %d' % (L, L + 8 if 'Words' in n or 'English' in n else L + 7, C), fill=(255, 230, 120), font=font)
    for i, f in enumerate(fr):
        sc = next(x['scale'] for x in r['frames'] if x['f'] == f)
        im = Image.open(s5[f]).convert('RGB').crop((x0, y0, x0 + 420, y0 + 300)).resize((206, 147))
        row.paste(im, (i * 210, 22)); d.text((i * 210 + 3, 24), 'f%d  scale %.2f' % (f, sc), fill=(255, 255, 255), font=font)
    rows.append(row)
sheet = Image.new('RGB', (8 * 210, 172 * len(rows)))
for i, r in enumerate(rows): sheet.paste(r, (0, 172 * i))
sheet.save('grow-filmstrip.jpg', quality=88); print('ok')
