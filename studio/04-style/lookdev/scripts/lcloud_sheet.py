"""Cloud test sheet panels (1920x1080, Cycles, 16 spp, no denoiser, the volume marched at step rate 0.2).
One panel per run:  python3.13 lcloud_sheet.py --panel NAME
Panels: street (from the street below), eye (eye level at 2 km), sea (from the sea at 8 km), above, night,
kf16 (the film's KF16 camera: the cloud at film scale), and the comparisons cmp_proof / cmp_r3 (the proof's v4.1
cloud and round 3's hero cloud, in the eye panel's camera framed to each cloud's own size).
The context ground is plain pre-lit land and sea (the city is the city sheet's job)."""
import os
import sys
import math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault('LSTEP', '0.2')
import bpy  # noqa: E402
import lscene as S  # noqa: E402
import lcloud as LC  # noqa: E402
import lcloud_obj as CO  # noqa: E402

panel = sys.argv[sys.argv.index('--panel') + 1]
pct = int(sys.argv[sys.argv.index('--pct') + 1]) if '--pct' in sys.argv else 100
night = panel == 'night'
sc = S.scene('cloud_' + panel, spp=16, pct=pct, night=night)
if os.environ.get('LSTREAKS') == '1' and not night:
    S.sky_streaks()     # v2 painted sky (stratus streaks), as the city panels
T = (LC.CC[0], LC.CC[1], 900.0)


def land_sea(night=False):
    """land west of the coast (x < 40 m, the quay line, running south-west), sea east: pre-lit, hazed"""
    m = bpy.data.materials.new('landsea'); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; N.clear(); Lk = nt.links.new
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); Lk(tc.outputs['Object'], sep.inputs[0])
    # coast: x = 40 + 0.25 y (y < 0: the coast runs south-south-west), softened over 30 m
    co = N.new('ShaderNodeMath'); co.operation = 'MULTIPLY_ADD'; co.inputs[1].default_value = -0.25; co.inputs[2].default_value = -40.0
    Lk(sep.outputs[1], co.inputs[0])
    ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; Lk(sep.outputs[0], ad.inputs[0]); Lk(co.outputs[0], ad.inputs[1])
    mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -30.0; mr.inputs[2].default_value = 30.0
    Lk(ad.outputs[0], mr.inputs[0])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0 / 900.0; nz.inputs['Detail'].default_value = 2.0
    Lk(tc.outputs['Object'], nz.inputs['Vector'])
    land = N.new('ShaderNodeMix'); land.data_type = 'RGBA'
    a, b = ('#15162A', '#1E1B30') if night else ('#2C2840', '#3A3350')
    land.inputs[6].default_value = S.D.lin(a); land.inputs[7].default_value = S.D.lin(b)
    Lk(nz.outputs['Fac'], land.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    Lk(mr.outputs[0], mx.inputs[0]); Lk(land.outputs[2], mx.inputs[6])
    mx.inputs[7].default_value = S.D.lin('#23264A' if night else '#6E6890')
    hz = N.new('ShaderNodeGroup'); hz.node_tree = S.A.haze_group(); hz.inputs['Scale'].default_value = 3.0
    Lk(mx.outputs[2], hz.inputs['Color'])
    em = N.new('ShaderNodeEmission'); Lk(hz.outputs['Color'], em.inputs['Color'])
    o = N.new('ShaderNodeOutputMaterial'); Lk(em.outputs[0], o.inputs['Surface'])
    ob = S.plane('ground', 0.0, 120000.0, m, centre=(0.0, 0.0))
    return ob


land_sea(night)
cam = None
if panel == 'street':
    # standing in the old town's street about 1.3 km south-east of the cloud's middle: base and pouches overhead-ish
    cam, pos = S.cam_from(T, 300.0, 1300.0, 1.7, 18.0, aim_z=900.0, off=(0, 60))
elif panel in ('eye', 'cmp_proof'):
    cam, pos = S.cam_from(T, 315.0, 2000.0, 880.0, 28.0)
elif panel == 'sea':
    cam, pos = S.cam_from(T, 312.0, 8000.0, 15.0, 60.0, aim_z=700.0, off=(0, -90))
elif panel == 'above':
    cam, pos = S.cam_from(T, 300.0, 2600.0, 4300.0, 32.0, aim_z=700.0)
elif panel == 'night':
    cam, pos = S.cam_from(T, 318.0, 3200.0, 600.0, 32.0, aim_z=820.0)
elif panel == 'kf36look':
    # the comparison framing: from the quay below, the cloud filling the upper left like concept KF36's cloud
    cam, pos = S.cam_from(T, 300.0, 2300.0, 2.0, 28.0, aim_z=820.0, off=(-420, -140))
elif panel == 'kf16':
    sys.path.insert(0, S.STUDIO + '/05-keyframes/scripts')
    import keys4
    k = keys4.BY_ID[16]
    c = S.D.Cam(k['pos'], k['bearing'], k['pitch'], k['lens'])
    S.D.camera(c, clip=(0.5, 4.0e5))
    cam = c

if panel == 'cmp_proof':
    sys.path.insert(0, S.STUDIO + '/04-style/directions/proof/scripts')
    import pcloud as PC
    PC.cloud41('pc', cam.pos, cam.fpx, 20.0, cam=cam)
elif panel == 'cmp_r3':
    sys.path.insert(0, S.STUDIO + '/05-keyframes/scripts')
    import hero3
    import cloud2
    ob = hero3.load()
    ob.data.materials.append(cloud2.mat_cloud2('c2'))
    V = np.array([v.co for v in ob.data.vertices]); lo, hi = V.min(0), V.max(0)
    Tr = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2)
    w_new = 1872.0
    S.cam_from(Tr, 315.0, 2000.0 * (hi[0] - lo[0]) / w_new, Tr[2] - 20.0, 28.0)
else:
    CO.cloud_object('night' if night else 'dusk')
out = os.path.join(S.RENDERS, 'cloud_%s%s.png' % (panel, os.environ.get('LSUFFIX', '')))
S.render(out, label='cloud_' + panel + os.environ.get('LSUFFIX', ''), times=True)
if '--blend' in sys.argv:
    S.save_blend(os.path.join(S.LOOK, 'cloud_%s.blend' % panel))
