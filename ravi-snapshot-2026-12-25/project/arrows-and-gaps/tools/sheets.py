import json, subprocess, os
from PIL import Image, ImageDraw, ImageFont
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
OUT = P + 'arrows-and-gaps/arrow-sheets/'
os.makedirs(OUT, exist_ok=True)
MP4 = {1: 'unit1-final/Unit-01-Ravi-FINAL.mp4', 2: 'unit2-final/Unit-02-FINAL.mp4',
       3: 'unit3-ravi-v2/deliver/Unit-03-Ravi-v2.mp4', 4: 'unit4-ravi-v1/deliver/Unit-04-Ravi-v1.mp4',
       5: 'unit5-ravi-v1/deliver/Unit-05-Ravi-v1.mp4', 6: 'unit6-ravi-v1/deliver/Unit-06-Ravi-v1.mp4'}
try:
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
    FS = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
except Exception:
    F = FS = ImageFont.load_default()

def objs(u, extra=None):
    d = json.load(open('/tmp/arrinv/u%d.json' % u))['objs']
    if extra:
        d.update(json.load(open(extra))['objs'])
    return d

def frame(u, f):
    p = '/tmp/arrinv/fr/u%d_f%04d.png' % (u, f)
    if not os.path.exists(p):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P + MP4[u], '-vf', "select='eq(n\\,%d)'" % (f - 1),
                        '-fps_mode', 'passthrough', '-frames:v', '1', p], check=True)
    return Image.open(p).convert('RGB')

