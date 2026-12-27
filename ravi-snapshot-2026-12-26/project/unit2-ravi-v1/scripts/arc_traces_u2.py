"""Arc traces + grow filmstrip from the rendered v1 segments and the apply log.
arc-traces.jpg: every v1 flight's screen path (from Blender camera projection, logged per frame) drawn on its landing frame,
apex marked. grow-filmstrip.jpg: the canoe ID card, counter and era ticket, every frame launch→landing, from the render."""
import json, subprocess as sp, re, numpy as np
from PIL import Image, ImageDraw, ImageFont
W = '/home/hatch/workspace/projects/section-zero-blender/unit2-ravi-v1/'
L = json.load(open(W + 'logs/apply_u2v1.json'))
V = W + 'Unit-02-Ravi-v1.mp4'
def frame(f):
    raw = sp.run(['ffmpeg', '-v', 'error', '-ss', '%.4f' % max(0, (f - 1) / 30 - 0.005), '-i', V, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=sp.PIPE).stdout
    return Image.frombytes('RGB', (1280, 720), raw)
font = ImageFont.load_default()
groups = {'ID cards (out of the dictionary)': ['A-ID-canoe', 'A-ID-yacht', 'A-ID-galleon'], 'Trade cards': ['A-TR-galleon', 'A-TR-yacht', 'A-TR-canoe'],
          'Size cards': ['A-RK-canoe', 'A-RK-yacht', 'A-RK-galleon'], 'Counter "4" + era ticket': ['B-4-in', 'B-4-hop', 'A-ERA']}
def shift(f):
    return f + sum(d for p, d, _ in L['pauses'] if f > p)
tiles = []
for title, ids in groups.items():
    last = None; paths = []
    for e in L['steps']:
        if e['id'] in ids:
            c = [k for k in e['checks'] if k['what'].startswith('flight')][0]; m = re.search(r'frames (\d+)-(\d+)', c['what'])
            pts = json.loads(c['detail'][len('screen '):]); paths.append((e['id'], pts)); last = shift(int(m.group(2)))
    im = frame(last); d = ImageDraw.Draw(im)
    for k, (cid, pts) in enumerate(paths):
        col = [(220, 40, 40), (30, 120, 220), (20, 160, 60)][k]
        d.line([tuple(p) for p in pts], fill=col, width=3)
        for p in pts: d.ellipse([p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4], outline=col, width=2)
        ap = min(pts, key=lambda p: p[1]); d.rectangle([ap[0] - 7, ap[1] - 7, ap[0] + 7, ap[1] + 7], outline=(0, 0, 0), width=2)
        d.text((pts[-1][0] + 8, pts[-1][1] + 6), cid, fill=col, font=font)
    d.rectangle([0, 0, 1280, 26], fill=(0, 0, 0)); d.text((8, 6), title + ' - one dot per frame, black square = apex (v1 frame %d)' % last, fill=(255, 255, 255), font=font)
    tiles.append(im.resize((640, 360)))
sheet = Image.new('RGB', (1280, 720))
for i, t in enumerate(tiles): sheet.paste(t, ((i % 2) * 640, (i // 2) * 360))
sheet.save(W + 'arc-traces.jpg', quality=90)
# grow filmstrip
rows = []
for cid in ('A-ID-canoe', 'B-4-in', 'A-ERA'):
    e = [x for x in L['steps'] if x['id'] == cid][0]; c = [k for k in e['checks'] if k['what'].startswith('flight')][0]
    m = re.search(r'frames (\d+)-(\d+)', c['what']); a, b = int(m.group(1)), int(m.group(2))
    pts = json.loads(c['detail'][len('screen '):])
    cells = []
    for i, f in enumerate(range(a - 1, b + 21)):
        fr = frame(shift(f)); p = pts[min(max(i - 1, 0), len(pts) - 1)] if cid != 'A-ID-canoe' or i <= len(pts) else pts[-1]
        x0 = int(min(max(p[0] - 90, 0), 1280 - 180)); y0 = int(min(max(p[1] - 70, 0), 720 - 140))
        cell = fr.crop((x0, y0, x0 + 180, y0 + 140)); dd = ImageDraw.Draw(cell); dd.rectangle([0, 0, 70, 12], fill=(0, 0, 0)); dd.text((2, 1), 'F%d' % shift(f), fill=(255, 255, 255), font=font)
        cells.append(cell)
    row = Image.new('RGB', (180 * 10, 140 * ((len(cells) + 9) // 10)), 'white')
    for i, c in enumerate(cells): row.paste(c, ((i % 10) * 180, (i // 10) * 140))
    lab = Image.new('RGB', (row.width, 22), (0, 0, 0)); ImageDraw.Draw(lab).text((6, 5), cid + ': launch-1 .. landing+20, every frame (grows from a 3% dot, full size at the apex; then Unit 1 landing bounces, contacts at +0, +9, +15, +19)', fill=(255, 255, 255), font=font)
    rows += [lab, row]
H = sum(r.height for r in rows); strip = Image.new('RGB', (1800, H), 'white'); y = 0
for r in rows: strip.paste(r, (0, y)); y += r.height
strip.save(W + 'grow-filmstrip.jpg', quality=88); print('ok')
