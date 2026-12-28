"""Style frame 6, film time 0:25.0 (C3, 1,000 m up over the sea, 1.13 km east of the cliff face, 24 mm, pitch +0.5):
the wall's face, the strip and the cliff base (style items 2, 5 and 18; V7-09).

v3 (review-style-v2 SF6 1-4): the face is lit as a cloud bank, not as a dust wall. One key from the sky (from the
camera side, the south and above) gives every head a lit side and a shade side; the height gradient runs from a dark
mauve-grey foot (the underside's family, Revision 8.3) to warm-white lavender tops, brightest at the top; the creases
between heads are darker and cooler, and only in the lower third do they, and the heads' undersides, glow honey from
within (the token light). Mid-scale relief 8-12 % at 40-120 px. The top edge is cauliflower: heads at two scales along
the crest (65-130 m and 30-40 m), rounded over by their 2D distance to the sky, with a thin warm backlit rim; no crown
above y 60. The strip is light lying on the cloud: both edges feathered over about 10 px and wandering +-6 m, its
opacity varying +-8 % along its length. The foot shows 40-80 px of hanging lobes below the strip, mauve-grey with honey
seams. The headline snippet is "FAIR OPENS" (Revision 8.3, R83-3: no weather word on the cloud).
Pass: 'a huge cloud bank at sunset'; fail: dust storm, sandstorm, bread, wall of foam, curtain, domes, news ticker.
"""
import sys
import os
import math
import time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sflib as L
from sflib import PAL, lin, hsh
import bpy

T = 25.0
TAG = 'sf6_0025'
ENV = os.environ
t0 = time.time()
sc = L.new_scene(TAG)
L.make_groups()
cam = L.camera_at(T, clip_start=5.0, clip_end=3.0e5)

import sfstage as S
import sfcloud as K
import world as Wd
import timeline as Tl

# ---- v3 (review-style-v2 SF6 3): the headline snippet is "FAIR OPENS", not "STORM HITS". The strip lies on a cloud; a
#      weather or disaster word on it turns the cloud into a dust storm for a cold viewer (review v2: "STORM HITS" on an
#      orange wall read as a news ticker over a dust storm). "FAIR OPENS" keeps the kind (a news headline in bold
#      capitals, recognised by its look), names no weather, and is width-neutral (363.4 m against 368.9 m in Liberation
#      Sans Bold at em 60 m), so the row's layout, its 3.10 km repeat and every other snippet's place hold. Shot plan
#      Revision 8.3, row R83-3.
Tl.SNIP[7] = ('FAIR OPENS', Tl.LS+'LiberationSans-Bold.ttf')
Tl.STRIP, Tl.REPEAT = Tl._strip_layout()

FACE = Wd.FACE
# ---- the sky above the wall: lavender, warming toward the horizon behind it (the afterglow is hidden by the wall)
L.world_gradient([(-6.0, '#9C8C9C'), (0.0, '#C9AFB2'), (6.0, '#B5AAC0'), (20.0, PAL['sky_mid']), (60.0, PAL['sky_top'])])

# ---- the city under the deck, seen under the cliff base (the frame foot)
haze_city = '#6F6274'
m_city = S.mat_stage('stage_city', haze=haze_city, haze_D=5200.0, haze_max=0.82, honey_from_above=0.30)
blds = S.visible_buildings(cam, maxd=9000.0, pool=S.with_landmarks(Wd.CITY))
S.city_mesh('city', blds, m_city, chamfer=1.2, cam=cam, detail_d=0.0, roof_d=4500.0)
m_ground = S.mat_ground('stage_ground', haze=haze_city, haze_D=6500.0, haze_max=0.86)
S.terrain('terrain', cam, m_ground, r0=200.0, r1=40000.0, half_fov=45.0, na=360, growth=1.010)
m_sea = L.new_material('sea'); ms, b = m_sea
b.out_emission(L.hazed(b, b.rgb('#3C4258'), haze='#8E8296', D=9000.0, mx=0.6))
L.mesh_obj('sea', np.array([[FACE, -9000, -0.5], [9000, -9000, -0.5], [9000, 9000, -0.5], [FACE, 9000, -0.5]]),
           np.array([[0, 1, 2, 3]], np.int32), mat=ms)

# ---- the face (a cloud bank) with its billowed top and its foot of hanging lobes
m_face = K.mat_face3('deck_face')
# the crest: no crown above +480 px (y 60, plan line 8); the mean top near +439 px. Shift the crest so its highest
# point in frame projects at y 64 or lower.
shift = 0.0
for it in range(3):
    ys_ = np.linspace(cam.pos[1]-1700.0, cam.pos[1]+1700.0, 1000)
    cr_, _ = K.crest_profile(ys_, top_mean=1395.0+shift)
    px_, py_, _ = cam.px(np.stack([np.full_like(ys_, FACE), ys_, cr_], -1))
    inf = (px_ > -20) & (px_ < 1940)
    ytop = float(py_[inf].min())
    if ytop >= 64.0:
        break
    shift -= (64.0-ytop)*(1127.0/1280.0)+1.0
