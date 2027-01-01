"""City test panels (1920x1080, Cycles, 16 spp, no denoiser; the river one glossy bounce).
python3.13 lcity_sheet.py --panel kf16|kf31|street|skyline [--pct 50] [--cloud]"""
import os
import sys
import time
import json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault('LSTEP', '0.2')
import bpy  # noqa: E402
import lscene as S  # noqa: E402
import lcity as LCY  # noqa: E402

panel = sys.argv[sys.argv.index('--panel') + 1]
pct = int(sys.argv[sys.argv.index('--pct') + 1]) if '--pct' in sys.argv else 100
sc = S.scene('city_' + panel, spp=16, pct=pct)
S.sky_streaks()
sc.cycles.glossy_bounces = 1
sc.cycles.max_bounces = 2
T0 = time.time()
mat = LCY.mat_city()
obs, n = LCY.build_buildings(mat)
lms = LCY.landmarks(mat)
trees, nt = LCY.build_trees(mat)
qm = LCY.ground_and_water()
LCY.bridges(qm)
qm.obj('quays', mat)
LCY.skyline_cards(LCY.DEFAULT_CARDS)
if panel in ('quay', 'street'):
    LCY.street_lamps()
build_s = time.time() - T0
sys.path.insert(0, S.STUDIO + '/05-keyframes/scripts')
import keys4  # noqa: E402
if panel in ('kf16', 'kf31'):
    k = keys4.BY_ID[16 if panel == 'kf16' else 31]
    c = S.D.Cam(k['pos'], k['bearing'], k['pitch'], k['lens'])
    S.D.camera(c, clip=(0.5, 4.0e5))
elif panel == 'street':
    # standing on the north quay of the mid city, looking up-river (west) along the fronts
    S.look_cam((-700.0, G_y := 52.0, 1.7), (-1000.0, 70.0, 14.0), 28)
elif panel == 'quay':
    # v2 near test in the spirit of concept KF36: from the south quay, low over the river, across at the mid city's
    # north front (7-storey mansard houses about 85 m away), the quay lamps and trees, reflections in the water
    S.look_cam((-905.0, -61.2, 2.3), (-990.0, 20.0, 15.5), 28)   # at the kerb (no dead paving in the foreground), aimed west to hold the cloud top-left (KF36)
elif panel == 'skyline':
    # from the south bank's park edge, a long lens across the river at the old town's skyline
    S.look_cam((-1200.0, -260.0, 6.0), (-1600.0, 200.0, 30.0), 50)
if '--cloud' in sys.argv:
    import lcloud_obj as CO
    cob = CO.cloud_object('dusk')
    if os.environ.get('LCLOUD_GLOSSY', '1') == '0':
        cob.visible_glossy = False     # the river does not reflect the volume (cost test)
out = os.path.join(S.RENDERS, 'city_%s%s.png' % (panel, '_cloud' if '--cloud' in sys.argv else ''))
rs = S.render(out, label='city_' + panel + ('_cloud' if '--cloud' in sys.argv else ''), times=True)
info = dict(buildings=n, trees=nt, build_s=round(build_s, 1), render_s=round(rs, 1),
            faces=sum(len(o.data.polygons) for o in obs))
jp = os.path.join(S.RENDERS, 'city_info.json')
d = json.load(open(jp)) if os.path.exists(jp) else {}
d[panel] = info
json.dump(d, open(jp, 'w'), indent=1)
print('INFO', panel, info, flush=True)
if '--blend' in sys.argv:
    S.save_blend(os.path.join(S.LOOK, 'city_%s.blend' % panel))
