"""U1 · Measure (film 0 – 39.9 s). Place: the model city at dusk.
Writes units/u1/direction.json. All times come from cues.json word onsets; all positions from the
Blender projection (render/u1/anchors.json, copied to units/u1/anchors.json)."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import *
U = 'u1'; START, END = 0.0, 39.90
A = json.load(open(os.path.join(ROOT, 'units', U, 'anchors.json')))['anchors']
AS = '../../assets/u1/'
OVER = [-96, -54, 2112, 1188]           # plates are rendered with 10% overscan around the film frame
assets = {
  'a1':    {'kind': 'sequence', 'src': AS+'a1/{n}.webp', 'count': 240, 'fps': 30, 'pad': 4},
  'base':  {'src': AS+'base.webp'},
  'r24':   {'kind': 'sequence', 'src': AS+'rise_2024/{n}.webp', 'count': 31, 'fps': 30, 'pad': 4},
  'rpub':  {'kind': 'sequence', 'src': AS+'rise_pub/{n}.webp', 'count': 31, 'fps': 30, 'pad': 4},
  'all3':  {'src': AS+'all3.webp'},
  'slabs': {'src': AS+'slabs.webp'},
  'tile_cream': {'src': '../../assets/sprites/tile_cream.webp'},
}
reg = json.load(open(os.path.join(ROOT, 'units', U, 'anchors.json')))['bbox_overscan']
def crop_box(r):   # overscan region -> film-space box
    return [r[0]-96, r[1]-54, r[2]-r[0], r[3]-r[1]]

# ---- timing from the voice ----
t_three   = word('L01', 'three');  t_quad = word('L01', 'quadrillion'); t_tok = word('L01', 'tokens')
t_every   = word('L01', 'every');  t_month = word('L01', 'month')
t_by      = word('L02', 'by');     t_count = word('L02', 'count')
t_grew    = word('L03', 'grew');   t_more = word('L03', 'more'); t_times = word('L03', 'times'); t_two = word('L03', 'two')
t_usable  = word('L04', 'usable'); t_public = word('L04', 'public'); t_written = word('L04', 'written')
t_estim   = word('L04', 'estimated'); t_300 = word('L04', 16)  # "three" (hundred trillion)
t_about   = word('L05', 'about');  t_tenth = word('L05', 'tenth')
t_every7  = word('L07', 'every');  t_ten = word('L07', 'ten');  t_same = word('L07', 'same'); t_again = word('L07', 'again')
assert LINES['L04']['words'][16]['w'] == 'three'
RISE = 31/30   # rise sequences: 31 frames

# ---- camera: A1 is a true 3D pull-back; from 8.0 s a slow 3.5% push on the plates (ambient life) ----
cam = [[8.0, [0, 0, 1.0]], [END, [12, -6, 1.035], 'sine']]
L_plates = []
L_plates.append({'type': 'image', 'asset': 'base', 'box': OVER, 'time': [7.6, 21.0], 'depth': 1})
L_plates.append({'type': 'sequence', 'asset': 'r24', 'box': crop_box(reg['2024_region']), 'time': [t_grew, 21.0], 'start': t_grew, 'depth': 1})
L_plates.append({'type': 'sequence', 'asset': 'rpub', 'box': crop_box(reg['pub_region']), 'time': [t_usable, 21.0], 'start': t_usable, 'depth': 1})
L_plates.append({'type': 'image', 'asset': 'all3', 'box': OVER, 'time': [t_usable+RISE+0.1, END], 'depth': 1})
# slab cut: the dark cut lines are drawn top-down through the cube (clip wipe, signature ease)
L_plates.append({'type': 'image', 'asset': 'slabs', 'box': OVER, 'time': [t_about, END], 'depth': 1,
                 'tracks': {'clip': [[t_about, [-96, -54, 2112, 1]], [t_about+1.2, [-96, -54, 2112, 1188], 'quint']]}})
# L07: the public text (cream tiles) passes through the month cube again and again — a living loop
c = lambda k: A['2026_'+k]
loop = [[740, 782], [690, 600], [700, 420], [880, 230], [1150, 215], [1270, 420], [1250, 640], [1100, 815], [900, 880], [740, 782]]   # stays on the cube's faces
L_plates.append({'type': 'flock', 'asset': 'tile_cream', 'path': loop, 'loop': True, 'count': 140, 'size': 20, 'spread': 46,
                 'speedVar': 0.25, 'wave': [0.3, 0.5], 'emit': 2.2, 'streak': 3, 'streakColor': 'rgba(244,233,216,0.40)',
                 'orient': 0, 'depthScale': 0.5, 'depth': 1,
                 'time': [t_every7, END], 'tracks': {'speed': [[t_every7, 380], [t_again, 900, 'inout']],
                                                     'opacity': [[t_every7, 0], [t_every7+0.5, 1, 'quint']]}})
stage = {'type': 'stage', 'time': [7.6, END], 'tracks': {'cam': cam,
          'opacity': [[7.6, 0], [8.1, 1, 'inout']]}, 'layers': L_plates}
a1 = {'type': 'sequence', 'asset': 'a1', 'start': 0.0, 'time': [0, 8.1]}
motes = {'type': 'motes', 'count': 36, 'size': [3, 10], 'speed': 10, 'opacity': 0.30, 'time': [0, END]}   # already soft radial gradients; a canvas blur filter here cost ~10 s a frame in capture

# ---- readable layer ----
TXT = []
# HUD readout, lower-left: the scale of what we see, like Powers of Ten's meter
D0, D1, T0, T1 = 0.055, 5600.0, 0.4, 6.6
sst = lambda x: (lambda x: x*x*x*(x*(x*6-15)+10))(min(1, max(0, x)))
dist = lambda t: D0*(D1/D0)**sst((t-T0)/(T1-T0))
ro_keys = [[round(i/30, 4), round(0.947*dist(i/30), 6)] for i in range(0, 241, 2)]
hud_fade = (t_by - 0.62, 0.4)
TXT.append({'type': 'gradient', 'box': [0, 780, 1920, 300], 'linear': [0, 780, 0, 1080], 'stops': [[0, 'rgba(5,4,6,0)'], [0.6, 'rgba(5,4,6,0.45)'], [1, 'rgba(5,4,6,0.6)']],
            'time': [0.2, hud_fade[0]+hud_fade[1]], 'tracks': {'opacity': [[0.2, 0], [0.7, 1, 'quint'], [5.6, 1], [6.8, 0, 'inout']]}})
w_ro, _, _ = measure('frame width 5.3 km', MONO, 500, 52)
TXT.append({'type': 'readout', 'at': [120, 936], 'format': {'length': True, 'prefix': 'frame width '},
            'style': {'family': MONO, 'weight': 500, 'size': 52, 'color': CREAM, 'shadow': SHADOW},
            'time': [0.4, hud_fade[0]+hud_fade[1]], 'tracks': {'value': ro_keys,
              'opacity': [[0.4, 0], [0.9, 1, 'quint'], [hud_fade[0], 1], [hud_fade[0]+hud_fade[1], 0, 'in']]}})
LABELS.append({'text': 'frame width 5.3 km', 'box': [120, 936-40, 120+w_ro, 936+14], 'size': 52, 'tier': 'secondary', 't': [0.4, hud_fade[0]+0.5], 'note': 'HUD readout'})
TXT.append(text([('1 tile = 1 token', 0.6)], (120, 1010), 52, CREAM, MONO, 500, tier='secondary', fade=hud_fade, note='HUD key'))
# Title: on the spoken words. Over the amber surface during the pull, so it sits on a soft scrim.
# a soft top shade (like a lens vignette) keeps the title readable over the bright resin during the pull
TXT.append({'type': 'gradient', 'box': [0, 0, 1920, 330], 'linear': [0, 0, 0, 330], 'stops': [[0, 'rgba(5,4,6,0.72)'], [0.55, 'rgba(5,4,6,0.38)'], [1, 'rgba(5,4,6,0)']],
            'time': [t_three-0.4, 6.6], 'tracks': {'opacity': [[t_three-0.4, 0], [t_three, 1, 'quint'], [5.4, 1], [6.6, 0, 'inout']]}})
TXT.append(text([('3.2', t_three), ('quadrillion', t_quad), ('tokens', t_tok)], (120, 140), 100, AMBER, SANS, 600, tier='title',
                region=[96, 54, 1824, 170], note='title line 1'))
TXT.append(text([('every', t_every), ('month', t_month)], (120, 228), 64, CREAM, SANS, 500, region=[96, 160, 560, 270], note='title line 2'))
# Source, on "by Google's own count": left column, short lines (column 120–560 is clear of the cube)
src_out = (t_grew - 0.35, 0.3)
TXT.append(text([("Google's count", t_by)], (120, 340), 48, CREAM, MONO, 400, tier='secondary', fade=src_out, region=[96, 280, 560, 700], note='source'))
TXT.append(text([('Sundar Pichai', t_by+0.12)], (120, 400), 48, MUTED, MONO, 400, tier='secondary', fade=src_out, region=[96, 280, 560, 700], note='source'))
TXT.append(text([('I/O, May 2026', t_by+0.24)], (120, 460), 48, MUTED, MONO, 400, tier='secondary', fade=src_out, region=[96, 280, 560, 700], note='source'))
# L03: the 2024 cube rises on "grew"; its label sits above it in the clear left column
l24_out = (t_public - 0.3, 0.5)
TXT.append(text([('May 2024', t_grew+0.5)], (120, 560), 56, CREAM, SANS, 500, tier='secondary', fade=l24_out, region=[96, 480, 560, 700], note='2024 label'))
TXT.append(text([('9.7 trillion', t_grew+0.6)], (120, 640), 64, AMBER, SANS, 600, fade=l24_out, region=[96, 480, 560, 700], note='2024 value'))
# ×330 counter, right column (clear until the third cube rises)
x330_out = (t_usable - 0.6, 0.4)
TXT.append({'type': 'readout', 'at': [1390, 290], 'format': {'int': True, 'prefix': '×'},
            'style': {'family': SANS, 'weight': 600, 'size': 104, 'color': AMBER, 'shadow': SHADOW},
            'time': [t_more, x330_out[0]+x330_out[1]], 'tracks': {'value': [[t_more, 1], [t_times+0.2, 330, 'quint']],
              'opacity': [[t_more, 0], [t_more+0.3, 1, 'quint'], [x330_out[0], 1], [sum(x330_out), 0, 'in']]}})
wx, ax, dx = measure('×330', SANS, 600, 104)
LABELS.append({'text': '×330', 'box': [1390, 290-ax, 1390+wx, 290+dx], 'size': 104, 'tier': 'title', 't': [t_more, sum(x330_out)], 'note': 'counter'})
TXT.append(text([('in', t_two-0.1), ('two', t_two), ('years', word('L03', 'years'))], (1390, 370), 60, CREAM, SANS, 500, tier='secondary', fade=x330_out,
                region=[1370, 150, 1824, 420], note='counter caption'))
# L04: third cube = all usable public text written by people (Epoch AI estimate). Paper-cream, like text.
lp_out = (t_about - 0.5, 0.4)
R = [1370, 100, 1824, 420]
TXT.append(text([('public', t_public), ('text', word('L04', 'text'))], (1390, 160), 64, CREAM, SANS, 500, fade=lp_out, region=R, note='pub label'))
TXT.append(text([('by', word('L04', 11)), ('people', word('L04', 'people'))], (1390, 236), 64, CREAM, SANS, 500, fade=lp_out, region=R, note='pub label'))
TXT.append(text([('300', t_300), ('trillion', word('L04', 'trillion'))], (1390, 316), 64, AMBER, SANS, 600, fade=lp_out, region=R, note='pub value'))
TXT.append(text([('Epoch AI est.', t_estim)], (1390, 384), 48, MUTED, MONO, 400, tier='secondary', fade=lp_out, region=R, note='pub source'))
# L05: about a tenth — the cream bottom slab; label left of the slab
tenth_out = (t_every7 - 0.2, 0.4)
TXT.append(text([('about', t_about), ('1/10', t_tenth)], (120, 640), 64, CREAM, SANS, 600, fade=tenth_out, region=[96, 480, 560, 700], note='tenth label'))
# L07: more than ten times, every month
R7 = [1370, 100, 1824, 420]
TXT.append(text([('more', word('L07', 'more')), ('than', word('L07', 'than'))], (1390, 190), 60, CREAM, SANS, 500, tier='secondary', region=R7, note='ten label'))
TXT.append({'type': 'readout', 'at': [1390, 310], 'format': {'int': True, 'suffix': '×'},
            'style': {'family': SANS, 'weight': 600, 'size': 112, 'color': AMBER, 'shadow': SHADOW},
            'time': [t_ten, END], 'tracks': {'value': [[t_ten, 1], [word('L07', 'times')+0.2, 10, 'quint']],
              'opacity': [[t_ten, 0], [t_ten+0.3, 1, 'quint']]}})
wx, ax, dx = measure('10×', SANS, 600, 112)
LABELS.append({'text': '10×', 'box': [1390, 310-ax, 1390+wx, 310+dx], 'size': 112, 'tier': 'title', 't': [t_ten, END], 'note': 'ten counter'})
TXT.append(text([('again', t_again), ('and', word('L07', 'and')), ('again', word('L07', 24))], (1390, 390), 56, CREAM, SANS, 500, tier='secondary', region=R7, note='again'))
assert LINES['L07']['words'][24]['w'] == 'again'

def hull(nm):
    pts = [v for k, v in A.items() if k.startswith(nm+'_c')]
    pts = sorted(pts); 
    def cr(o, a, b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cr(hi[-2], hi[-1], p) <= 0: hi.pop()
        hi.append(p)
    return lo[:-1]+hi[:-1]
KEEPOUT.append({'name': 'month cube', 'poly': hull('2026'), 't': [5.4, END]})
KEEPOUT.append({'name': 'May 2024 cube', 'poly': hull('2024'), 't': [t_grew, END]})
KEEPOUT.append({'name': 'public text cube', 'poly': hull('pub'), 't': [t_usable, END]})
root = {'type': 'group', 'children': [a1, stage, motes] + TXT}
write(U, {'unit': U, 'title': 'Measure', 'place': 'the model city at dusk', 'duration': END - START,
          'assets': assets, 'root': root})
