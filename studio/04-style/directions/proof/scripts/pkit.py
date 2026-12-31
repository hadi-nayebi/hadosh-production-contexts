"""Direction A hybrid proof (04-style/directions/proof): the shared kit for the four proof frames.

Read-only use of the direction scripts (dlib, dlayout, dbuild, a_common), the bible (blib, bbake) and the key frames'
people (bpeople3). Everything new for the seven lock conditions lives here:
  scene()        A's scene, no denoiser (condition 6), optional motion blur
  cloud          ONE cloud design, built once and cached as a mesh (condition 3): fewer, larger forms; a pouched,
                 rimmed base (no flat cut); no glow from below; the same mesh, size and place in every shot
  tokens         world-anchored token streaks (condition 4): every token is a short streak, bright head up, moving
                 along a fixed path (a curve per stream) by scene time inside Geometry Nodes, so positions are a
                 function of the world and the clock, never of screen area (nothing boils), and Cycles gets true
                 deformation motion blur
  figure         a person built by bpeople3 (her design fixed there), shaded by a pre-lit lamp shader: C's material
                 values (diffuse albedo, cloth sheen) lit by motivated lamps evaluated in the shader (lambert with wrap
                 and inverse-square falloff), a rim from the set's light, contact AO; emission output (no light noise)
  checks         type (em, title-safe, contrast against the glyph ring, halo) and stream crossings in screen space
Every placement comes from a stated rule or the fixed hash; nothing calls a random generator.
"""
import math
import os
import sys
import json
import time
import numpy as np
import bpy
from mathutils import Matrix, Vector

STUDIO = '/home/claude/q4/wt/studio'
DIRS = STUDIO + '/04-style/directions'
PROOF = DIRS + '/proof'
BAKE = PROOF + '/bake'
for p in (DIRS + '/scripts', STUDIO + '/04-style/bible/scripts', STUDIO + '/05-keyframes/scripts', STUDIO + '/04-style/scripts'):
    if p not in sys.path:
        sys.path.insert(0, p)
import dlib as D          # noqa: E402
import dlayout as L       # noqa: E402
import dbuild as B        # noqa: E402
import a_common as A      # noqa: E402
import sflib              # noqa: E402
from sflib import new_material  # noqa: E402
G = L.G
os.makedirs(BAKE, exist_ok=True)
os.makedirs(PROOF + '/renders', exist_ok=True)

FPS = 30
FILM_OFFSET = 1.600       # film clock = WAV + 1.600 s


def scene(name, spp=24, glossy=1, transparent=12, blur=False, pct=100):
    sc = D.scene(name, samples=spp, diffuse=0, glossy=glossy, transparent=transparent)
    sc.cycles.use_denoising = False                     # condition 6: no denoiser (no flicker by construction)
    sc.cycles.use_animated_seed = False
    sc.render.resolution_percentage = pct
    sc.render.fps = FPS
    sc.render.use_motion_blur = blur
    sc.render.motion_blur_shutter = 0.5                 # 180 degrees
    try:
        sc.cycles.motion_blur_position = 'CENTER'
    except Exception:
        pass
    if os.environ.get('PTEST') and os.environ.get('PBORDER'):
        # v4: a test crop (x0,y0,x1,y1 in 1080p pixels) for test renders only (they go to /tmp/pf)
        x0, y0, x1, y1 = [float(v) for v in os.environ['PBORDER'].split(',')]
        sc.render.use_border = True; sc.render.use_crop_to_border = True
        sc.render.border_min_x, sc.render.border_max_x = x0 / 1920.0, x1 / 1920.0
        sc.render.border_min_y, sc.render.border_max_y = 1 - y1 / 1080.0, 1 - y0 / 1080.0
    return sc


# ======================================================================== the one cloud (condition 3)
CC = (-3150.0, 900.0)       # its place over the city, 3.3 km up the river from her block (locked)
CBASE = 420.0               # condensation level (locked)
CS = 0.95                   # scale (locked): about 1.75 km across
SQUASH = 0.12               # everything under the condensation level is flattened to this: rounded pouches, not a cut


def cloud_heads():
    """the design as stated spheres (x y z r level). Body: dlayout's 14 stated masses. Foot: 9 broad pouches of
    stated sizes (240-400 m) at stated places in the footprint ellipse, each hanging a stated depth, so the underside
    is a few large rounded pouches with darker hearts and lit rims (dlayout's foot was ~150 equal 250 m spheres:
    the flat glittering plate). One generation of children only, on the body's upper caps, sizes varied 0.34-0.60 of
    the parent by the hash, and none under 70 m: fewer, larger forms."""
    s = CS
    cx, cy = CC
    M = [(-80, 0, 300, 380), (380, 100, 250, 300), (-520, -40, 235, 290), (150, -320, 220, 260), (-200, 330, 220, 260),
         (650, -150, 185, 220), (-780, 200, 170, 200), (820, 220, 150, 180), (-950, -120, 140, 165),
         (-150, 40, 560, 300), (260, -40, 480, 250), (-480, 100, 450, 230), (-60, -60, 770, 220), (130, 120, 690, 180)]
    out = [(cx + a * s, cy + b * s, CBASE + z * s * 0.9 - r * s * 0.15, r * s, 0) for (a, b, z, r) in M]
    # the foot: (along, across, radius, hang below the condensation level before the squash)
    P = [(-640, -40, 330, 40), (-250, 150, 380, 70), (130, -110, 400, 30), (500, 90, 350, 85), (800, -60, 270, 20),
         (-880, 160, 240, 55), (-120, -330, 300, 25), (330, 330, 290, 60), (-470, -290, 260, 10)]
    for (a, b, r, hang) in P:
        out.append((cx + a * s, cy + b * s, CBASE + r * s * 0.07, r * s * 0.7, 0))      # mostly under the level: a pouch, not a balloon
    hang_of = {len(M) + i: P[i][3] for i in range(len(P))}
    ga = math.pi * (3 - math.sqrt(5))
    kids = []
    for pi_, (px, py, pz, pr, lv) in enumerate(out[:len(M)]):
        if pz < CBASE + 120 * s:
            continue
        nk = 9 if pz > CBASE + 330 * s else 7          # the crown carries more heads than the flanks
        for k in range(nk):
            t = (k + 0.5) / nk
            pol = math.acos(1 - t * (1 - math.cos(math.radians(118))))
            az = k * ga + pi_ * 1.7 + 1
            rr = pr * (0.30 + 0.24 * L.h(pi_, k, 5.5))
            d = pr * 0.90
            z = pz + d * math.cos(pol)
            if rr < 70 * s or z - rr < CBASE + 40:
                continue
            kids.append((px + d * math.sin(pol) * math.cos(az), py + d * math.sin(pol) * math.sin(az), z, rr, 1))
    # a sparse third tier on the sunlit crown only: three heads on each large child, 0.40-0.55 of it
    g2 = []
    for ki, (px, py, pz, pr, lv) in enumerate(kids):
        if pr < 80 * s or pz < CBASE + 260 * s:
            continue
        for k in range(4):
            t = (k + 0.5) / 4
            pol = math.acos(1 - t * (1 - math.cos(math.radians(78))))
            az = k * ga + ki * 2.3
            rr = pr * (0.36 + 0.16 * L.h(ki, k, 7.7))
            d = pr * 0.88
            g2.append((px + d * math.sin(pol) * math.cos(az), py + d * math.sin(pol) * math.sin(az), pz + d * math.cos(pol), rr, 2))
    kids += g2
    H = np.array(out + kids, float)
    return H, hang_of


