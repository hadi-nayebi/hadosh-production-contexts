"""Cloud v2 sheet panels: python3.13 env_cloud_sheet.py --panel street|eye|sea|above|night|kf16|kf36look|kf07look
[--pct 100] [--finish 5]. 1920x1080, Cycles 16 spp, no denoiser; Kuwahara finish in the comp (size 5).
Cameras are lookdev's cloud-sheet cameras (same framings, so v1 and v2 compare), plus kf07look (from the sea,
about 4.6 km, 28 mm, the cloud in the upper middle like concept KF07)."""
import os
import sys
import math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import env_common as E  # noqa: E402
import bpy  # noqa: E402
import env_cloud_obj as CO  # noqa: E402
S = E.S
LC_CC = CO.CC
panel = sys.argv[sys.argv.index('--panel') + 1]
pct = int(sys.argv[sys.argv.index('--pct') + 1]) if '--pct' in sys.argv else 100
fin = float(sys.argv[sys.argv.index('--finish') + 1]) if '--finish' in sys.argv else 5.0
night = panel == 'night'
sc = E.scene('cloudv2_' + panel, spp=16, pct=pct, night=night)
T = (LC_CC[0], LC_CC[1], 900.0)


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
if panel == 'street':
    cam, pos = S.cam_from(T, 300.0, 1300.0, 1.7, 18.0, aim_z=900.0, off=(0, 60))
elif panel == 'eye':
    cam, pos = S.cam_from(T, 315.0, 2000.0, 880.0, 28.0)
elif panel == 'sea':
    cam, pos = S.cam_from(T, 312.0, 8000.0, 15.0, 60.0, aim_z=700.0, off=(0, -90))
elif panel == 'above':
    cam, pos = S.cam_from(T, 300.0, 2600.0, 4300.0, 32.0, aim_z=700.0)
elif panel == 'night':
    cam, pos = S.cam_from(T, 318.0, 3200.0, 600.0, 32.0, aim_z=820.0)
elif panel == 'kf36look':
    cam, pos = S.cam_from(T, 300.0, 2300.0, 2.0, 28.0, aim_z=820.0, off=(-420, -140))
elif panel == 'kf07look':
    cam, pos = S.cam_from(T, 305.0, 4600.0, 12.0, 28.0, aim_z=900.0, off=(0, -120))
elif panel == 'kf16':
    sys.path.insert(0, S.STUDIO + '/05-keyframes/scripts')
    import keys4
    k = keys4.BY_ID[16]
    cam = S.D.Cam(k['pos'], k['bearing'], k['pitch'], k['lens'])
    S.D.camera(cam, clip=(0.5, 4.0e5))
ob = CO.cloud_object('night' if night else 'dusk', lens=cam.lens)
if fin > 0:
    E.finish(sc, size=fin)
out = os.path.join(E.RENDERS, 'cloudv2_%s.png' % panel)
E.render(out, label='cloudv2_' + panel)
if '--blend' in sys.argv:
    E.save_blend(os.path.join(E.BLEND, 'cloud_v2.blend'))
