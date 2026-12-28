"""The light of each act (the colour script's keys, style bible section 4). One look and one sky per act; scripts
read the act from the environment (ACT=1..4) so one scene renders in every act's light.

  1  lavender dusk (what it is): the afterglow key, mauve shade, lavender sky        frame mean L* 45-50
  2  rose dusk (what it means now): the key and shade turn rose, the sky warmer       Delta E >= 10 from act 1
  3  blue hour into night (how it started): a cool low key, deep blue shade, lit windows carry the frame
  4  warm dusk (what comes next): a golden key, warmer than act 1 by a visible step, the shade lifted
"""
import os
import blib
from blib import BP

ACT_LOOK = {
    1: dict(blib.LOOK_DUSK2),
    2: dict(blib.LOOK_DUSK2, key='#FFB4A4', shadow='#C88EA6', fill='#A884B0', rim='#FFA890', haze='#C08EA6', occl='#5A3C52'),
    3: dict(blib.LOOK_DUSK2, key='#B8C4EC', key_k=0.62, shadow='#4C5280', fill='#5E6CA0', fill_k=0.34, rim='#9CB0E8',
            rim_k=0.30, haze='#4E5680', occl='#2E3252'),
    4: dict(blib.LOOK_DUSK2, key='#FFD49C', key_k=1.18, shadow='#C2A6B0', fill='#A08CAA', rim='#FFC890', haze='#C4A4A4'),
}
ACT_SKY = {
    1: (blib.SKY_DUSK_W, blib.SKY_DUSK_E),
    2: ([(-5, '#94708A'), (0, '#F8B49C'), (3, '#F2A098'), (9, '#E098AC'), (22, '#B07EA8'), (60, '#74588A')],
        [(-5, '#74587E'), (0, '#D09CB0'), (7, '#BC88B0'), (20, '#9C78AC'), (45, '#7C6098'), (75, '#74588A')]),
    3: ([(-5, '#2C2E4A'), (0, '#6E78A8'), (3, '#5C6698'), (9, '#4A5488'), (22, '#363E70'), (60, '#1E2246')],
        [(-5, '#24263E'), (0, '#4A5280'), (7, '#3C4474'), (20, '#30386A'), (45, '#242A58'), (75, '#1E2246')]),
    4: ([(-5, '#9A7A80'), (0, '#FCD8A0'), (3, '#F8C890'), (9, '#EAB8A0'), (22, '#B898A8'), (60, '#746484')],
        [(-5, '#786070'), (0, '#D8B4A8'), (7, '#C4A2A8'), (20, '#A48CA8'), (45, '#847098'), (75, '#746484')]),
}


def act():
    return int(os.environ.get('ACT', '1'))


def look(base=None):
    """the act's look, optionally merged over a scene's own look (its haze distances etc.)"""
    L = dict(ACT_LOOK[act()])
    if base:
        keep = {k: base[k] for k in ('haze_D', 'haze_max', 'occl_dist') if k in base}
        L.update(keep)
    return L


def sky(west=(-0.86, -0.38)):
    w, e = ACT_SKY[act()]
    return blib.sky_world(w, e, light_k=0.0, west=west)


# the token cloud in each act's light (cloud2.mat_cloud2 reads these): the same three value groups, re-lit
CLOUD_ACT = {
    1: {},
    2: dict(top='#FFDCD4', lit='#F8B8B0', mid='#D696AE', shade='#AE7CA4', base='#5A3C5C', base_b='#74506E',
            belly='#A2646E', base_thin='#A0708C', haze='#C08EA6', rim='#FFB8A4'),
    3: dict(top='#A4AED2', lit='#8C96C0', mid='#6C72A0', shade='#525886', base='#2A2C4A', base_b='#383A5C',
            belly='#46466A', base_thin='#5A5E86', haze='#4E5680', rim='#B8C4EE'),
    4: dict(top='#FFF2DE', lit='#FAD4AA', mid='#DCB0AC', shade='#B496A8', base='#644A5C', base_b='#7C5E6C',
            belly='#A87862', base_thin='#A88A92', haze='#C8A6A0', rim='#FFD8A0'),
}