def sdf_union_smooth(name, S, voxel, mean_width=2, mean_iter=3):
    """spheres -> one closed mesh through an OpenVDB SDF union, then the level set's mean filter (rounds the creases
    where spheres meet into merged lobes); applied"""
    S = np.asarray(S, float)
    me = bpy.data.meshes.new(name + '_src')
    me.from_pydata([tuple(p) for p in S[:, :3]], [], [])
    a = me.attributes.new('r', 'FLOAT', 'POINT'); a.data.foreach_set('value', S[:, 3].astype(np.float32))
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ng = bpy.data.node_groups.new('sdfs_' + name, 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; Lk = ng.links.new
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    na = N.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs['Name'].default_value = 'r'
    mp = N.new('GeometryNodeMeshToPoints'); Lk(gi.outputs[0], mp.inputs['Mesh']); Lk(na.outputs[0], mp.inputs['Radius'])
    sd = N.new('GeometryNodePointsToSDFGrid'); sd.inputs['Voxel Size'].default_value = voxel
    Lk(mp.outputs[0], sd.inputs['Points'])
    na2 = N.new('GeometryNodeInputNamedAttribute'); na2.data_type = 'FLOAT'; na2.inputs['Name'].default_value = 'r'
    Lk(na2.outputs[0], sd.inputs['Radius'])
    g = sd.outputs[0]
    if mean_iter:
        # re-voxelize the union's surface with a wide narrow band, so the mean filter has valid distances to work on
        g2m = N.new('GeometryNodeGridToMesh'); g2m.inputs['Threshold'].default_value = 0.0; Lk(g, g2m.inputs['Grid'])
        m2s = N.new('GeometryNodeMeshToSDFGrid'); m2s.inputs['Voxel Size'].default_value = voxel
        m2s.inputs['Band Width'].default_value = 2 * mean_width * mean_iter + 3
        Lk(g2m.outputs[0], m2s.inputs['Mesh']); g = m2s.outputs[0]
        mn = N.new('GeometryNodeSDFGridMean'); mn.inputs['Width'].default_value = mean_width; mn.inputs['Iterations'].default_value = mean_iter
        Lk(g, mn.inputs['Grid']); g = mn.outputs[0]
    gm = N.new('GeometryNodeGridToMesh'); gm.inputs['Threshold'].default_value = 0.0
    Lk(g, gm.inputs['Grid']); Lk(gm.outputs[0], go.inputs[0])
    mod = ob.modifiers.new('sdf', 'NODES'); mod.node_group = ng
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m2 = bpy.data.meshes.new_from_object(ev)
    ob.modifiers.clear(); old = ob.data; ob.data = m2; bpy.data.meshes.remove(old); bpy.data.node_groups.remove(ng)
    m2.materials.clear()
    import bmesh
    bm = bmesh.new(); bm.from_mesh(m2)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)      # the filtered level set comes back with mixed winding
    bm.to_mesh(m2); bm.free()
    m2.shade_smooth()
    return ob


def cloud_mesh_arrays(voxel=11.0):
    """V (n,3), T (m,3) of the one cloud, cached in bake/cloud_v2.npz (built once; every shot loads the same mesh)"""
    p = f'{BAKE}/cloud_v2.npz'
    if os.path.exists(p):
        z = np.load(p)
        return z['V'], z['T'], z['H']
    H, hang_of = cloud_heads()
    ob = sdf_union_smooth('cloud_build', H[:, :4], voxel, mean_width=int(os.environ.get('CMW', '1')), mean_iter=int(os.environ.get('CMEAN', '2')))
    V, T, _ = D.mesh_arrays(ob)
    V = V.astype(np.float64)
    # the pouches: each foot sphere hangs by its stated depth (a smooth bump field under the condensation level)
    # the base: a C1 squash under the condensation level (slope 1 at the level, SQUASH far under it; no crease),
    # then each pouch lowered by its stated hang where it already hangs (round pouches of different depths)
    hang = np.zeros(len(V))
    for i, hd in hang_of.items():
        x, y, z, r, _ = H[i]
        dd = np.hypot(V[:, 0] - x, V[:, 1] - y) / r
        hang += hd * CS * np.exp(-2.2 * dd * dd)
    d = np.minimum(V[:, 2] - CBASE, 0.0)
    Bk = 25.0
    V[:, 2] = np.where(d < 0, CBASE + SQUASH * d - (1 - SQUASH) * Bk * (1 - np.exp(d / Bk)), V[:, 2])
    depth = np.clip((CBASE - V[:, 2]) / 50.0, 0, 1)
    V[:, 2] -= hang * depth * 0.30
    bpy.data.objects.remove(ob)
    np.savez_compressed(p, V=V.astype(np.float32), T=T.astype(np.int32), H=H.astype(np.float32))
    return V.astype(np.float32), T.astype(np.int32), H.astype(np.float32)


def cloud_object(mat, name='cloud', offset=(0.0, 0.0, 0.0)):
    V, T, H = cloud_mesh_arrays()
    ob = D.mesh(name, V + np.asarray(offset, np.float32), T, mat=mat, smooth=True)
    return ob, H


def cloud_dusk_colours(ob, H):
    """A's sunset cumulus light, with the honey glow from within removed (condition 3: no orange underglow) and the
    underside a cool value from a darker heart to a lighter, lifted rim (the pouches read by their rims)"""
    V, _, Nn = D.mesh_arrays(ob)
    col = A.cloud_light(V, Nn, H, CBASE, glow_pools=())
    # rim light on the pouches: where a pouch turns from its underside up into its flank it catches the sky (a lit
    # rim round each darker heart); keyed on the normal only, so it follows every pouch's own outline
    nz = -Nn[:, 2]
    turn = np.clip((nz - 0.2) / 0.35, 0, 1) * np.clip((0.92 - nz) / 0.25, 0, 1)
    col = col + D.lin3('#A08EBA')[None] * (turn * 0.30 * np.clip((CBASE - 5 - V[:, 2]) / 25.0, 0, 1))[:, None]
    # painterly value break-up in world space (about 160 m and 60 m dabs, +-7 %): no plastic, fixed to the cloud
    vn = 0.65 * L.value_noise(V[:, 0] + 0.7 * V[:, 2], V[:, 1] - 0.4 * V[:, 2], 160.0, 3.0) + 0.35 * L.value_noise(V[:, 0] - V[:, 2], V[:, 1] + V[:, 2], 60.0, 4.0)
    col = col * (1.0 + 0.14 * (vn - 0.5))[:, None]
    # more value design than A's (its cloud read as one pink-lavender mass at 3 km): spread the values about their
    # mean luminance, the sunlit side warmer, the shade side cooler
    lum = (col * np.array([0.2126, 0.7152, 0.0722])).sum(1, keepdims=True)
    m = float(np.median(lum))
    lum2 = np.clip(m + (lum - m) * 1.35, 0.02, None)
    col = col * (lum2 / np.maximum(lum, 1e-4))                 # value only: the hues stay A's
    S = A.sun_vec()
    sun = np.clip(Nn @ S, 0, 1)[:, None]
    col = col * (1 - 0.20 * sun) + D.lin3('#FFC58E')[None] * 0.28 * sun ** 1.5
    col = col + (D.lin3('#6A6898') - col) * (0.15 * np.clip(-(Nn @ S), 0, 1) * (1 - np.clip(-Nn[:, 2], 0, 1)))[:, None]
    D.set_pattr(ob, 'col', col.astype(np.float32))
    return col


# ======================================================================== tokens (condition 4)
def feather_cloud(objs, sigma_px, index=7, bg_r=36.0):
    """proof v4 (review-proof-v3 item 5: "a soft 10-20 px edge"): the one cloud's silhouette feathered in the compositor,
    so the edge width is set in pixels whatever the cloud's size or the camera. The cloud's object-index mask is blurred
    (Gaussian, sigma_px) and remapped (0 up to the outline, 1 about 1.3 sigma inside); inside that band the
    frame is mixed toward an estimate of what lies behind the cloud there: the frame with the cloud masked out, blurred
    over bg_r px and renormalised by the blurred mask (normalised convolution: the sky and sea round the cloud carried
    in under its edge). One render, one view layer; before the bloom. The edge's 10-90 % ramp lies wholly inside the
    outline (no halo outside it). Tried and dropped: transparency by facing (3-5 px on KF02's 600 px cloud), a pushed-out
    shell (rings, a ghost skin), a second view layer without the cloud (doubled the render time: the scene syncs twice)."""
    sc = bpy.context.scene
    for o in objs:
        o.pass_index = index
    main = sc.view_layers[0]
    main.use_pass_object_index = True
    ng = sc.compositing_node_group
    N_ = ng.nodes; Lk = ng.links.new
    k_ = sc.render.resolution_percentage / 100.0
    rl = [n for n in N_ if n.type == 'R_LAYERS'][0]
    gl = [n for n in N_ if n.type == 'GLARE']
    idm = N_.new('CompositorNodeIDMask')
    idm.inputs['Index'].default_value = index; idm.inputs['Anti-Alias'].default_value = True
    Lk(rl.outputs['Object Index'], idm.inputs[0])

    def blur(sock, r):
        bl = N_.new('CompositorNodeBlur')
        bl.inputs['Size'].default_value = (r * k_, r * k_)
        bl.inputs['Type'].default_value = 'Gaussian'
        Lk(sock, bl.inputs[0])
        return bl.outputs[0]

    def math(op, a_, b_=None, clamp=False):
        n_ = N_.new('ShaderNodeMath'); n_.operation = op; n_.use_clamp = clamp
        for i_, v_ in enumerate((a_, b_)):
            if v_ is None:
                continue
            if isinstance(v_, (int, float)):
                n_.inputs[i_].default_value = float(v_)
            else:
                Lk(v_, n_.inputs[i_])
        return n_.outputs[0]

    def mixc(fac, a_, b_, blend='MIX'):
        n_ = N_.new('ShaderNodeMix'); n_.data_type = 'RGBA'; n_.blend_type = blend
        if isinstance(fac, (int, float)):
            n_.inputs['Factor'].default_value = float(fac)
        else:
            Lk(fac, n_.inputs['Factor'])
        Lk(a_, n_.inputs[6]); Lk(b_, n_.inputs[7])
        return n_.outputs[2]
    inv = math('SUBTRACT', 1.0, idm.outputs[0])
    # Blender 5.3's Gaussian blur: Size is the kernel radius in pixels (sigma about a third of it)
    prem = mixc(1.0, rl.outputs['Image'], math('ADD', inv, 0.0), 'MULTIPLY')
    num = blur(prem, bg_r)
    den = math('MAXIMUM', blur(inv, bg_r), 1e-3)
    bgest = mixc(1.0, num, den, 'DIVIDE')
    # B = the blurred mask; the band's weight reaches 1 a little outside the outline (3 B, clamped) so the outline's own
    # anti-aliased pixels (the body's light edge) go wholly to the estimate (no thin light contour), and the body
    # returns between B 0.5 and 0.9 (the ramp lies inside the outline)
    Bm = blur(idm.outputs[0], 3.0 * sigma_px)
    mul = math('MULTIPLY', Bm, 3.0, clamp=True)
    rampn = N_.new('ShaderNodeMath'); rampn.operation = 'MULTIPLY_ADD'; rampn.use_clamp = True
    Lk(Bm, rampn.inputs[0]); rampn.inputs[1].default_value = 2.5; rampn.inputs[2].default_value = -1.25
    f_ = math('SUBTRACT', 1.0, math('MULTIPLY', math('SUBTRACT', 1.0, rampn.outputs[0]), mul), clamp=True)
    out = mixc(f_, bgest, rl.outputs['Image'])
    if gl:
        Lk(out, gl[0].inputs['Image'])
    else:
        go = [n for n in N_ if n.type == 'GROUP_OUTPUT'][0]
        Lk(out, go.inputs[0])
    return ng


