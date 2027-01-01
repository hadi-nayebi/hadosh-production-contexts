"""Shared look-dev scene helpers: the look's scene (no denoiser), sky, haze, cameras aimed at a point, plain context
ground and sea (pre-lit emission), timed renders, 390 px copies."""
import math
import os
import sys
import time
import json
import numpy as np
import bpy

STUDIO = '/home/claude/q4/wt/studio'
for p in (STUDIO + '/04-style/directions/scripts', STUDIO + '/04-style/bible/scripts', STUDIO + '/05-keyframes/scripts',
          STUDIO + '/04-style/scripts'):
    if p not in sys.path:
        sys.path.insert(0, p)
import dlib as D  # noqa: E402
import a_common as A  # noqa: E402

LOOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDERS = os.path.join(LOOK, 'renders')
os.makedirs(RENDERS, exist_ok=True)
NIGHT_SKY = [(-5, '#2A2C4E'), (0, '#33345A'), (8, '#2B2D52'), (25, '#20234A'), (70, '#141838')]


def scene(name, spp=16, pct=100, night=False, transparent=16):
    sc = D.scene(name, samples=spp, diffuse=0, glossy=0, transparent=transparent)
    sc.cycles.use_denoising = False
    sc.cycles.use_animated_seed = False
    sc.render.resolution_percentage = pct
    sc.cycles.volume_bounces = 0
    try:
        sc.cycles.volume_biased = os.environ.get('LBIAS', '1') == '1'
        sc.cycles.volume_step_rate = float(os.environ.get('LSTEP', '1.0'))
        sc.cycles.volume_max_steps = 1024
    except Exception:
        pass
    if night:
        A.PAL['haze_cool'] = '#20244A'      # night air (A_Haze is built from PAL on first use, per process)
        A.PAL['haze_warm'] = '#30304E'
        D.world_gradient(NIGHT_SKY, az=(150.0, 6.0, '#3C4472', 0.6))
    else:
        A.sky()
    return sc


def look_cam(pos, target, lens, off=(0.0, 0.0), clip=(0.5, 4.0e5)):
    dx, dy, dz = target[0] - pos[0], target[1] - pos[1], target[2] - pos[2]
    b = math.degrees(math.atan2(dx, dy)) % 360
    p = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    fpx = lens / 36.0 * 1920.0
    b += math.degrees(math.atan2(-off[0], fpx))
    p += math.degrees(math.atan2(off[1], fpx))
    c = D.Cam(pos, b, p, lens)
    D.camera(c, clip=clip)
    return c


def cam_from(target, bearing_from_cam, dist, height, lens, off=(0.0, 0.0), aim_z=None):
    """camera `dist` m from target (horizontal), looking along `bearing_from_cam`"""
    b = math.radians(bearing_from_cam)
    pos = (target[0] - dist * math.sin(b), target[1] - dist * math.cos(b), height)
    t = (target[0], target[1], aim_z if aim_z is not None else target[2])
    return look_cam(pos, t, lens, off), pos


def prelit(name, col, haze_scale=1.0, strength=1.0, mottle=0.0, mscale=0.4):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; N.clear()
    em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = strength
    c = D.lin(col) if isinstance(col, str) else col
    rgb = N.new('ShaderNodeRGB'); rgb.outputs[0].default_value = (c[0], c[1], c[2], 1.0)
    src = rgb.outputs[0]
    if mottle:
        geo = N.new('ShaderNodeNewGeometry')
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = mscale; nz.inputs['Detail'].default_value = 4.0
        nt.links.new(geo.outputs['Position'], nz.inputs['Vector'])
        mr = N.new('ShaderNodeMapRange'); mr.inputs[3].default_value = 1.0 - mottle; mr.inputs[4].default_value = 1.0 + mottle
        nt.links.new(nz.outputs['Fac'], mr.inputs[0])
        mu = N.new('ShaderNodeVectorMath'); mu.operation = 'SCALE'
        nt.links.new(rgb.outputs[0], mu.inputs[0]); nt.links.new(mr.outputs[0], mu.inputs['Scale'])
        src = mu.outputs[0]
    hz = N.new('ShaderNodeGroup'); hz.node_tree = A.haze_group(); hz.inputs['Scale'].default_value = haze_scale
    nt.links.new(src, hz.inputs['Color'])
    nt.links.new(hz.outputs['Color'], em.inputs['Color'])
    o = N.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], o.inputs['Surface'])
    return m


