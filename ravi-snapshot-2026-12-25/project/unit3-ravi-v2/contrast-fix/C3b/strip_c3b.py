"""Strip C3b: rest (v1) / previous (v2c, contrast-fixed but invisible) / NEW (v2d bead), plus a phone-size row (640 px wide frame)."""
import subprocess as sp, os, json
from PIL import Image, ImageDraw, ImageFont
P = os.path.expanduser('~/workspace/projects/section-zero-blender/'); W = P + 'unit3-ravi-v1/'; W2 = P + 'unit3-ravi-v2/'
segs = []
for line in open(W + 'scripts/render_full.sh'):
    p = line.split()
    if len(p) == 4 and p[0][0] == 'f' and p[1].isdigit(): segs.append((W + 'work/seg/full/%s.mp4' % p[0], int(p[1]), int(p[2])))
def grab(f, i):
    r = sp.run(['ffmpeg', '-v', 'error', '-threads', '1', '-i', f, '-vf', 'select=eq(n\\,%d)' % i, '-fps_mode', 'passthrough', '-frames:v', '1',
                '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=sp.PIPE, check=True).stdout
    return Image.frombytes('RGB', (1280, 720), r)
def v1(g):
    f, s, e = [x for x in segs if x[1] <= g <= x[2]][0]; return grab(f, g - s)
def prev(g): return grab(W2 + 'contrast-fix/seg/c3.mp4', g - 3958)
def new(g): return grab(W2 + 'contrast-fix/C3b/c3b.mp4', g - 3966)
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24); f20 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
q = json.load(open(W2 + 'contrast-fix/C3b/contrast.json'))['3976']
fr = [3970, 3973, 3976, 3979, 3982]; box = (560, 330, 820, 560)
rows = [('v1 (rest)', v1, 'black'), ('previous v2', prev, 'gray'), ('NEW', new, (180, 40, 20))]
cells = [[fn(g) for _, fn, _ in rows] for g in fr]
h = int((box[3] - box[1]) * 300 / (box[2] - box[0]))
ph = 360
S = Image.new('RGB', (200 + len(fr) * 310, 80 + 3 * (h + 36) + ph + 60), 'white'); d = ImageDraw.Draw(S)
d.text((10, 10), 'Shimmer on "perpendicular": travelling glint bead (dark rim, hot core).  rim vs cream %.1f:1, core vs rim %.1f:1' % (q['rim_vs_cream'], q['core_vs_rim']), fill='black', font=F)
for r, (lab, _, col) in enumerate(rows): d.text((10, 60 + r * (h + 36) + h // 2), lab, fill=col, font=F)
for i, (g, ims) in enumerate(zip(fr, cells)):
    x = 200 + i * 310
    for r, im in enumerate(ims): S.paste(im.crop(box).resize((300, h)), (x, 60 + r * (h + 36)))
    d.text((x, 60 + 3 * (h + 36) - 30), 'scene frame %d' % g, fill='black', font=f20)
y = 60 + 3 * (h + 36) + 10
d.text((10, y + 150), 'NEW at\nphone size\n(640 px)', fill=(180, 40, 20), font=f20)
S.paste(cells[2][2].resize((640, 360), Image.LANCZOS), (200, y))
S.paste(cells[2][1].resize((640, 360), Image.LANCZOS), (860, y)); d.text((870, y + 5), 'previous', fill='black', font=f20)
out = W2 + 'deliver/strips/C3b-speedboat-shimmer.png'; S.save(out); print(out)