def gn_tokens_group(name='tokens_gn'):
    """Geometry Nodes: seed points (attributes cid, phase, spd, spx, lpx, br) are moved along their stream's curve by
    scene time (Sample Curve, by length), sized in pixels from the camera's distance (screen-steady size, world-steady
    place), and each becomes a streak instance aligned head-first to the path's tangent; realized, so the token mesh
    keeps one topology every frame (Cycles' deformation blur works). 'w' (the path envelope: fade in at the source,
    fade out before the cloud's base) rides to the shader."""
    ng = bpy.data.node_groups.get(name)
    if ng:
        return ng
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    I = ng.interface
    I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    for nm, st in (('Paths', 'NodeSocketObject'), ('Streak', 'NodeSocketObject'), ('Camera', 'NodeSocketObject'),
                   ('Material', 'NodeSocketMaterial')):
        I.new_socket(nm, in_out='INPUT', socket_type=st)
    s = I.new_socket('fpx', in_out='INPUT', socket_type='NodeSocketFloat'); s.default_value = 1280.0
    s = I.new_socket('fade0', in_out='INPUT', socket_type='NodeSocketFloat'); s.default_value = 0.70
    s = I.new_socket('fade1', in_out='INPUT', socket_type='NodeSocketFloat'); s.default_value = 0.90
    s = I.new_socket('t0', in_out='INPUT', socket_type='NodeSocketFloat'); s.default_value = 0.0
    s = I.new_socket('zf0', in_out='INPUT', socket_type='NodeSocketFloat'); s.default_value = 1.0e6
    s = I.new_socket('zf1', in_out='INPUT', socket_type='NodeSocketFloat'); s.default_value = 1.1e6
    # proof v4 (one token language): the fade-in length at the source (share of the token's time) and a size ramp over
    # the first share of the path (gin), so a token is born small and faint at a mouth or a screen and grows into the
    # crowd's streak; KF02's defaults (0.03, instant) are unchanged
    s = I.new_socket('fin', in_out='INPUT', socket_type='NodeSocketFloat'); s.default_value = 0.03
    s = I.new_socket('gin', in_out='INPUT', socket_type='NodeSocketFloat'); s.default_value = 0.0001
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; Lk = ng.links.new
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')

    def attr(nm, typ='FLOAT'):
        n = N.new('GeometryNodeInputNamedAttribute'); n.data_type = typ; n.inputs['Name'].default_value = nm
        return n.outputs['Attribute']

    def m(op, a, b=None, c=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                Lk(v, n.inputs[i])
        return n.outputs[0]
    po = N.new('GeometryNodeObjectInfo'); po.transform_space = 'ORIGINAL'; Lk(gi.outputs['Paths'], po.inputs['Object'])
    so = N.new('GeometryNodeObjectInfo'); so.transform_space = 'ORIGINAL'; Lk(gi.outputs['Streak'], so.inputs['Object'])
    co = N.new('GeometryNodeObjectInfo'); co.transform_space = 'ORIGINAL'; Lk(gi.outputs['Camera'], co.inputs['Object'])
    st = N.new('GeometryNodeInputSceneTime')
    tsec = m('ADD', st.outputs['Seconds'], gi.outputs['t0'])
    f0 = m('FRACT', m('ADD', attr('phase'), m('MULTIPLY', tsec, attr('spd'))))
    # v2: a per-token ease along the path (f = f0 ** warp): a stream that starts near the camera and runs 3 km out to
    # the cloud covers most of its screen length in its first few per cent; warp > 1 spends more of the token train
    # (and slower travel) there, so the train reads on screen as an evenly spaced, rising stream
    f = m('POWER', f0, attr('warp'))
    sc_ = N.new('GeometryNodeSampleCurve'); sc_.mode = 'FACTOR'; sc_.use_all_curves = False
    Lk(po.outputs['Geometry'], sc_.inputs['Curves'])
    Lk(f, sc_.inputs['Factor'])
    cid = N.new('FunctionNodeFloatToInt'); cid.rounding_mode = 'ROUND'; Lk(attr('cid'), cid.inputs[0])
    Lk(cid.outputs[0], sc_.inputs['Curve Index'])
    sp = N.new('GeometryNodeSetPosition')
    Lk(gi.outputs['Geometry'], sp.inputs['Geometry']); Lk(sc_.outputs['Position'], sp.inputs['Position'])
    # envelope: in over the first 6 % of the path, out between fade0 and fade1 (before the base)
    e_in = N.new('ShaderNodeMapRange'); e_in.interpolation_type = 'SMOOTHSTEP'
    Lk(f0, e_in.inputs['Value'])                       # in over the first 3 % of the token's time (not of the warped path)
    # proof v3: v2 left these two settings inside the comment above, so every token faded in over its WHOLE trip and was
    # near-invisible at its source (the review's "sources invisible"); a token is now full a moment after it leaves
    e_in.inputs['From Min'].default_value = 0.0; Lk(gi.outputs['fin'], e_in.inputs['From Max'])
    e_out = N.new('ShaderNodeMapRange'); e_out.interpolation_type = 'SMOOTHSTEP'
    Lk(f, e_out.inputs['Value']); Lk(gi.outputs['fade0'], e_out.inputs['From Min']); Lk(gi.outputs['fade1'], e_out.inputs['From Max'])
    e_out.inputs['To Min'].default_value = 1.0; e_out.inputs['To Max'].default_value = 0.0
    # and out by height: every token is gone before it reaches the cloud's base (no lit ring under the cloud)
    sxz = N.new('ShaderNodeSeparateXYZ'); Lk(sc_.outputs['Position'], sxz.inputs[0])
    e_z = N.new('ShaderNodeMapRange'); e_z.interpolation_type = 'SMOOTHSTEP'
    Lk(sxz.outputs['Z'], e_z.inputs['Value']); Lk(gi.outputs['zf0'], e_z.inputs['From Min']); Lk(gi.outputs['zf1'], e_z.inputs['From Max'])
    e_z.inputs['To Min'].default_value = 1.0; e_z.inputs['To Max'].default_value = 0.0
    w = m('MULTIPLY', m('MULTIPLY', m('MULTIPLY', e_in.outputs['Result'], e_out.outputs['Result']), e_z.outputs['Result']), attr('br'))
    sw = N.new('GeometryNodeStoreNamedAttribute'); sw.data_type = 'FLOAT'; sw.domain = 'POINT'; sw.inputs['Name'].default_value = 'w'
    Lk(sp.outputs['Geometry'], sw.inputs['Geometry']); Lk(w, sw.inputs['Value'])
    # size in metres from the pixel size at this distance
    pos = N.new('GeometryNodeInputPosition')
    dv = N.new('ShaderNodeVectorMath'); dv.operation = 'DISTANCE'; Lk(pos.outputs[0], dv.inputs[0]); Lk(co.outputs['Location'], dv.inputs[1])
    grow = N.new('ShaderNodeMapRange'); grow.clamp = True
    Lk(f, grow.inputs['Value']); grow.inputs['From Min'].default_value = 0.0; Lk(gi.outputs['gin'], grow.inputs['From Max'])
    grow.inputs['To Min'].default_value = 0.30; grow.inputs['To Max'].default_value = 1.0
    k = m('MULTIPLY', m('DIVIDE', dv.outputs['Value'], gi.outputs['fpx']), grow.outputs['Result'])
    sxy = m('MULTIPLY', k, attr('spx'))
    sz = m('MULTIPLY', k, attr('lpx'))
    cmb = N.new('ShaderNodeCombineXYZ'); Lk(sxy, cmb.inputs[0]); Lk(sxy, cmb.inputs[1]); Lk(sz, cmb.inputs[2])
    al = N.new('FunctionNodeAlignRotationToVector'); al.axis = 'Z'; Lk(sc_.outputs['Tangent'], al.inputs['Vector'])
    ip = N.new('GeometryNodeInstanceOnPoints')
    Lk(sw.outputs['Geometry'], ip.inputs['Points']); Lk(so.outputs['Geometry'], ip.inputs['Instance'])
    Lk(al.outputs[0], ip.inputs['Rotation']); Lk(cmb.outputs[0], ip.inputs['Scale'])
    ri = N.new('GeometryNodeRealizeInstances'); Lk(ip.outputs[0], ri.inputs[0])
    sm = N.new('GeometryNodeSetMaterial'); Lk(ri.outputs[0], sm.inputs['Geometry']); Lk(gi.outputs['Material'], sm.inputs['Material'])
    Lk(sm.outputs[0], go.inputs[0])
    return ng


def streak_object(name='streak_unit'):
    """the unit streak: head at the origin (radius 1), tail at z = -1 (radius 0.3); attribute s = 1 at the head, 0 at
    the tail. Hidden from render; the token instances copy it."""
    if name in bpy.data.objects:
        return bpy.data.objects[name]
    rings = [(0.18, 0.0, 1.0), (0.0, 0.85, 1.0), (-0.12, 1.0, 0.97), (-0.45, 0.72, 0.6), (-1.0, 0.3, 0.0)]
    seg = 8
    V, F, S = [], [], []
    for (z, r, s) in rings:
        for k in range(seg):
            a = 2 * math.pi * k / seg
            V.append((r * math.cos(a), r * math.sin(a), z)); S.append(s)
    for i in range(len(rings) - 1):
        for k in range(seg):
            k2 = (k + 1) % seg
            F.append([i * seg + k, i * seg + k2, (i + 1) * seg + k2, (i + 1) * seg + k])
    F.append([(len(rings) - 1) * seg + k for k in range(seg)][::-1])
    ob = D.mesh(name, np.array(V), F, pattrs={'s': np.array(S)}, smooth=True)
    ob.hide_render = True
    ob.hide_viewport = True
    return ob


def mat_token(name, col, strength=4.0, haze_scale=5.0):
    """the token's light: honey emission, brightest at the head (s), scaled by the path envelope (w); the tail fades
    to transparent"""
    m = bpy.data.materials.new(name)
    nt = D.nodes(m); N = nt.nodes; Lk = nt.links.new
    rgb = N.new('ShaderNodeRGB'); rgb.outputs[0].default_value = D.lin(col)
    hz = N.new('ShaderNodeGroup'); hz.node_tree = A.haze_group(); hz.inputs['Scale'].default_value = haze_scale
    Lk(rgb.outputs[0], hz.inputs['Color'])
    a_s = N.new('ShaderNodeAttribute'); a_s.attribute_name = 's'
    a_w = N.new('ShaderNodeAttribute'); a_w.attribute_name = 'w'
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.6; Lk(a_s.outputs['Fac'], pw.inputs[0])
    al = N.new('ShaderNodeMath'); al.operation = 'MULTIPLY_ADD'; al.inputs[1].default_value = 0.85; al.inputs[2].default_value = 0.15
    Lk(pw.outputs[0], al.inputs[0])
    aw = N.new('ShaderNodeMath'); aw.operation = 'MULTIPLY'; aw.use_clamp = True; Lk(al.outputs[0], aw.inputs[0]); Lk(a_w.outputs['Fac'], aw.inputs[1])
    e = N.new('ShaderNodeEmission'); Lk(hz.outputs[0], e.inputs['Color']); e.inputs['Strength'].default_value = strength
    tr = N.new('ShaderNodeBsdfTransparent')
    mx = N.new('ShaderNodeMixShader'); Lk(aw.outputs[0], mx.inputs[0]); Lk(tr.outputs[0], mx.inputs[1]); Lk(e.outputs[0], mx.inputs[2])
    o = N.new('ShaderNodeOutputMaterial'); Lk(mx.outputs[0], o.inputs['Surface'])
    return m


def paths_object(name, paths):
    """a curves object, one POLY spline per stream (the world-fixed tracks the tokens ride)"""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    for P in paths:
        sp = cu.splines.new('POLY'); sp.points.add(len(P) - 1)
        for i, p in enumerate(P):
            sp.points[i].co = (float(p[0]), float(p[1]), float(p[2]), 1.0)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.hide_render = True
    return ob


def token_system(name, paths, per_stream, cam_ob, fpx, mat, spx=2.2, lpx=16.0, spd=None, br=None, fade=(0.70, 0.90), t0=0.0, seed=0.0, zfade=(1.0e6, 1.1e6), warp=None, even=None, fin=0.03, gin=0.0001):
    """tokens on the given world paths: per_stream[i] tokens on path i, evenly phased plus a fixed hash offset.
    spx, lpx: half-width and length in px (scalars or per stream); spd: path fraction per second per stream."""
    po = paths_object(name + '_paths', paths)
    so = streak_object()
    P, CID, PH, SP, SX, LX, BR, WP = [], [], [], [], [], [], [], []
    for i, n in enumerate(per_stream):
        for k in range(n):
            P.append(paths[i][0]); CID.append(i)
            PH.append((k / n) if (even is not None and even[i]) else (((k + L.h(i, k, seed + 3.3) * 0.8) / n) % 1.0))   # v3: even phases on a source that pulses
            SP.append(spd[i] if spd is not None else 0.08)
            SX.append((spx[i] if np.ndim(spx) else spx) * (0.85 + 0.3 * L.h(i, k, seed + 1.1)))
            LX.append((lpx[i] if np.ndim(lpx) else lpx) * (0.8 + 0.4 * L.h(i, k, seed + 2.2)))
            BR.append((br[i] if br is not None else 1.0) * (0.75 + 0.25 * L.h(i, k, seed + 4.4)))
            WP.append(warp[i] if warp is not None else 1.0)
    ob = D.mesh(name, np.array(P), [], pattrs=None)
    for nm, a in (('cid', CID), ('phase', PH), ('spd', SP), ('spx', SX), ('lpx', LX), ('br', BR), ('warp', WP)):
        D.set_pattr(ob, nm, np.array(a, np.float32))
    md = ob.modifiers.new('tokens', 'NODES')
    md.node_group = gn_tokens_group()
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}

    def setin(nm, v):
        try:
            getattr(md.properties.inputs, ids[nm]).value = v          # Blender 5.x
        except AttributeError:
            md[ids[nm]] = v
    for nm, v in (('Paths', po), ('Streak', so), ('Camera', cam_ob), ('Material', mat), ('fpx', float(fpx)),
                  ('fade0', float(fade[0])), ('fade1', float(fade[1])), ('t0', float(t0)), ('zf0', float(zfade[0])), ('zf1', float(zfade[1])),
                  ('fin', float(fin)), ('gin', float(gin))):
        setin(nm, v)
    ob.data.materials.append(mat)
    return ob, po


