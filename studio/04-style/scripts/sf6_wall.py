"""Style frame 6, film time 0:25.0 (C3, 1,000 m up over the sea, 1.13 km east of the cliff face, 24 mm, pitch +0.5):
the wall's face, the strip and the cliff base (style items 2, 5 and 18; V7-09).

Act 1's longest-held look (0:11-0:38 and 2:06-2:10). Locks: the face as a cloud bank (cumulus columns of soft merged
heads, honey glowing from within at its base, lavender toward its billowed top, the top backlit by the afterglow behind
the wall), never a curtain, rows of domes, lampshades or jellyfish; the strip along its foot (cream paper-light, 40 %
translucent, the honey wall showing through, one row of real public writing of many kinds in dark ink, em 60 m,
correctly shaped in every script); the cliff base as the underside's pouches carried to the edge, never a ruled line;
the city under the deck beneath it. Pass: 'a huge cloud bank'; fail: curtain, domes, jellyfish, lampshades.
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
m_face = K.mat_face('deck_face')
K.face_wall('deck_face', cam, m_face, FACE, y0=cam.pos[1]-1700.0, y1=cam.pos[1]+1700.0)

# ---- the strip: cream paper-light band (600-675 m, 40 % translucent, its top feathered) with one row of real public text
STRIP_X = FACE+25.0+2.0
m_band = L.new_material('strip_band'); mb, b = m_band
tc = b.node('ShaderNodeTexCoord')
gz = b.sep(tc.outputs['Object'])[2]
feather = b.sub(1.0, b.smooth(0.80, 1.0, gz))          # the top edge feathered (the figure is an estimate)
b.out_emission(PAL['cream'], alpha=b.mul(0.6, feather))
ya_, yb_ = cam.pos[1]-1700.0, cam.pos[1]+1700.0
band = L.mesh_obj('strip_band', np.array([[STRIP_X, ya_, 600.0], [STRIP_X, yb_, 600.0], [STRIP_X, yb_, 675.0], [STRIP_X, ya_, 675.0]]),
                  np.array([[0, 3, 2, 1]], np.int32), mat=mb)
# object-space z 0-1 across the band's height for the feather
me = band.data
for v in me.vertices:
    v.co.z -= 600.0
band.location.z = 600.0
band.scale.z = 1.0
for v in me.vertices:
    v.co.z /= 75.0
band.scale.z = 75.0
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
lat = [t for t in texts if t[1] in ('STORM HITS', '+1 same bug', '2 cups flour', 'The Nile flows north.', 'Call me Ishmael.')]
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
            camera=dict(pos=cam.pos.tolist(), pitch=cam.pitch, yaw=cam.yaw, focal=cam.focal))
L.log_json(f'{L.OUT}/frames/{TAG}.json', info)
print(info)
