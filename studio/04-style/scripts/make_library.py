"""Quadrillion stage 3: the look library for the asset stage (04-style/look_library.blend).

Holds, with fake users so they survive linking: the shared node groups (SF_Haze, SF_Cloud), every material the style
frames use with the values they were approved with, the puff prototypes (8 small cumulus meshes), and a palette text
block. Asset scripts link from here (bpy.data.libraries.load(..., link=True)) instead of re-creating looks.

v2 (after review-style-v1): the underside is LK_deck_underside (revision 8.3: mauve-grey cloud, honey in the seams and
lit bellies; it reads the per-vertex attributes th and belly that sfstage.underside2 writes); LK_deck_underside_v1 is
kept for reference only. New: the deck top near the camera and its glow shell (SF2), the wall's face (SF6), the night
land (SF2, SF3), the region's rivers, the water with the slit's reflection, the quay line, the stone pre-lit surface of
the window-level facade and its room walls (SF7), the rain shaft veil (SF4), the landing glow.

v3 (after review-style-v2): the approved v3 looks are appended from the v3 frames' own .blend files (so their values are
exactly those the frames were rendered with) and renamed LK_*_v3: the face lit as cloud (SF6, R83-2), the strip's band
and ink (SF6), the region glow shell (SF2, R83-3), the night land and rivers (SF2, SF3), Act 4's clumps, woodlots and
rain (SF4), the city with roof families (SF4), the window-level stone in courses, its reveal, sill and rooms, and the
people's materials (SF7; the figures themselves are in figures/figure_sheet.blend). v2 looks they replace are kept for
reference with their v2 names.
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

import sfregion as R
mats = [
    S.mat_underside3('LK_deck_underside'),
    S.mat_underside('LK_deck_underside_v1'),
    K.mat_cloud_top('LK_deck_top_near', lit='#F2C793', shadow='#8A7896', trough='#DC984C', eglow_amt=0.40, tglow_amt=0.55, rim_amt=0.5),
    K.mat_glow_shell('LK_deck_glow_shell'),
    K.mat_face('LK_deck_face'),
    K.mat_puff('LK_film_puff', light=(-0.96, 0.0, 0.28), shadow='#B89088', lit='#F5D2A4', glow='#F0A646', glow_amt=1.25,
               haze='#B39CA8', haze_D=9000.0, haze_max=0.75, rim_amt=0.5, wrap=0.6, edge_soft=0.85),
    R.mat_night_land('LK_night_land', haze='#2A2C3A', haze_D=70000.0, haze_max=0.85, fpx=1205.0, relief_k=0.6),
    S.mat_water2('LK_water_underdeck_slit', haze='#6F6274'),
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
    L.mat_emit('LK_river_night', '#262A36'),
    L.mat_emit('LK_quay_line', '#8A8178'),
    C.mat_sprite('LK_landing_glow', halo=0.5, core=0.18, soft=0.12),
    C.mat_sprite('LK_town_glow', halo=0.9, core=0.0, soft=0.01),
    L.mat_prelit('LK_stone_dusk_shade', '#625C56', amb=0.92, sky_k=0.18, down_k=0.35, noise=0.05),
    L.mat_prelit('LK_room_wall', '#4E4038', lamp=(0.0, 0.0, 0.0), lamp_r=1.3, lamp_k=0.55, amb=0.95, sky_k=0.0, down_k=0.0),
]
for m in mats:
    m.use_fake_user = True
for g in bpy.data.node_groups:
    g.use_fake_user = True
V3 = {'sf6_0025': ['deck_face', 'strip_band', 'strip_ink'],
      'sf2_0112': ['deck_glow', 'night_land', 'rivers', 'electric'],
      'sf3_0120': ['honey', 'town_glow'],
      'sf4_0205': ['film_clump', 'film_haze', 'woodlots', 'rain_shaft', 'rain_bead', 'landing_glow', 'stage_city', 'stage_ground', 'roads', 'town_lights'],
      'sf7_0045': ['stone', 'reveal', 'sill', 'low_0', 'wall_0', 'floor_0', 'lamp_shade', 'ring', 'answer_text',
                   'her_skin', 'her_hair', 'her_top', 'her_bottom', 'ph_skin', 'ph_hair', 'ph_top', 'ls_skin', 'ls_hair', 'ls_top']}
for f, names in V3.items():
    with bpy.data.libraries.load(f'{L.OUT}/{f}.blend', link=False) as (src, dst):
        dst.materials = list(names)
    for m in dst.materials:
        m.name = 'LK_'+m.name.split('.')[0]+'_v3'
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