def bezier_pts(P0, P1, P2, P3, n):
    t = np.linspace(0, 1, n)[:, None]
    return ((1 - t) ** 3) * P0 + 3 * ((1 - t) ** 2) * t * P1 + 3 * (1 - t) * t * t * P2 + t ** 3 * P3


def tube_px(name, pts, cam, px, mat, seg=10, taper=None):
    """a tube whose diameter is px pixels at every point (from the camera geometry); taper (n,) multiplies it"""
    pts = np.asarray(pts, float)
    z = cam.cam(pts)[:, 2]
    r = z * (px / 2.0) / cam.fpx
    if taper is not None:
        r = r * np.asarray(taper)
    ob = B.tube(name, pts, r, mat, seg=seg)
    return ob



def mat_stream(name, col, strength=2.5, alpha=1.0):
    """a stream's thread: emission whose alpha is the attribute 'a' (the path envelope baked per vertex)"""
    m = bpy.data.materials.new(name)
    nt = D.nodes(m); N = nt.nodes; Lk = nt.links.new
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'a'
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.use_clamp = True; mu.inputs[1].default_value = alpha
    Lk(at.outputs['Fac'], mu.inputs[0])
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = D.lin(col); e.inputs['Strength'].default_value = strength
    hz = N.new('ShaderNodeGroup'); hz.node_tree = A.haze_group(); hz.inputs['Scale'].default_value = 5.0
    rgb = N.new('ShaderNodeRGB'); rgb.outputs[0].default_value = D.lin(col); Lk(rgb.outputs[0], hz.inputs['Color']); Lk(hz.outputs[0], e.inputs['Color'])
    tr = N.new('ShaderNodeBsdfTransparent')
    mx = N.new('ShaderNodeMixShader'); Lk(mu.outputs[0], mx.inputs[0]); Lk(tr.outputs[0], mx.inputs[1]); Lk(e.outputs[0], mx.inputs[2])
    o = N.new('ShaderNodeOutputMaterial'); Lk(mx.outputs[0], o.inputs['Surface'])
    return m