face_ob, (FX, FY, FZ, CREST) = K.face_wall3('deck_face', cam, m_face, FACE, y0=cam.pos[1]-1700.0, y1=cam.pos[1]+1700.0,
                                            crest_shift=shift)

# ---- the strip: cream paper-light band (600-675 m, 40 % translucent, its top feathered) with one row of real public text
STRIP_X = FACE+25.0+2.0
# ---- the strip (v3, review-style-v2 SF6 3): cream paper-light at 60 % (40 % translucent), both edges feathered over
#      about 10 px on screen (594-604 m and 672-682 m: the text and its 6 px ring stay on the opaque core), its opacity
#      varying +-8 % along its length (light on cloud, never a printed band with ruled edges)
m_band = L.new_material('strip_band'); mb, b = m_band
pz = b.sep(b.geo().outputs['Position'])
gy, gz = pz[1], pz[2]
wob = b.mul(b.sub(b.noise(b.comb(gy, 0.0, 0.0), 1.0/150.0, detail=2.0, rough=0.5), 0.5), 12.0)   # the edges wander +-6 m
feather = b.mul(b.smooth(b.add(593.0, wob), b.add(604.0, wob), gz), b.sub(1.0, b.smooth(b.add(672.0, wob), b.add(683.0, wob), gz)))
var = b.add(0.92, b.mul(0.16, b.noise(b.comb(b.mul(gy, 1.0), 0.0, 0.0), 1.0/260.0, detail=1.0, rough=0.4)))
b.out_emission(PAL['cream'], alpha=b.mul(b.mul(0.6, feather), var))
ya_, yb_ = cam.pos[1]-1700.0, cam.pos[1]+1700.0
band = L.mesh_obj('strip_band', np.array([[STRIP_X, ya_, 592.0], [STRIP_X, yb_, 592.0], [STRIP_X, yb_, 684.0], [STRIP_X, ya_, 684.0]]),
                  np.array([[0, 3, 2, 1]], np.int32), mat=mb)
m_ink = L.mat_text('strip_ink', PAL['ink'])
texts = []
base_off = 22.5
U = np.array([0.0, 1.0, 0.0]); V = np.array([0.0, 0.0, 1.0])
k0 = math.floor((ya_-Tl.STRIP[0][0])/Tl.REPEAT)-1
for k in range(k0, k0+4):
    for (a, b_, i) in Tl.STRIP:
        a2, b2 = a+k*Tl.REPEAT, b_+k*Tl.REPEAT
        if b2 < ya_ or a2 > yb_:
            continue
        s_, path = Tl.SNIP[i]
        ob, wm = L.shaped_text_obj(f'strip_{k}_{i}', s_, path, Tl.EM_STRIP, np.array([STRIP_X+1.0, a2, 600.0+base_off]), U, V, m_ink)
        texts.append((ob, s_, path, a2))

t_build = time.time()-t0
if ENV.get('SF_TEST'):
    sc.render.resolution_percentage = int(ENV.get('SF_PCT', '50'))
    sc.cycles.samples = 8
    sc.render.filepath = '/tmp/sf/test6_'+ENV['SF_TEST']+'.png'
    bpy.ops.render.render(write_still=True)
    raise SystemExit
frame = f'{L.OUT}/frames/{TAG}.png'
times = L.render_timed(frame, warm=True)
# masks for the recognition text: every snippet, and the Latin ones alone (for the em)
L.render_mask(f'{L.OUT}/frames/masks/{TAG}_strip.png', [t[0] for t in texts])
lat = [t for t in texts if t[1] in ('FAIR OPENS', '+1 same bug', '2 cups flour', 'The Nile flows north.', 'Call me Ishmael.')]
inview = []
for (ob, s_, path, a2) in lat:
    x0, _, _ = cam.px(np.array([STRIP_X, a2, 640.0]))
    if 100 < float(x0) < 1600:
        inview.append((ob, s_, path))
if inview:
    L.render_mask(f'{L.OUT}/frames/masks/{TAG}_latin.png', [inview[0][0]])
size = L.save_blend(f'{L.OUT}/{TAG}.blend')
info = dict(tag=TAG, t=T, build_s=round(t_build, 1), render=times, blend_mb=round(size, 1),
            snippets=[t[1] for t in texts], latin_measured=(inview[0][1] if inview else None),
            latin_font=(inview[0][2] if inview else None),
            crest_shift=round(shift, 1), crest_top_px=round(ytop, 1), camera=dict(pos=cam.pos.tolist(), pitch=cam.pitch, yaw=cam.yaw, focal=cam.focal))
L.log_json(f'{L.OUT}/frames/{TAG}.json', info)
print(info)
