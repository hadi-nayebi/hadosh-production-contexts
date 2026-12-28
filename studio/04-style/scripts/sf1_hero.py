"""Style frame 1, film time 0:03.0 (C1): the hero line under the cloud's underside.

Locks: the underside as a lit cloud base (never mud or smog), the afterglow slit under the deck's far edge, the soft
skyline and the river into the afterglow, the hero line's treatment (light cream #FCF3E0, no patch, no halo, 4.5:1 on
the ring), the far rising words by their em.
"""
import sys
import os
import math
import time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sflib as L
from sflib import PAL
import bpy

T = 3.0
TAG = 'sf1_0003'
t0 = time.time()
sc = L.new_scene(TAG)
L.make_groups()
cam = L.camera_at(T, clip_start=0.5, clip_end=1.0e6)

import sfstage as S
import sfchar as C
import world as Wd
import c1_c2 as P12

# ---- sky: only the slit under the deck's far edge shows (under 1.3 deg above eye level): the afterglow band
L.world_gradient([(-4.0, '#C9A79A'), (0.0, PAL['afterglow_hot']), (0.7, '#E2BBA0'), (1.6, '#D3B1AE'), (4.0, '#BBA9BE'),
                  (12.0, PAL['sky_mid']), (60.0, PAL['sky_top'])])

# ---- the stage
haze_city = '#6F6274'          # the air under the deck: shaded, a warm dark mauve (the far land a silhouette against the slit)
m_city = S.mat_stage('stage_city', haze=haze_city, haze_D=5200.0, haze_max=0.82, honey_from_above=0.30)
blds = S.visible_buildings(cam, maxd=9500.0, pool=S.with_landmarks(Wd.CITY))
S.city_mesh('city', blds, m_city, chamfer=1.2, cam=cam)
m_ground = S.mat_ground('stage_ground', haze=haze_city, haze_D=6500.0, haze_max=0.86)
S.terrain('terrain', cam, m_ground, r0=15.0, r1=46000.0, half_fov=40.0, na=360, growth=1.010)
m_water = S.mat_water2('stage_water', haze=haze_city, cam_z=cam.pos[2])
S.river('river', m_water)
m_quay = L.new_material('quay'); mq, b = m_quay; b.out_emission(L.hazed(b, b.rgb('#8A8178'), haze=haze_city, D=5200.0, mx=0.82))
S.quay_lines('quay', mq)
m_tree = S.mat_trees('stage_trees', haze=haze_city, haze_D=5200.0, haze_max=0.82)
S.river_trees('river_trees', m_tree)
m_kerb = L.new_material('kerb'); mk, b = m_kerb; b.out_emission(L.hazed(b, b.rgb('#6E6A6A'), haze=haze_city, D=5200.0, mx=0.82))
m_lamp = L.mat_emit('lamp', '#E6C796')
S.promenade('promenade', mk, m_lamp, step=1e9)

# ---- the deck's underside, its three hill gaps (seen as shaded slits), and their walls
ENV = os.environ
m_under = getattr(S, ENV.get('SF_UMAT', 'mat_underside3'))('deck_underside', edge_amt=float(ENV.get('SF_EDGE', '0.85')))
S.underside2('deck_underside', cam, m_under, gaps=Wd.GAPS_U, r0=float(ENV.get('SF_UNDER_R0', '1200')))

# ---- the hero line: one line at t 2.6-7.28, at (XW, 0, h), line height h/45, light cream, facing east
h = P12.h(T)
lh = h/45.0
em_m = lh/1.28
hero_pos = np.array([Wd.XW, 0.0, min(h, 600.0-0.55*h/45.0)])
m_hero = L.mat_text('hero_text', PAL['cream_light'])
hero = L.text_obj('hero_line', 'hamburger near me?', 'lora', em_m, hero_pos, (0, 1, 0), (0, 0, 1), m_hero)

# the hero box + 1 em on screen (no background word inside it)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
ev = hero.evaluated_get(dg)
me = ev.to_mesh()
vv = np.array([ev.matrix_world @ v.co for v in me.vertices])
ev.to_mesh_clear()
sx, sy, sz = cam.px(vv)
em_px = em_m*cam.fpx/float(np.mean(sz))
box = (float(sx.min()), float(sy.min()), float(sx.max()), float(sy.max()))
clear = (box[0]-em_px, box[1]-em_px, box[2]+em_px, box[3]+em_px)

# ---- far words rising over the streets (density 0.95 at 0:03), by their em
items = C.declutter(cam, C.rising_words(cam, T, Wd.LANES, 0.95, clear_box=clear))
wobjs = C.build_words(cam, items, prefix='words')
nw = dict(word=sum(1 for k in items if k[0] == 'word'), block=sum(1 for k in items if k[0] == 'block'),
          mote=sum(1 for k in items if k[0] == 'mote'))

t_build = time.time()-t0
if ENV.get('SF_TEST'):
    sc.render.resolution_percentage = int(ENV.get("SF_PCT", "50"))
    sc.cycles.samples = 8
    sc.render.filepath = '/tmp/sf/test_'+ENV['SF_TEST']+'.png'
    bpy.ops.render.render(write_still=True)
    raise SystemExit
def finish():
    frame = f'{L.OUT}/frames/{TAG}.png'
    times = L.render_timed(frame, warm=True)
    L.render_mask(f'{L.OUT}/frames/masks/{TAG}_hero.png', [hero])
    size = L.save_blend(f'{L.OUT}/{TAG}.blend')
    info = dict(tag=TAG, t=T, build_s=round(t_build, 1), render=times, blend_mb=round(size, 1), hero_box=box, hero_em_px=round(em_px, 1),
                hero_pos=hero_pos.tolist(), words=nw, buildings=len(blds),
                camera=dict(pos=cam.pos.tolist(), pitch=cam.pitch, yaw=cam.yaw, focal=cam.focal))
    L.log_json(f'{L.OUT}/frames/{TAG}.json', info)
    print(info)


if not ENV.get('SF_BUILD_ONLY'):
    finish()