def stream_thread(name, P, cam, px0, px1, mat, zfade, fin=0.04, seg=8):
    """a stream's thread along path P: width px0 at the source to px1 at the far end (pixels), alpha 'a' fading in over
    the first fin of the path and out by height (zfade) before the cloud's base"""
    P = np.asarray(P, float)
    t = np.linspace(0, 1, len(P))
    a = np.clip(t / max(fin, 1e-6), 0, 1)
    zf = np.clip((P[:, 2] - zfade[0]) / (zfade[1] - zfade[0]), 0, 1)
    a = a * (1 - zf * zf * (3 - 2 * zf))
    keep = np.where(a > 0.003)[0]
    P, t, a = P[:keep[-1] + 2], t[:keep[-1] + 2], a[:keep[-1] + 2]
    ob = tube_px(name, P, cam, 1.0, mat, seg=seg, taper=px0 + (px1 - px0) * t)
    D.set_pattr(ob, 'a', np.repeat(a, seg).astype(np.float32))
    return ob



def spill(name, plane_y, rect, extent, col, k, fall=0.55, normal_sign=-1.0, res=0.08):
    """warm light leaking from an opening onto the wall round it: an additive (transparent + emission) grid just in
    front of the wall, strength k*exp(-d/fall) by the distance d (m) from the opening's rectangle; pre-lit, no noise"""
    x0, x1, z0, z1 = rect
    X0, X1, Z0, Z1 = extent
    xs = np.arange(X0, X1 + 1e-6, res); zs = np.arange(Z0, Z1 + 1e-6, res)
    V, F_, Wt = [], [], []
    for j, z in enumerate(zs):
        for i, x in enumerate(xs):
            dx = max(x0 - x, 0.0, x - x1); dz = max(z0 - z, 0.0, z - z1)
            V.append((x, plane_y, z)); Wt.append(k * math.exp(-math.hypot(dx, dz) / fall) * (0.0 if (dx == 0 and dz == 0) else 1.0))
    nx = len(xs)
    for j in range(len(zs) - 1):
        for i in range(nx - 1):
            a = j * nx + i
            F_.append([a, a + 1, a + nx + 1, a + nx] if normal_sign < 0 else [a, a + nx, a + nx + 1, a + 1])
    m = bpy.data.materials.new(name + '_m')
    nt = D.nodes(m); N = nt.nodes; Lk = nt.links.new
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'w'
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = D.lin(col); Lk(at.outputs['Fac'], e.inputs['Strength'])
    tr = N.new('ShaderNodeBsdfTransparent')
    ad = N.new('ShaderNodeAddShader'); Lk(tr.outputs[0], ad.inputs[0]); Lk(e.outputs[0], ad.inputs[1])
    o = N.new('ShaderNodeOutputMaterial'); Lk(ad.outputs[0], o.inputs['Surface'])
    ob = D.mesh(name, np.array(V), F_, mat=m, pattrs={'w': np.array(Wt, np.float32)})
    ob.visible_shadow = False
    return ob


# ======================================================================== the figure (condition 1)
def lamp_hex_desat(h, sat):
    """v4.1 (review-proof-v4 item 1): a lamp colour pulled toward the grey of its own luminance (linear light), keeping
    `sat` of its chroma: on skin a cool screen adds brightness and only a slight cool cast, never a blue-grey face"""
    c = np.array(sflib.lin(h)[:3], float)
    l = float(c @ np.array([0.2126, 0.7152, 0.0722]))
    c = l + (c - l) * sat
    c = np.clip(c, 0.0, 1.0)
    s = np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)
    return '#%02X%02X%02X' % tuple(int(round(float(v) * 255)) for v in s)


def mat_lamplit(name, alb_kind, p, lamps, amb=('#5A5070', 0.55), rim=None, ao=0.35, haze=20.0, sheen=0.0, emit_add=None, grain=None):
    """C's material values lit by motivated lamps evaluated in the shader (pre-lit: no light sampling, no noise).
    lamps: [(pos (3,), hex colour, intensity, falloff radius m, wrap)]; amb: (hex, k) the set's soft fill, stronger
    on up-facing parts; rim: (direction toward the rim light (3,), hex, k); ao: contact occlusion strength (Cycles AO,
    0.12 m); sheen: cloth's grazing-angle lift (C's sheen 0.3 on cloth)."""
    import blib
    m, b = new_material(name)
    tc = b.node('ShaderNodeTexCoord')
    co = tc.outputs['Object']
    if alb_kind == 'flat':
        col = b.rgb(p['c'])
    elif alb_kind == 'skin41':
        # v4.1 (review-proof-v4 item 1: "skin dabs read as blemishes"): blib's skin with the dab contrast halved
        # (0.04 -> 0.02) and no fine layer
        col = blib.vary(b, b.rgb(p['c']), blib.brush_field(b, co, scale=p.get('bscale', 10.0), aniso=(1.0, 1.0, 1.4), seed=p.get('seed', 0.0), fine=0.0), p.get('dab', SKIN_DAB))
    else:
        col, height, bf = blib.ALB[alb_kind](b, co, p)
    if grain:
        # proof v3: a value-only painted tooth and dabs (amp_fine, scale_fine, amp_mid, scale_mid) in object space, for
        # painted wood and props that are not baked (the same band as the plaster's skin layer)
        af, sf, am, sm = grain
        gf = b.sub(b.noise(co, sf, detail=3.0, rough=0.55), 0.5)
        gm = b.sub(b.noise(b.vmath('MULTIPLY', co, b.vec((1.0, 1.0, 0.35))), sm, detail=1.5, rough=0.45), 0.5)
        col = b.cscale(col, b.add(1.0, b.add(b.mul(gf, 2 * af), b.mul(gm, 2 * am))))
    geo = b.geo()
    Nn = geo.outputs['Normal']
    P = geo.outputs['Position']
    up = b.clamp01(b.add(0.6, b.mul(0.4, b.sep(Nn)[2])))
    acc = b.cscale(b.cmul(col, b.rgb(amb[0])), b.mul(amb[1], up))
    for li, (lp, lc, k, r, wrap) in enumerate(lamps):
        Lv = b.vmath('SUBTRACT', b.vec(tuple(float(v) for v in lp)), P)
        d = b.vmath('LENGTH', Lv)
        Ln = b.vmath('NORMALIZE', Lv)
        ndl = b.dot(Nn, Ln)
        wr = b.clamp01(b.math('DIVIDE', b.add(ndl, wrap), 1.0 + wrap))
        q = b.math('DIVIDE', d, r)
        fall = b.math('DIVIDE', k, b.add(1.0, b.mul(q, q)))
        # v2 (G4): the lamp's cast shadow, ray-cast per vertex at build time (person_shadows: attribute 'ss<i>', the
        # occluded share of a soft lamp); a part without the attribute reads 0 (no shadow)
        ssa = b.attr(f'ss{li}', 'GEOMETRY').outputs['Fac']
        vis = b.sub(1.0, b.mul(ssa, 0.85))
        acc = b.cadd(acc, b.cscale(b.cmul(col, b.rgb(lc)), b.mul(b.mul(wr, fall), vis)))
    I = geo.outputs['Incoming']
    facing = b.math('ABSOLUTE', b.dot(Nn, I))
    if sheen:
        acc = b.cadd(acc, b.cscale(b.cmul(col, b.rgb(amb[0])), b.mul(sheen, b.smooth(0.3, 1.0, b.sub(1.0, facing)))))
    if rim:
        rd, rc, rk = rim
        rdv = b.vmath('NORMALIZE', b.vec(tuple(float(v) for v in rd)))
        rr = b.mul(b.smooth(0.45, 0.95, b.sub(1.0, facing)), b.clamp01(b.dot(Nn, rdv)))
        acc = b.cadd(acc, b.cscale(b.rgb(rc), b.mul(rr, rk)))
    if ao:
        aon = b.node('ShaderNodeAmbientOcclusion'); aon.samples = 6
        b._set(aon.inputs['Distance'], 0.12)
        occ = b.mul(b.sub(1.0, aon.outputs['AO']), ao)
        acc = b.cscale(acc, b.sub(1.0, occ))
    if emit_add is not None:
        acc = b.cadd(acc, b.rgb(emit_add))
    hz = b.node('ShaderNodeGroup'); hz.node_tree = A.haze_group(); hz.inputs['Scale'].default_value = haze
    b.nt.links.new(acc, hz.inputs['Color'])
    b.out_emission(hz.outputs[0])
    return m


