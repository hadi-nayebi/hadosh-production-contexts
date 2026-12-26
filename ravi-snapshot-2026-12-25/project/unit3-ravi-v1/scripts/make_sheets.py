"""Arc traces (one panel per flying tag: the screen path from the scene log drawn over the v1 landing frame, plus
launch / apex / touchdown thumbnails) and a before/after comparison sheet (Cut 16 picture vs Unit 3 v1, same moment).
Outputs: deliver/Unit-03-Ravi-v1-arc-traces.png, deliver/Unit-03-Ravi-v1-comparison.png"""
import json, os, subprocess as sp, numpy as np
from PIL import Image, ImageDraw, ImageFont
P = os.path.expanduser('~/workspace/projects/section-zero-blender/'); W = P + 'unit3-ravi-v1/'
V1 = W + 'Unit-03-Ravi-v1.mp4'; FILM = P + 'cut16-build/out/Direction-Units-01-06-Cut-16.mp4'
PAUSES = [(420, -9), (855, -12), (1098, 11), (1648, -10), (3235, -8), (3480, -16), (4070, -17)]
def Wf(f): return f + sum(d for p, d in PAUSES if f > p)
def grab(path, idx):
    cmd = ['ffmpeg', '-v', 'error', '-ss', '%.5f' % (max(0, idx - 2) / 30), '-i', path, '-vf', 'select=eq(n\\,%d)' % (min(2, idx)), '-fps_mode', 'passthrough',
           '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    return Image.frombytes('RGB', (1280, 720), sp.run(cmd, stdout=sp.PIPE, check=True).stdout)
v1 = lambda f: grab(V1, Wf(f) - 1)          # original Unit 3 frame f, as it appears in v1
old = lambda f: grab(FILM, 4104 + f - 1)
try: FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26); SM = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
except Exception: FONT = SM = ImageFont.load_default()
log = json.load(open(W + 'logs/apply_u3v1.json'))
os.makedirs(W + 'deliver', exist_ok=True)
words = {'B022 | Label galleon': '"Think about the galleon."', 'B022 | Label yacht': '"What about a yacht?"', 'B022 | Label runabout': '"...put a runabout?"',
         'Caption | canoe': '"Think about a canoe"', 'Caption | kayak': '"...and a kayak."'}
panels = []
for name, fl in log['flights'].items():
    L, C, A = fl['L'], fl['C'], fl['apex_frame']
    im = v1(C + 19).copy(); d = ImageDraw.Draw(im)
    pts = [tuple(p) for p in fl['pix']]
    d.line(pts, fill=(230, 40, 40), width=4)
    for i, p in enumerate(pts): d.ellipse([p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5], fill=(255, 255, 255) if i in (0, A - L, len(pts) - 1) else (230, 40, 40))
    t = '%s  F%d-%d (Unit 3 v1 F%d-%d)  apex %.0f px above launch' % (name.split('| ')[-1].upper(), L, C, Wf(L), Wf(C), fl['rise_px'])
    d.rectangle([0, 0, 1280, 70], fill=(20, 20, 20)); d.text((14, 6), t, font=FONT, fill=(255, 255, 255))
    d.text((14, 40), 'red = 16-frame arc from the dictionary, white dots = launch / apex / touchdown; lands %s; bounces %s px' % (words.get(name, 'at its arrow tip'), log['bounces'][name]['hop_px']), font=SM, fill=(220, 220, 220))
    th = [v1(f).resize((320, 180)) for f in (L, A, C)]
    strip = Image.new('RGB', (1280, 180), (20, 20, 20))
    for i, t_ in enumerate(th): strip.paste(t_, (i * 330 + 140, 0))
    pan = Image.new('RGB', (1280, 900)); pan.paste(im, (0, 0)); pan.paste(strip, (0, 720)); panels.append(pan.resize((640, 450)))
cols = 3; rows = (len(panels) + cols - 1) // cols
sheet = Image.new('RGB', (640 * cols, 450 * rows), (255, 255, 255))
for i, p in enumerate(panels): sheet.paste(p, ((i % cols) * 640, (i // cols) * 450))
sheet.save(W + 'deliver/Unit-03-Ravi-v1-arc-traces.png')
# comparison: same original moment, Cut 16 (left) vs v1 (right)
MOM = [(211, 'C1 galleon tag mid-flight (was: not there yet)'), (685, 'C1 yacht tag at apex'), (82, 'C2 Unit 2 props: 14-frame shrink'),
       (1242, 'C3 accent ring lands at 100 % (was 110 %)'), (2454, 'C4 size drops land on "size"'), (2475, 'C4 EARLIER pulse peaks on "history."'),
       (2531, 'C1 coracle arcs out of the dictionary'), (2474, 'C2 3D boats: 14-frame shrink')]
rowsI = []
for f, lab in MOM:
    a, b = old(f).resize((640, 360)), v1(f).resize((640, 360))
    r = Image.new('RGB', (1290, 400), (255, 255, 255)); r.paste(a, (0, 40)); r.paste(b, (650, 40))
    dd = ImageDraw.Draw(r); dd.text((8, 6), 'Unit 3 F%d (%s) | left: Cut 16 | right: Ravi v1 (v1 F%d)' % (f, lab, Wf(f)), font=SM, fill=(0, 0, 0))
    rowsI.append(r)
comp = Image.new('RGB', (1290 * 2, 400 * ((len(rowsI) + 1) // 2)), (255, 255, 255))
for i, r in enumerate(rowsI): comp.paste(r, ((i % 2) * 1290, (i // 2) * 400))
comp.save(W + 'deliver/Unit-03-Ravi-v1-comparison.png')
print('ok', len(panels), len(rowsI))
