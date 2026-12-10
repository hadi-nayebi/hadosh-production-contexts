"""Asset tool (EDIT 3): split the workshop photo plate into two layers.
  room.webp  = the room without the big work table (clean plate)
  table.webp = the work table (with the pot, bowl and cloth that sit on it) as a transparent cutout
Inputs: the original plate (wide.webp), a generated clean-plate fill (same framing), and the
tabletop corners measured in Centered-Tabletop-Study.blend (scene JSON set.tabletop.corners_screen).
Outside the table the room plate keeps the original photo pixels; inside, it uses the fill.
python make_room_table.py WIDE FILL SET_JSON OUT_DIR"""
import sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
wide, fill, setj, out = sys.argv[1:5]
W, H, SS = 1280, 720, 4
c = json.load(open(setj))['tabletop']['corners_screen']   # back-left, back-right, front-right, front-left
(bl, br, fr, fl) = c
# table silhouette: top face + front apron/legs down to the frame edge, plus the props standing on it
TABLE = [(bl[0] - 4, bl[1] - 2), (br[0] + 2, br[1] - 2), (fr[0] + 3, fr[1]), (fr[0] + 3, H), (fl[0] - 6, H), (fl[0] - 6, fl[1])]
ON_TABLE = [(176, 314), (266, 314), (266, 358), (176, 358)]   # brush pot + brushes rising above the back edge
m = Image.new('L', (W * SS, H * SS), 0); d = ImageDraw.Draw(m)
for poly in (TABLE, ON_TABLE):
    d.polygon([(x * SS, y * SS) for x, y in poly], fill=255)
mask = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.MaxFilter(5)).point(lambda v: 255 if v >= 128 else 0)
# grown 2 px to catch the real wood edge; binary alpha: the photo's own edge pixels already carry the
# anti-aliasing, so room + table rebuilds the original plate exactly.
orig = Image.open(wide).convert('RGB')
gen = Image.open(fill).convert('RGB').resize((W, H), Image.LANCZOS)
table = orig.copy(); table.putalpha(mask)
# the clean-plate fill covers exactly the (2 px grown) table cutout, so the room plate has no table remnants;
# (exact composite)
dil = mask.point(lambda v: 255 if v > 0 else 0)
a = np.asarray(dil, dtype=np.float32)[..., None] / 255
room = (np.asarray(orig, np.float32) * (1 - a) + np.asarray(gen, np.float32) * a).round().clip(0, 255).astype(np.uint8)
Image.fromarray(room).save(out + '/room.webp', 'WEBP', lossless=True, method=6)
table.save(out + '/table.webp', 'WEBP', lossless=True, method=6)
print('table polygon', TABLE, 'props box', ON_TABLE)