SKIN_PARTS = ('skin', 'nose', 'cheek')
SKIN_LAMP_SAT = float(os.environ.get('PSKINSAT', '0.5'))
SKIN_DAB = float(os.environ.get('PSKINDAB', '0.015'))  # v4.1: the skin's dab contrast (blib 0.04)
SKIN_AO = float(os.environ.get('PSKINAO', '0.22'))    # v4.1: contact AO on skin 0.35 -> 0.22 (dark smudges round brows and nose)
SKIN_SS_SMOOTH = int(os.environ.get('PSKINSM', '10'))
SKIN_SS_SAMPLES = int(os.environ.get('PSKINSS', '16'))


def person_lit(key, pose, expr, origin, yaw, lamps, amb=('#5A5070', 0.55), rim=None, tag=None, haze=20.0, screen_col=None, part_rim=None):
    """a bpeople3 figure (geometry and design unchanged, incl. her fixed bob) re-shaded with mat_lamplit per part.
    The catch-lights and the prop's screen stay emissive."""
    import blib
    import pfigure as BP3                               # proof v3: the proof's own copy of bpeople3
    spec = BP3.CAST[key]
    objs = BP3.person(key, pose=pose, expr=expr, origin=origin, yaw_deg=yaw, mode='emit', look=blib.LOOK_DUSK, tag=tag)
    # proof v3: the hair's sheen band sits 7.5 cm under the top of the hair as built (seated or standing; v2 placed it
    # at 0.955 H over the feet, above a seated head, so her hair showed no sheen)
    bpy.context.view_layer.update()
    _hz = [(o.matrix_world @ v.co).z for o in objs if o.type == 'MESH' and o.name.endswith('_hair') for v in o.data.vertices]
    hair_top = max(_hz) if _hz else origin[2] + spec['H']
    skin = sflib.mix_hex(spec['skin'], '#E49A7C', 0.16)     # proof v3: a warmer skin albedo (v2's face read grey-white under the screen)
    parts = dict(
        skin=('skin41', dict(c=skin, space='OBJECT', bscale=10.0), 0.0),
        nose=('skin41', dict(c=skin, space='OBJECT', bscale=10.0), 0.0),
        hair=('hair2', dict(c=spec['hair'], space='OBJECT', sheen_z=hair_top - 0.075, sheen_w=spec['H'] * 0.016,
                            sheen_c=BP3.blib_lighter(spec['hair']), lock_scale=6.0), 0.15),
        top=('cloth2', dict(c=spec['top'], space='OBJECT', fold_scale=2.4, fold=0.05), 0.3),
        rib=('cloth2', dict(c=BP3.blib_darker(spec['top'], 0.88), space='OBJECT'), 0.3),
        bottom=('cloth2', dict(c=spec['bottom'], space='OBJECT', fold_scale=2.0, fold=0.05), 0.3),
        shoe=('flat', dict(c=spec['shoe']), 0.0),
        brow=('flat', dict(c=BP3.blib_darker(spec['hair'])), 0.0),
        mouth=('flat', dict(c='#8A4A44'), 0.0),
        inner=('flat', dict(c='#4A2624'), 0.0),
        cheek=('flat', dict(c=sflib.mix_hex(skin, '#E58A7A', 0.30)), 0.0),
        eye=('flat', dict(c='#2A201E'), 0.0),
        prop=('flat', dict(c='#3E3A46'), 0.0),
        paper=('flat', dict(c='#F2EBDD'), 0.0),
        glasses=('flat', dict(c='#3A3036'), 0.0),
    )
    mats = {}
    for ob in objs:
        if ob.type not in ('MESH', 'CURVE'):
            continue
        part = ob.name.rsplit('_', 1)[-1]
        if part in ('white',):
            continue
        if part == 'screen':
            if screen_col:
                ob.data.materials.clear(); ob.data.materials.append(D.mat_emit(f'{ob.name}_m', screen_col, 1.6))
            continue
        if part not in parts:
            continue
        if part not in mats:
            kind, p, sh = parts[part]
            _lm = lamps
            if part in SKIN_PARTS:
                # v4.1 (review-proof-v4 item 1): on skin, each lamp keeps SKIN_LAMP_SAT of its chroma (a cool screen
                # lights the face without turning it grey-lilac: lit cheek R > G > B, B/R 0.72-0.80 on KF01)
                _lm = [(lp, lamp_hex_desat(lc, SKIN_LAMP_SAT), k, r, wr) for (lp, lc, k, r, wr) in lamps]
            # v4.1 (review-proof-v4 KF12 fix 3: "her head sinks into the wardrobe"): a part may carry its own rim
            # (part_rim: {part: (direction toward the light, hex, k)}), e.g. the lamp's warm rim on dark hair
            _rim = (part_rim or {}).get(part, rim)
            mats[part] = mat_lamplit(f'{key}_{part}_lit', kind, p, _lm, amb=amb, rim=_rim, haze=haze, sheen=sh,
                                     ao=0.0 if part in ('eye', 'brow', 'mouth', 'inner') else (SKIN_AO if part in SKIN_PARTS else 0.35))
        ob.data.materials.clear()
        ob.data.materials.append(mats[part])
    return objs