def plane(name, z, size, mat, centre=(0.0, 0.0)):
    s = size / 2
    V = [(centre[0] - s, centre[1] - s, z), (centre[0] + s, centre[1] - s, z), (centre[0] + s, centre[1] + s, z),
         (centre[0] - s, centre[1] + s, z)]
    return D.mesh(name, np.array(V), [[0, 1, 2, 3]], mat=mat)


def render(path, label=None, times=None):
    sc = bpy.context.scene
    sc.render.filepath = path
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t0
    print('RENDER %s %.1f s' % (os.path.basename(path), dt), flush=True)
    if times is not None:
        tj = os.path.join(RENDERS, 'times.json')
        d = json.load(open(tj)) if os.path.exists(tj) else {}
        d[label or os.path.basename(path)] = dict(seconds=round(dt, 2), pct=sc.render.resolution_percentage,
                                                   spp=sc.cycles.samples, when=time.strftime('%m-%d %H:%M'))
        json.dump(d, open(tj, 'w'), indent=1)
    return dt


def save_blend(path):
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)


def sky_streaks(k=0.55, band=(3.0, 38.0), low='#F2B4A2', high='#B48EB8'):
    """v2 painted sky: thin stratus streaks across the dusk band (every concept sky carries them; ours was a bare
    gradient). Blender noise on the view direction stretched 12x in height (long horizontal streaks), thresholded into
    soft strands, faded in from 3 deg and out by 38 deg, coloured peach near the horizon to mauve higher up."""
    w = bpy.context.scene.world
    nt = w.node_tree; N = nt.nodes; L = nt.links.new
    bg = [n for n in N if n.type == 'BACKGROUND'][0]
    src = bg.inputs['Color'].links[0].from_socket
    tc = N.new('ShaderNodeTexCoord')
    nm = N.new('ShaderNodeVectorMath'); nm.operation = 'NORMALIZE'; L(tc.outputs['Generated'], nm.inputs[0])
    sc_ = N.new('ShaderNodeVectorMath'); sc_.operation = 'MULTIPLY'; sc_.inputs[1].default_value = (1.6, 1.6, 19.0)
    L(nm.outputs[0], sc_.inputs[0])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 4.0
    nz.inputs['Roughness'].default_value = 0.55
    L(sc_.outputs[0], nz.inputs['Vector'])
    th = N.new('ShaderNodeMapRange'); th.inputs[1].default_value = 0.52; th.inputs[2].default_value = 0.72
    th.interpolation_type = 'SMOOTHSTEP'; L(nz.outputs['Fac'], th.inputs[0])
    sp = N.new('ShaderNodeSeparateXYZ'); L(nm.outputs[0], sp.inputs[0])
    asn = N.new('ShaderNodeMath'); asn.operation = 'ARCSINE'; L(sp.outputs[2], asn.inputs[0])
    deg = N.new('ShaderNodeMath'); deg.operation = 'MULTIPLY'; deg.inputs[1].default_value = 57.29578; L(asn.outputs[0], deg.inputs[0])
    fin = N.new('ShaderNodeMapRange'); fin.inputs[1].default_value = band[0]; fin.inputs[2].default_value = band[0] + 5.0
    fin.interpolation_type = 'SMOOTHSTEP'; L(deg.outputs[0], fin.inputs[0])
    fout = N.new('ShaderNodeMapRange'); fout.inputs[1].default_value = band[1]; fout.inputs[2].default_value = band[1] - 14.0
    fout.interpolation_type = 'SMOOTHSTEP'; L(deg.outputs[0], fout.inputs[0])
    m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; L(fin.outputs[0], m1.inputs[0]); L(fout.outputs[0], m1.inputs[1])
    m2 = N.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L(m1.outputs[0], m2.inputs[0]); L(th.outputs[0], m2.inputs[1])
    m3 = N.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'; m3.inputs[1].default_value = k; L(m2.outputs[0], m3.inputs[0])
    hc = N.new('ShaderNodeMapRange'); hc.inputs[1].default_value = band[0]; hc.inputs[2].default_value = band[1]
    L(deg.outputs[0], hc.inputs[0])
    cm = N.new('ShaderNodeMix'); cm.data_type = 'RGBA'; L(hc.outputs[0], cm.inputs[0])
    cm.inputs[6].default_value = D.lin(low); cm.inputs[7].default_value = D.lin(high)
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L(m3.outputs[0], mx.inputs[0]); L(src, mx.inputs[6]); L(cm.outputs[2], mx.inputs[7])
    L(mx.outputs[2], bg.inputs['Color'])
