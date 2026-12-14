"""The window between the city and the 2017 desk, as layers the camera can pass through in 3D (review 2, blocker 3).

Sources (Blender, tools/blender/u3_facade.py; kept in the repo so the layers can be rebuilt):
  assets/u3/facade_src.webp        u3_facade.py spp=96             2880x1620, 60 x 33.75 units, 48 px/unit
  assets/u3/facade_close_src.webp  u3_facade.py spp=96 view=close  3200x1800, the central 16 x 9 units, 200 px/unit
Both are seen from the same camera position, so the close plate is an exact sharper crop of the wide one.

Layers written:
  win_facade.webp        the office front; the sky beside it and the hero opening are already transparent (holdout);
                         the bottom 16% feathers out, where the building would otherwise end in a cut edge
  win_facade_close.webp  the sharp centre, every border feathered over 12%, laid 0.01 in front of the wide plate:
                         the two plates agree pixel for pixel, so the blend is invisible and the reveals stay sharp
                         when the window fills the frame
  win_room.webp          the desk as the chapter leaves it: the paper plate (desk_paper, 2304x1188) with its title,
                         authors and print lines set exactly as the u3-paper shot draws them (same fonts, tiers and
                         positions, plus the plate's overscan), seen through the glass on the way out (u4)
  python3 tools/assets/window_layers.py [wide.png close.png]   (Blender outputs -> sources -> layers)"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); os.chdir(ROOT)
if len(sys.argv) == 3:   # refresh the sources from new Blender renders
    Image.open(sys.argv[1]).convert('RGBA').save('assets/u3/facade_src.webp', lossless=True)
    Image.open(sys.argv[2]).convert('RGBA').save('assets/u3/facade_close_src.webp', quality=94)

def smooth(v): v = np.clip(v, 0, 1); return v * v * (3 - 2 * v)

w = np.asarray(Image.open('assets/u3/facade_src.webp').convert('RGBA')).astype(np.float32)
H, W = w.shape[:2]; yy = np.arange(H)[:, None].astype(np.float32)
w[..., 3] *= smooth((H - 1 - yy) / (0.16 * H))
Image.fromarray(w.astype(np.uint8), 'RGBA').save('assets/u3/win_facade.webp', quality=92)

c = np.asarray(Image.open('assets/u3/facade_close_src.webp').convert('RGBA')).astype(np.float32)
H, W = c.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
edge = np.minimum(np.minimum(xx, W - 1 - xx) / (0.12 * W), np.minimum(yy, H - 1 - yy) / (0.12 * H))
c[..., 3] *= smooth(edge)
Image.fromarray(c.astype(np.uint8), 'RGBA').save('assets/u3/win_facade_close.webp', quality=92)

# the titled paper: the u3-paper shot's own entities, drawn onto the plate in plate pixels (frame + overscan)
video = json.load(open('video.json')); tiers = video['style']['type']
fonts = {600: 'assets/fonts/IBMPlexSans-SemiBold.ttf', 500: 'assets/fonts/IBMPlexSans-Medium.ttf'}
u3 = json.load(open('units/u3/unit.json'))
shot = next(g for g in u3['children'] if g['id'] == 'u3-paper')
plate = next(e for e in shot['children'] if e['type'] == 'image')
OX, OY = -plate['box'][0], -plate['box'][1]
room = Image.open(video['assets'][plate['asset']]['src']).convert('RGBA')
def rgba(s):
    if s.startswith('#'): return tuple(int(s[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
    v = s[s.index('(') + 1:s.index(')')].split(','); return tuple(int(x) for x in v[:3]) + (int(float(v[3]) * 255),)
for e in shot['children']:
    layer = Image.new('RGBA', room.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
    if e['type'] == 'text':
        st = tiers[e['tier']]; f = ImageFont.truetype(fonts[st['weight']], st['size'])
        ld.text((e['at'][0] + OX, e['at'][1] + OY), e['text'], font=f, fill=rgba(st['color']), anchor='ms')   # canvas: centred, alphabetic baseline
    elif e['type'] == 'group' and e['id'] == 'l18-print':
        for r in e['children']:
            x, y, bw, bh = r['box']; ld.rounded_rectangle([x + OX, y + OY, x + OX + bw, y + OY + bh], radius=r.get('radius', 0), fill=rgba(r['fill']))
    room = Image.alpha_composite(room, layer)
room.convert('RGB').save('assets/u3/win_room.webp', quality=92)
print('facade', w.shape, 'close', c.shape, 'room', room.size)