def person_shadows(objs, lamps, radii=None, samples=6, stop=0.06, skip=('eye', 'white', 'brow', 'mouth', 'inner', 'cheek', 'screen')):
    """v2 (G4): cast shadows on a figure from its motivated lamps, ray-cast once per vertex against the whole scene
    (nose on cheek, hair on forehead, a hand or phone on the face, the arm on the body): for lamp i, the share of
    `samples` rays toward points on a soft disc round the lamp (radius radii[i]) that hit something before reaching
    it (stopping `stop` m short, so the lamp's own emitter never shadows) -> point attribute 'ss<i>' (0 lit, 1 dark).
    Points on the disc come from a fixed golden-angle spiral (no random numbers)."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    sc = bpy.context.scene
    ga = math.pi * (3 - math.sqrt(5))
    out = {}
    for ob in objs:
        if ob.type != 'MESH' or ob.name.rsplit('_', 1)[-1] in skip:
            continue
        me = ob.data
        n = len(me.vertices)
        if n == 0:
            continue
        M = np.array(ob.matrix_world)
        V = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
        Nn = np.empty(n * 3, np.float32); me.vertices.foreach_get('normal', Nn); Nn = Nn.reshape(-1, 3)
        Vw = V @ M[:3, :3].T + M[:3, 3]
        Nw = Nn @ M[:3, :3].T
        Nw /= np.maximum(np.linalg.norm(Nw, axis=1, keepdims=True), 1e-9)
        for li, lamp in enumerate(lamps):
            lp = np.asarray(lamp[0], float)
            rad = (radii[li] if radii else 0.04)
            ss = np.zeros(n, np.float32)
            for vi in range(n):
                p0 = Vw[vi] + Nw[vi] * 0.0025
                to = lp - p0
                dist = float(np.linalg.norm(to))
                if dist < 1e-4 or float(Nw[vi] @ to) <= 0.0:
                    continue                                   # facing away: the wrap term already darkens it
                w = to / dist
                a = np.cross(w, (0.0, 0.0, 1.0)); a /= max(np.linalg.norm(a), 1e-9); bb = np.cross(w, a)
                hits = 0
                ns_ = SKIN_SS_SAMPLES if ob.name.rsplit('_', 1)[-1] in SKIN_PARTS else samples
                for k in range(ns_):
                    rr = rad * math.sqrt((k + 0.5) / ns_); th = k * ga
                    tgt = lp + a * rr * math.cos(th) + bb * rr * math.sin(th)
                    dv = tgt - p0; dl = float(np.linalg.norm(dv))
                    h = sc.ray_cast(dg, tuple(p0), tuple(dv / dl), distance=max(dl - stop, 1e-4))
                    hits += 1 if h[0] else 0
                ss[vi] = hits / ns_
            if ob.name.rsplit('_', 1)[-1] in SKIN_PARTS and SKIN_SS_SMOOTH > 0:
                # v4.1 (review-proof-v4 item 1: "blotches on the face"): the per-vertex shadow share is a 6-ray estimate
                # (steps of 1/6), and those steps interpolated over the face mesh read as blotches; smoothed over the
                # mesh's edges (uniform Laplacian, SKIN_SS_SMOOTH passes), so a shadow keeps its place but loses the
                # sampling mottle
                E = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2)
                deg = np.bincount(E.ravel(), minlength=n).astype(np.float32)
                for _ in range(SKIN_SS_SMOOTH):
                    acc_ = np.zeros(n, np.float32)
                    np.add.at(acc_, E[:, 0], ss[E[:, 1]]); np.add.at(acc_, E[:, 1], ss[E[:, 0]])
                    ss = np.where(deg > 0, 0.5 * ss + 0.5 * acc_ / np.maximum(deg, 1), ss)
            D.set_pattr(ob, f'ss{li}', ss)
            out.setdefault(ob.name, []).append(float(ss.mean()))
    return out


def slim_bob(objs, origin, yaw_deg, keep=0.125, k=0.45):
    """v2 (review: 'a lump on her left side, an earmuff'): her bob's side curtains pulled in toward the head --
    every hair vertex further than `keep` m from the head's centre line, across the face, keeps only k of the excess
    (both sides alike, so the bob stays symmetric and still frames the face)"""
    bpy.context.view_layer.update()
    hair = [o for o in objs if o.type == 'MESH' and o.name.endswith('_hair')]
    eyes = [o for o in objs if o.type == 'MESH' and o.name.endswith('_eye')]
    if not hair or not eyes:
        return 0
    E = np.array([o.matrix_world @ v.co for o in eyes for v in o.data.vertices])
    xr = np.array([math.cos(math.radians(yaw_deg)), math.sin(math.radians(yaw_deg)), 0.0])
    cnt = 0
    for o in hair:
        Mi = o.matrix_world.inverted()
        P = np.array([o.matrix_world @ v.co for v in o.data.vertices])
        c0 = float(np.mean(E @ xr))
        dx = P @ xr - c0
        ex = np.abs(dx) - keep
        sel = ex > 0
        P2 = P - np.outer(np.where(sel, np.sign(dx) * ex * (1 - k), 0.0), xr)
        for i in np.where(sel)[0]:
            o.data.vertices[i].co = Mi @ Vector(tuple(P2[i]))
        cnt += int(sel.sum())
    # the ears: skin vertices at ear height further out than the slimmed curtain are pulled inside it (an ear showing
    # through the curtain read as the disc of a headphone)
    ez = float(E[:, 2].mean())
    for o in [o for o in objs if o.type == 'MESH' and o.name.endswith('_skin')]:
        Mi = o.matrix_world.inverted()
        P = np.array([o.matrix_world @ v.co for v in o.data.vertices])
        dx = P @ xr - c0
        band = (P[:, 2] > ez - 0.10) & (P[:, 2] < ez + 0.05) & (np.abs(dx) > keep - 0.022)
        P2 = P - np.outer(np.where(band, np.sign(dx) * (np.abs(dx) - (keep - 0.022)), 0.0), xr)
        for i in np.where(band)[0]:
            o.data.vertices[i].co = Mi @ Vector(tuple(P2[i]))
        cnt += int(band.sum())
    return cnt


# ======================================================================== checks
from pkit_measure import lum, type_measure  # noqa: E402,F401


def seg_cross(P, Q):
    """True if 2-D polylines P (n,2) and Q (m,2) properly intersect (shared end points do not count)"""
    def orient(a, b, c):
        return (b[..., 0] - a[..., 0]) * (c[..., 1] - a[..., 1]) - (b[..., 1] - a[..., 1]) * (c[..., 0] - a[..., 0])
    a0, a1 = P[:-1][:, None], P[1:][:, None]
    b0, b1 = Q[:-1][None], Q[1:][None]
    d1 = orient(a0, a1, b0); d2 = orient(a0, a1, b1); d3 = orient(b0, b1, a0); d4 = orient(b0, b1, a1)
    hit = (d1 * d2 < 0) & (d3 * d4 < 0)
    return bool(hit.any())


def streams_crossings(cam, paths, cut=(0.0, 1.0)):
    """pairs of stream paths that cross each other on screen (each path cut to the visible part of its envelope)"""
    S = []
    for P in paths:
        P = np.asarray(P)
        n = len(P)
        P = P[int(cut[0] * (n - 1)):int(cut[1] * (n - 1)) + 1]
        u, v, z = cam.px(P)
        S.append(np.stack([u, v], 1)[z > 0])
    bad = []
    for i in range(len(S)):
        for j in range(i + 1, len(S)):
            if len(S[i]) > 1 and len(S[j]) > 1 and seg_cross(S[i], S[j]):
                bad.append((i, j))
    return bad


def views(p):
    from PIL import Image
    im = Image.open(p).convert('RGB')
    im.resize((480, 270), Image.LANCZOS).save(p.replace('.png', '_480.png'))
    im.resize((390, 219), Image.LANCZOS).save(p.replace('.png', '_390.png'))


def log(path, d):
    old = json.load(open(path)) if os.path.exists(path) else {}
    old.update(d)
    json.dump(old, open(path, 'w'), indent=1)


def save_blend(path):
    for img in bpy.data.images:
        if img.packed_file:
            img.unpack(method='REMOVE')
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    if os.path.exists(path + '1'):
        os.remove(path + '1')


# ======================================================================== proof v3 set kit (shared by the 36 keys)
def _quadbox(name, P, mat):
    """a box from its 8 corners (bottom 4 then top 4, counter-clockwise from outside)"""
    F_ = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    return D.mesh(name, np.asarray(P, float), F_, mat=mat)


def shutter_leaf(name, xa, xb, za, zb, yf, col='#5E6E80', amb=('#9AA0C8', 0.42), sky=(0.35, -0.9, 0.35), lamps=(),
                 n_boards=5, joint=0.016, haze=20.0, brace_up=True, style='boards'):
    if style == 'louvre':
        return louvre_leaf(name, xa, xb, za, zb, yf, col=col, amb=amb, sky=sky, lamps=lamps, haze=haze)
    """a board shutter folded back flat on a wall (wall plane y = yf, facing -y), its inside face toward us:
    n vertical boards (value steps of a fixed hash, +-4 %), dark joints between them on a darker backing, two ledges and
    a diagonal brace (the ledge-and-brace Z) standing 2.2 cm proud, their top edges catching the sky. One painted colour
    in the shot's light (mat_lamplit, pre-lit, no noise). Returns the objects."""
    rim = (tuple(sky), '#C8C8EA', 0.16)
    vals = (0.92, 1.0, 1.07, 0.96, 1.04)
    mats = [mat_lamplit(f'{name}_b{k}', 'flat', dict(c=sflib.mix_hex(col, '#000000', 1 - v) if v < 1 else sflib.mix_hex(col, '#FFFFFF', v - 1)),
                        list(lamps), amb=amb, rim=rim, ao=0.0, haze=haze, grain=(0.16, 160.0, 0.30, 9.0)) for k, v in enumerate(vals)]
    mback = mat_lamplit(f'{name}_back', 'flat', dict(c=sflib.mix_hex(col, '#0A0610', 0.90)), [], amb=amb, ao=0.0, haze=haze)
    mled = mat_lamplit(f'{name}_led', 'flat', dict(c=sflib.mix_hex(col, '#000000', 0.06)), list(lamps), amb=amb, rim=(tuple(sky), '#D8D8F4', 0.12), ao=0.0, haze=haze, grain=(0.16, 160.0, 0.30, 9.0))
    out = [B.box(f'{name}_backing', ((xa + xb) / 2, yf - 0.003, (za + zb) / 2), (xb - xa, 0.004, zb - za), mat=mback)]
    bw = (xb - xa - joint * (n_boards - 1)) / n_boards
    for k in range(n_boards):
        x0 = xa + k * (bw + joint)
        out.append(B.box(f'{name}_board{k}', (x0 + bw / 2, yf - 0.018, (za + zb) / 2), (bw, 0.024, zb - za), mat=mats[int(L.h(k, xa, 3.1) * 4.999)]))
    lh, yl = 0.11, yf - 0.030
    zl = (za + 0.28, zb - 0.28)
    for z in zl:
        out.append(B.box(f'{name}_ledge', ((xa + xb) / 2, yl - 0.011, z), (xb - xa - 0.05, 0.022, lh), mat=mled))
    # the brace: from the bottom ledge's top at the hinge-far end to the top ledge's bottom at the other end
    xs0, xs1 = (xa + 0.06, xb - 0.06) if brace_up else (xb - 0.06, xa + 0.06)
    p0 = np.array([xs0, zl[0] + lh / 2]); p1 = np.array([xs1, zl[1] - lh / 2])
    dv = (p1 - p0) / np.linalg.norm(p1 - p0); nv = np.array([-dv[1], dv[0]]) * 0.05
    q = [p0 - nv, p0 + nv, p1 + nv, p1 - nv]
    P = [(q[i][0], yl, q[i][1]) for i in range(4)] + [(q[i][0], yl - 0.02, q[i][1]) for i in range(4)]
    P = [P[0], P[3], P[2], P[1], P[4], P[7], P[6], P[5]]
    out.append(_quadbox(f'{name}_brace', P, mled))
    return out