# spec: (title, frame, bbox or None (full), note)
def build(u, specs, cols=3):
    tiles = []
    for title, f, bb, note in specs:
        im = frame(u, f)
        full = bb is None
        if full:
            crop = im
        else:
            x0, y0, x1, y1 = bb
            m = 40
            x0, y0, x1, y1 = max(0, x0 - m), max(0, y0 - m), min(1280, x1 + m), min(720, y1 + m)
            # keep 16:9-ish
            crop = im.crop((x0, y0, x1, y1))
        tw, th = 420, 236
        crop.thumbnail((tw, th))
        t = Image.new('RGB', (tw, th + 58), (18, 22, 28))
        t.paste(crop, ((tw - crop.width) // 2, (th - crop.height) // 2))
        d = ImageDraw.Draw(t)
        d.text((6, th + 4), '%s  |  F%d (%s)' % (title, f, 'full frame' if full else 'crop'), fill=(255, 230, 150), font=F)
        d.text((6, th + 24), note[:62], fill=(220, 220, 220), font=FS)
        d.text((6, th + 40), note[62:124], fill=(220, 220, 220), font=FS)
        tiles.append(t)
    rows = (len(tiles) + cols - 1) // cols
    S = Image.new('RGB', (cols * 424 + 4, rows * 298 + 40), (8, 10, 14))
    ImageDraw.Draw(S).text((8, 10), 'Unit %d arrows - clearest frames from delivered mp4 (local frame numbers; px at 1280x720 from camera projection)' % u, fill='white', font=F)
    for i, t in enumerate(tiles):
        S.paste(t, (4 + (i % cols) * 424, 40 + (i // cols) * 298))
    out = OUT + 'Unit-%02d-arrows.png' % u
    S.save(out)
    print(out, len(tiles))

def bb(d, name, f=None):
    return d[name]['best'][1]['bb']

def union(d, names):
    bs = [d[n]['best'][1]['bb'] for n in names if n in d]
    return [min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)]

d1 = objs(1, '/tmp/arrinv/u1b.json')
build(1, [
    ('B003 Curl - curly arrow', 400, [470, 440, 700, 520], 'head 30x21 px (6-vert bevelled prism), shaft tube ~8 px (bevel .05). Head/shaft 2.7x'),
    ('B003 Curl - context', 400, None, '3D workshop desk; malachite green; LOCKED unit'),
], cols=2)

d2 = objs(2)
build(2, [
    ('B016 Right means larger', 1663, union(d2, ['B016 | arrowhead', 'B016 | shaft']) if 'B016 | arrowhead' in d2 else [780, 470, 1240, 530],
     '3 stacked flat triangles 67x55 / 53x44 / 35x29 px; box shafts 7.1 + 4.0 px'),
    ('B016 context', 1663, None, '2D flat tray card; LOCKED unit; already large'),
    ('Not an arrow: Iron shaft', 1123, None, 'B015 needle of the "anything" gauge (checked, not an arrow)'),
], cols=3)

d3 = objs(3)
build(3, [
    ('B023 Read history (up)', 475, [560, 280, 720, 400], 'cone head 23x26 px, rod 6 px; ink #132B39; flat on tray'),
    ('B023 Read history (down)', 601, [560, 360, 720, 500], 'cone head 33x31 px, rod 7 px'),
    ('Boat vectors - first three', 1409, [600, 420, 900, 620], 'plane.arrow rod+cone, head ~18-20x13-15 px, shaft ~4 px'),
    ('All 12 vectors', 2600, None, 'flat on the tray plane seen in perspective'),
    ('Houseboat/speedboat vectors', 3745, [880, 520, 1100, 680], 'teal + red highlighted vectors; heads ~18x14 px'),
    ('B033 photo (baked)', 3000, [20, 20, 310, 200], 'photo texture B033 | Photograph contains the tray arrows baked in'),
], cols=3)

d4 = objs(4)
build(4, [
    ('B036 Speed axis', 91, [560, 40, 720, 140], 'Spindle rod 3.7 px + 17-vert cone 23x18 px; orange'),
    ('Vectors rising (3D)', 300, None, 'speed component added: vectors lift off the tray into 3D'),
    ('14 vectors in 3D', 650, None, 'plane.arrow rod+cone, heads 18-36 px, shafts 3-10 px'),
    ('Houseboat + cutter glow', 1000, [560, 520, 760, 680], 'glow materials C6; shafts 9.6-9.8 px'),
    ('B045 Shared corner icon', 1405, [460, 560, 620, 680], 'Rail cylinders + 3-vert flat triangles: heads ~10-13 px'),
    ('B037 suspended speed cone', 1465, [580, 130, 700, 270], 'Arrowhead.014 cone 18x13 px on highlight rod'),
    ('B047 Trial direction', 1723, [460, 560, 660, 680], '7 dashed cylinders 5.7 px + flat triangle 19x20 px #B23E23'),
    ('B040 photo inset (baked)', 740, [20, 20, 310, 200], 'photo texture B040 | Photograph contains arrows baked in'),
], cols=3)

d5 = objs(5, '/tmp/arrinv/u5b.json')
build(5, [
    ('Photo 1 B033 (baked)', 230, None, 'CRT print of Unit 3 tray: arrows baked in texture B033-exposure.png'),
    ('Photo 2 B040 (baked, Q5)', 600, None, 'CRT print of Unit 4 3D arrows baked in B040-exposure.png'),
    ('13 vectors, computer space', 1000, [380, 380, 900, 720], 'lathe rod+tip, emission only; heads 26-44x14-22 px, shafts ~1.7-2 px'),
    ('Vectors toward camera', 1400, None, 'screen-constant thickness: no perspective thickening'),
    ('Bend arcs + common run', 1650, None, '429 Arc chords (33/boat) 1.5-4.6 px + Common run 4.6 px'),
    ('Bend arcs settled', 1800, None, 'arcs end in the same lathe heads'),
    ('Mean arrow', 2300, None, 'Mean shaft 5.5 px (edge 7.9) + head 56-63x16-18 px'),
    ('Fleet + mean', 3000, None, 'end state'),
], cols=3)

d6 = objs(6)
build(6, [
    ('13 fleet vectors', 30, [360, 150, 920, 560], 'ray(): lathe rod+tip, heads 27-37x18-24 px, shafts 2-5.4 px'),
    ('Fleet + dashed axes', 600, None, 'dashed axes have no heads'),
    ('Use arcs + groups', 1150, None, 'transport/sport/patrol arrows; arcs headless'),
    ('Step original', 1500, None, 'Step shaft 4.6 px + head 27x19 px'),
    ('House mean + travellers', 1700, None, 'House mean shaft 6.2 + head 26x20; Traveller x3'),
    ('Toward house', 2000, None, 'house mean pointing up-left'),
    ('House 01-12', 2250, None, 'heads 16.5-18x11.6 px, shafts 1.5-2.5 px'),
], cols=3)
