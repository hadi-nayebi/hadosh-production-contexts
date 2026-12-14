# Authoring aid: builds assets/world/hero_facade.png, the street face of the act 2 hero building (46 x 26 m, 40 px per metre).
# Material: the stone cladding of the Blender facade render (assets/u3/win_facade_close.webp), its grain kept, its colour graded to the
# city's night palette (wall #0b1224, lit from below by the street) so the hero building belongs to the same city as the boxes around it.
# Layout: stone panels 4.5 x 2.85 m (the render's own panel size for a 6 m window), joints 2 px; four shop windows (6 x 3.6 m) on the
# second floor, cut out; upper floors carry windows on the city grid (3.0 x 3.4 m cells), lit by the same rule as the city
# (about one in six, chosen by a fixed hash of floor, column and the city's seed 7).
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import math
import sys
SRC = '/home/claude/q4/wt/assets/u3/win_facade_close.webp'
# defaults: the act 2 hero facade. Arguments: OUT W H window-centres lit-share (the act 3 building: 2017_facade.png 30 18 15 0)
OUT = '/home/claude/q4/wt/assets/world/' + (sys.argv[1] if len(sys.argv) > 1 else 'hero_facade.png')
W, H, ppm = (int(sys.argv[2]), int(sys.argv[3]), 40) if len(sys.argv) > 3 else (46, 26, 40)
SHOPS = [float(v) for v in sys.argv[4].split(',')] if len(sys.argv) > 4 else [11.75, 19.25, 26.75, 34.25]
LIT = int(sys.argv[5]) if len(sys.argv) > 5 else 166    # lit windows per 997 (166: about one in six, the city's rule)
src = Image.open(SRC).convert('RGB'); sw, sh = src.size
# a clean stone patch: left of the window, between two horizontal joints (thumbnail x 125-235, y 48-264 of 960x540)
k = sw/960
patch = src.crop((int(128*k), int(48*k), int(232*k), int(262*k)))
lum = ImageOps.grayscale(patch)
pw, ph = int(1.5*ppm), int(2.85*ppm)
lum = lum.resize((pw, ph), Image.LANCZOS)
lum = ImageOps.autocontrast(lum, cutoff=1)
wall = Image.new('L', (W*ppm, H*ppm))
for y in range(0, H*ppm, ph):
    for x in range(0, W*ppm, pw):
        t = lum if ((x//pw) + (y//ph)) % 2 == 0 else ImageOps.mirror(lum)   # mirrored tiling: no seam, no repeat at a glance
        wall.paste(t, (x, y))
# grade: grain only varies the wall by +-18% around the night wall colour, brighter toward the street (light falls off with height)
base = (0x0b, 0x12, 0x24)
im = Image.new('RGBA', wall.size); px = im.load(); wp = wall.load()
for yy in range(H*ppm):
    hm = (H*ppm - 1 - yy)/ppm; lift = 1.0 + 1.6*math.exp(-hm/7.0)       # street light from below
    warm = 0.5*math.exp(-hm/5.0)
    for xx in range(W*ppm):
        g = 0.82 + 0.36*(wp[xx, yy]/255.0)
        r = base[0]*g*lift + 40*warm; gg = base[1]*g*lift + 26*warm; b = base[2]*g*lift + 10*warm
        px[xx, yy] = (min(255, int(r)), min(255, int(gg)), min(255, int(b)), 255)
d = ImageDraw.Draw(im)
def Y(m): return int(round((H - m)*ppm))
def X(m): return int(round(m*ppm))
joint = (6, 9, 18, 255)
for x in range(0, W*ppm, int(4.5*ppm)): d.line([(x, 0), (x, H*ppm)], fill=joint, width=2)
for y in range(H*ppm, 0, -int(2.85*ppm)): d.line([(0, y), (W*ppm, y)], fill=joint, width=2)
stone = (34, 38, 52, 255); stone_hi = (58, 60, 72, 255)
def surround(x0, x1, y0, y1, sill=0.22, lint=0.18):
    # lintel above and sill below, cut stone, slightly lighter (they catch the street light)
    d.rectangle([X(x0 - 0.25), Y(y1 + lint), X(x1 + 0.25), Y(y1)], fill=stone)
    d.rectangle([X(x0 - 0.35), Y(y0), X(x1 + 0.35), Y(y0 - sill)], fill=stone_hi)
    d.line([(X(x0 - 0.35), Y(y0 - sill)), (X(x1 + 0.35), Y(y0 - sill))], fill=(4, 6, 12, 255), width=3)   # the sill's shadow line
# upper floors on the city grid
for fl in range(3, int((H - 0.5)/3.4 - 0.78) + 1):   # every floor whose window top stays 0.5 m under the roof
    for cl in range(int(W/3.0)):
        x0 = (cl + 0.22)*3.0; x1 = (cl + 0.78)*3.0; y0 = fl*3.4 + 0.28*3.4; y1 = fl*3.4 + 0.78*3.4
        lit = ((fl*73856093) ^ (cl*19349663) ^ (7*83492791)) % 997 < LIT   # the documented seed 7, about one window in six
        surround(x0, x1, y0, y1, 0.12, 0.10)
        if lit:
            for yy in range(Y(y1), Y(y0)):
                f = (yy - Y(y1))/max(1, Y(y0) - Y(y1))
                c = (int(120 - 40*f), int(92 - 30*f), int(58 - 20*f), 255)     # a lamp-lit room, warmer near the ceiling light
                d.line([(X(x0), yy), (X(x1), yy)], fill=c)
        else:
            d.rectangle([X(x0), Y(y1), X(x1), Y(y0)], fill=(10, 14, 26, 255))
# the four shop windows, cut out (the rooms are separate plates behind them)
for cx in SHOPS:
    surround(cx - 3, cx + 3, 4.2, 7.8)
    d.rectangle([X(cx - 3), Y(7.8), X(cx + 3) - 1, Y(4.2) - 1], fill=(0, 0, 0, 0))
# the shop floor below: a dark recessed base course
d.rectangle([0, Y(3.2), W*ppm, H*ppm], fill=(9, 12, 22, 255))
d.line([(0, Y(3.2)), (W*ppm, Y(3.2))], fill=stone_hi, width=4)
# cornice
d.rectangle([0, 0, W*ppm, Y(H - 0.5)], fill=stone)
im.save(OUT)
print(im.size)