def louvre_leaf(name, xa, xb, za, zb, yf, col='#7E7482', amb=('#B4AED4', 0.62), sky=(0.35, -0.9, 0.35), lamps=(), haze=20.0,
                pitch=0.060, stile=0.075, rail=0.095, tilt=34.0):
    """proof v4 (review-proof-v3 KF01 fix 4: "she is in a barn"): a city-apartment shutter (persienne) folded back flat on
    the wall (plane y = yf, facing -y): a painted frame of two stiles and three rails (top, middle, bottom), and between
    them fixed louvre slats every 6 cm, each tilted 34 deg so its top face catches the sky (a light line) and its
    underside falls in shade (a dark line): the even light/dark rhythm reads as louvres at any size. Painted in one mid,
    slightly warm colour in the shot's light (mat_lamplit, pre-lit); the gaps show a dark backing. No ledge-and-brace Z."""
    rim = (tuple(sky), '#D0CCEA', 0.18)
    mfr = mat_lamplit(f'{name}_fr', 'flat', dict(c=col), list(lamps), amb=amb, rim=rim, ao=0.0, haze=haze, grain=(0.10, 160.0, 0.18, 9.0))
    msl = mat_lamplit(f'{name}_sl', 'flat', dict(c=sflib.mix_hex(col, '#FFFFFF', 0.04)), list(lamps), amb=amb, rim=(tuple(sky), '#E2DEF6', 0.30), ao=0.0, haze=haze)
    mback = mat_lamplit(f'{name}_back', 'flat', dict(c=sflib.mix_hex(col, '#0A0610', 0.78)), [], amb=amb, ao=0.0, haze=haze)
    out = [B.box(f'{name}_backing', ((xa + xb) / 2, yf - 0.004, (za + zb) / 2), (xb - xa, 0.006, zb - za), mat=mback)]
    yfr = yf - 0.022
    for (x0, x1) in ((xa, xa + stile), (xb - stile, xb)):
        out.append(B.box(f'{name}_stile', ((x0 + x1) / 2, yfr, (za + zb) / 2), (x1 - x0, 0.034, zb - za), mat=mfr))
    zm = za + (zb - za) * 0.42
    rails = [(za, za + rail), (zm - rail / 2, zm + rail / 2), (zb - rail, zb)]
    for (z0, z1) in rails:
        out.append(B.box(f'{name}_rail', ((xa + xb) / 2, yfr, (z0 + z1) / 2), (xb - xa - 2 * stile + 0.002, 0.034, z1 - z0), mat=mfr))
    xi0, xi1 = xa + stile, xb - stile
    ta = math.radians(tilt)
    for (z0, z1) in ((rails[0][1], rails[1][0]), (rails[1][1], rails[2][0])):
        n = max(1, int((z1 - z0) / pitch))
        for k in range(n):
            zc = z0 + (k + 0.5) * (z1 - z0) / n
            # the slat: a thin plate (7 mm) tilted so its top face looks up and out toward the sky; corners in B.box's
            # order in the right-handed frame u (along the slat), v (up the plate, toward the wall), w = u x v
            u_ = np.array([1.0, 0.0, 0.0]); v_ = np.array([0.0, math.sin(ta), math.cos(ta)]); w_ = np.cross(u_, v_)
            c_ = np.array([(xi0 + xi1) / 2, yfr, zc]); hu_, hv_, hw_ = (xi1 - xi0) / 2, pitch * 0.62, 0.0035
            P = [c_ + su * hu_ * u_ + sv * hv_ * v_ + sw * hw_ * w_ for sw in (-1, 1) for (su, sv) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            out.append(_quadbox(f'{name}_slat', P, msl))
    return out


def painting_png(path, w=640, h=480):
    """a soft, low-contrast painted landscape for the rooms' framed pictures (no blockout grey rectangle): a warm sky,
    two bands of blue hills, a pale sea and a meadow, each band's edge a gentle curve, laid in with soft horizontal
    strokes (a fixed sum of sines, no random numbers)"""
    if os.path.exists(path):
        return path
    from PIL import Image
    yy, xx = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
    def hx(c):
        return np.array([int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16)], float)
    img = hx('#E9CDB4')[None, None] * (1 - yy[..., None] * 0.6) + hx('#D9A994')[None, None] * (yy[..., None] * 0.6)
    bands = [(0.42, 0.06, 3.1, '#A9A6BE'), (0.52, 0.05, 5.3, '#8E8EAE'), (0.60, 0.015, 9.0, '#C9CCD8'), (0.70, 0.04, 2.3, '#9AA486'), (0.84, 0.03, 4.1, '#7E8A6E')]
    for (y0, a, f, c) in bands:
        edge = y0 + a * np.sin(xx * f * 2 + y0 * 9) + a * 0.4 * np.sin(xx * f * 5.3 + 1.7)
        m = np.clip((yy - edge) / (6.0 / h), 0, 1)[..., None]
        img = img * (1 - m) + hx(c)[None, None] * m
    # proof v4 (review-proof-v3 fix 3: "the picture is wobbling"): v3's weave (a 21-texel sine at 4 %, then minified
    # 2.5-3x on screen with no mip map) aliased into ripple bands. Now one broad brush drift: period 160 texels (about
    # 55-70 px on screen in KF01 and KF12, never under 4 px) at 0.6 % amplitude, and the band edges a 6-texel soft step
    stroke = 0.006 * np.sin(yy * h / 160.0 * 2 * math.pi + np.sin(xx * 3.0) * 1.2)
    img = img * (1 + stroke[..., None])
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(path)
    return path


def picture(name, centre, axis, w, h, lit_mat, k_light, frame_d=0.035, depth=0.03):
    """a framed painting on a wall: axis is the wall's outward normal ('+x', '-x', '+y', '-y'); the frame a lit
    moulding (lit_mat), the canvas the painting at the light it gets there (k_light, pre-lit emission)"""
    c = np.asarray(centre, float)
    s = 1.0 if axis[0] == '+' else -1.0
    ax = axis[1]
    if ax == 'x':
        fr = B.box(name + '_frame', tuple(c), (depth, w, h), mat=lit_mat)
        V = [c + np.array([s * (depth / 2 + 0.002), -u * w / 2 * (1 - frame_d * 2 / w) * s, v_ * h / 2 * (1 - frame_d * 2 / h)]) for (u, v_) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    else:
        fr = B.box(name + '_frame', tuple(c), (w, depth, h), mat=lit_mat)
        V = [c + np.array([u * w / 2 * (1 - frame_d * 2 / w) * (-s), s * (depth / 2 + 0.002), v_ * h / 2 * (1 - frame_d * 2 / h)]) for (u, v_) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    img_p = painting_png(BAKE + '/art_landscape_v4.png')
    m = bpy.data.materials.new(name + '_canvas'); nt = D.nodes(m); N = nt.nodes; Lk = nt.links.new
    tc = N.new('ShaderNodeTexCoord'); ti = N.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(img_p, check_existing=True)
    Lk(tc.outputs['UV'], ti.inputs['Vector'])
    mu = N.new('ShaderNodeVectorMath'); mu.operation = 'SCALE'; mu.inputs['Scale'].default_value = k_light; Lk(ti.outputs['Color'], mu.inputs[0])
    hz = N.new('ShaderNodeGroup'); hz.node_tree = A.haze_group(); hz.inputs['Scale'].default_value = 20.0; Lk(mu.outputs[0], hz.inputs['Color'])
    e = N.new('ShaderNodeEmission'); Lk(hz.outputs[0], e.inputs['Color'])
    o = N.new('ShaderNodeOutputMaterial'); Lk(e.outputs[0], o.inputs['Surface'])
    cv = D.mesh(name + '_canvas', np.array(V), [[0, 1, 2, 3]], mat=m)
    uv = cv.data.uv_layers.new(name='UVMap')
    for li, (a_, b_) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[li].uv = (a_, b_)
    return fr, cv


def chair(name, seat_c, yaw_deg, mat_wood, mat_seat, back_h=0.88):
    """a dining chair: seat, four turned legs, two raked back posts and a rounded (bent) top rail with a slim mid rail
    (no slab back): reads as a chair from any side"""
    cy, sy = math.cos(math.radians(yaw_deg)), math.sin(math.radians(yaw_deg))
    R = lambda v: np.array([cy * v[0] - sy * v[1], sy * v[0] + cy * v[1], v[2]]) + np.asarray(seat_c, float)   # noqa: E731
    out = [B.box(name + '_seat', tuple(R((0, 0, 0.46))), (0.44, 0.42, 0.045), rotz=yaw_deg, mat=mat_seat)]
    for (x, y) in ((-0.19, -0.18), (0.19, -0.18), (-0.19, 0.18), (0.19, 0.18)):
        out.append(B.tube(name + '_leg', np.array([R((x, y, 0.0)), R((x * 1.02, y * 1.02, 0.44))]), 0.017, mat_wood, seg=8))
    tops = []
    for x in (-0.19, 0.19):
        top = R((x, 0.21 + 0.05, back_h))
        out.append(B.tube(name + '_post', np.array([R((x, 0.19, 0.44)), R((x, 0.225, 0.66)), top]), 0.016, mat_wood, seg=8))
        tops.append(top)
    arc = [R((0.19 * math.cos(a), 0.26 - 0.045 * math.sin(a), back_h + 0.015 * math.sin(a))) for a in np.linspace(0, math.pi, 13)]
    out.append(B.tube(name + '_rail', np.array(arc), 0.030, mat_wood, seg=10))
    mid = [R((0.19 * math.cos(a), 0.24 - 0.035 * math.sin(a), 0.66)) for a in np.linspace(0, math.pi, 11)]
    out.append(B.tube(name + '_mid', np.array(mid), 0.014, mat_wood, seg=8))
    return out
