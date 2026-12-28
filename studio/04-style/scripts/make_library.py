"""Quadrillion stage 3: the look library for the asset stage (04-style/look_library.blend).

Holds, with fake users so they survive linking: the shared node groups (SF_Haze, SF_Cloud), every material the style
frames use with the values they were approved with, the puff prototypes (8 small cumulus meshes), and a palette text
block. Asset scripts link from here (bpy.data.libraries.load(..., link=True)) instead of re-creating looks.
"""
import sys
import os
import json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sflib as L
from sflib import PAL
import bpy

sc = L.new_scene('look_library')
L.make_groups()
import sfstage as S
import sfcloud as K
import sfchar as C

mats = [
    S.mat_underside('LK_deck_underside'),
    K.mat_cloud_top('LK_deck_top'),
    K.mat_puff('LK_film_puff', light=(-0.96, 0.0, 0.28), shadow='#BE968A', glow='#F0AA4E', glow_amt=0.9),
    S.mat_stage('LK_stage_city_underdeck', haze='#6F6274', haze_D=5200.0, haze_max=0.82, honey_from_above=0.30),
    S.mat_stage('LK_stage_city_open_dusk', haze='#8E7E90', haze_D=9000.0, haze_max=0.8, honey_from_above=0.06, sky=0.34, roof_sky=0.06),
    S.mat_ground('LK_ground_underdeck', haze='#6F6274', haze_D=6500.0, haze_max=0.86),
    S.mat_ground('LK_ground_open_dusk', haze='#8E7E90', haze_D=12000.0, haze_max=0.85, fields=1.0, light=0.75,
                 far_haze=('#C9A99E', 9000.0, 22000.0)),
    S.mat_water('LK_water_underdeck', refl_far=PAL['afterglow_hot'], far=(1500.0, 7000.0), haze='#6F6274', haze_max=0.35),
    S.mat_trees('LK_trees'),
    C.mat_sprite('LK_light_electric', halo=0.22, core=0.24, soft=0.07),
    C.mat_sprite('LK_light_honey', halo=0.38, core=0.20, soft=0.10),
    C.mat_sprite('LK_rain_bead', halo=0.3, core=0.32, soft=0.12),
    C.mat_word('LK_word_cream', PAL['cream']),
    L.mat_text('LK_text_cream_light', PAL['cream_light']),
    L.mat_emit('LK_ink', PAL['ink']),
    L.mat_emit('LK_ink_honey', PAL['txt_honey']),
    L.mat_emit('LK_arc', PAL['arc']),
]
for m in mats:
    m.use_fake_user = True
for g in bpy.data.node_groups:
    g.use_fake_user = True
protos = K.puff_set('LK_puff', bpy.data.materials['LK_film_puff'], n=8)
for p in protos:
    p.data.use_fake_user = True
    p.use_fake_user = True
txt = bpy.data.texts.new('PALETTE.json')
txt.write(json.dumps({k: dict(hex=v, luminance=round(L.lum_hex(v), 4)) for k, v in PAL.items()}, indent=1))
txt.use_fake_user = True
print(L.save_blend(f'{L.OUT}/look_library.blend'), 'MB')
