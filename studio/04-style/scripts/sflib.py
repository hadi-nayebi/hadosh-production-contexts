"""Quadrillion stage 3 (style frames): the shared look library.

Every style frame is a real Blender scene rendered in Cycles at 1920x1080 from the film's own camera
(studio/scripts/boards/campath.cam_at). This module holds the pieces the asset stage inherits:

  PAL            the palette (hex), one meaning per colour (shot plan section 2.2), plus the stage tones
  NB             a small node-building helper for shader trees
  haze group     SF_Haze: the depth mist, evaluated in the shader from the camera distance (shot plan 5.0 rule 1:
                 no volumetrics; this is the mist pass computed where the surface is shaded, so it also works
                 behind transparent cloud edges)
  cloud group    SF_Cloud: the cloud look (no volumes): soft wrapped light from one key direction, the honey glow
                 from within, a silver rim where a lobe's edge is backlit, a soft transparent silhouette
  stage group    SF_Stage: the pre-lit stage (the baked-light equivalent: sky dome from above, afterglow from the
                 west, honey from the deck above, a height falloff standing in for occlusion), then the stage grade
  materials      cloud, underside, stage city, ground, water, emissive characters (text, lights, beads)
  mesh helpers   fast numpy -> mesh, polar heightfield grids (camera-adaptive, build only what the camera sees)
  camera         cam_at(t) -> Blender camera (36 mm sensor across 1920 px, the boards' convention)
  render/save    Cycles CPU 16 spp + OIDN, emission-only (0 light bounces), timed cold and warm (persistent data)

Everything is deterministic: positions come from the world functions or a fixed hash; nothing uses an unseeded
random number.
"""
import math
import os
import sys
import time
import json
import numpy as np
import bpy

STUDIO = '/home/claude/q4/wt/studio'
OUT = STUDIO+'/04-style'
sys.path.insert(0, STUDIO+'/scripts/boards')
sys.path.insert(0, STUDIO+'/scripts/plan_checks')

W, H = 1920, 1080
SENSOR_W = 36.0

# ------------------------------------------------------------------ palette
PAL = dict(
    # characters (never graded, never baked)
    cream='#F3E6C8', cream_light='#FCF3E0', honey='#E8A94A', honey_deep='#8A5A14', warm_white='#FFF4E0',
    ink='#3A2E26', electric='#CFE0F2', arc='#B9772A', txt_honey='#6A481B',
    # the deck (one company's month)
    under_base='#82550F', under_crease='#5A3A14', under_seam='#8A5A14', under_glow='#A46F20', under_edge='#D9A07C',
    under_crease_old='#5C3A0A', under_rim='#B07A2C', under_far='#6E5560', pocket='#B8802C',
    cloud_lit='#F4D9BC', cloud_shadow='#8C7F9E', cloud_glow='#E2A856', cloud_rim='#FFE9CC', cloud_trough='#B98A5A',
    # the dusk stage
    sky_top='#6F6B92', sky_mid='#958FB3', sky_low='#B5AAC0', afterglow='#DDB49A', afterglow_hot='#E9C3A2',
    haze='#A79FB5', haze_dusk='#9C93AE', night_haze='#2E3242',
    sea='#4A4F64', sea_hi='#5D6178', river='#565C76', land='#5B5758', land_far='#77707F', meadow='#5F6A5E',
    street='#4E4B4E', hills='#655E74', hills_far='#857D96',
    stone='#9C958D', stone_roof='#7E7974', brick='#7E5749', brick_roof='#6A5550',
    plaster0='#A89C84', plaster1='#A08A66', plaster2='#8C9581', plaster_roof='#7C746A',
    win_dark='#5E5960', win_lit='#B39D77', win_warm='#C49558',
    night_land='#3D3833', night_land_hi='#4A4440', night_sea='#1F2433',
    # the 2017 office
    board='#F2F0EA', board_frame='#8E8C88', wall='#A59A8C', floor='#6B5B4E', desk='#6E5A4A', lamp='#B38A4A',
)


def srgb2lin(c):
    return c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4


def lin(h, a=1.0):
    h = h.lstrip('#')
    return tuple(srgb2lin(int(h[i:i+2], 16)/255.0) for i in (0, 2, 4))+(a,)


def lum_hex(h):
    r, g, b, _ = lin(h)
    return 0.2126*r+0.7152*g+0.0722*b


def mix_hex(a, b, t):
    a, b = a.lstrip('#'), b.lstrip('#')
    ca = [int(a[i:i+2], 16) for i in (0, 2, 4)]
    cb = [int(b[i:i+2], 16) for i in (0, 2, 4)]
    t = min(max(t, 0.0), 1.0)
    return '#%02X%02X%02X' % tuple(int(round(ca[i]+(cb[i]-ca[i])*t)) for i in range(3))


def hsh(*k):
    """the world's fixed hash (world.hsh for 2-3 keys), extended to any number of keys"""
    v = 0.0
    for i, x in enumerate(k):
        v += x*(12.9898, 78.233, 37.719, 19.173, 53.47)[i % 5]
    v = math.sin(v)*43758.5453
    return v-math.floor(v)


def hsh_np(a, b, k=0.0):
    v = np.sin(a*12.9898+b*78.233+k*37.719)*43758.5453
    return v-np.floor(v)


# ------------------------------------------------------------------ scene
def new_scene(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0       # no .blend1 backups
    sc = bpy.context.scene
    sc.name = name
    r = sc.render
    r.engine = 'CYCLES'
    r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
    r.use_persistent_data = True
    r.dither_intensity = 1.0
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_depth = '8'
    r.film_transparent = False
    cy = sc.cycles
    cy.device = 'CPU'
    cy.samples = 16
    cy.use_adaptive_sampling = False
    cy.use_denoising = True
    cy.denoiser = 'OPENIMAGEDENOISE'
    cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    # emission-only stage (pre-lit): no light bounces at all; transparency bounces for soft cloud edges
    cy.max_bounces = 2
    cy.diffuse_bounces = 0
    cy.glossy_bounces = 0
    cy.transmission_bounces = 0
    cy.volume_bounces = 0
    cy.transparent_max_bounces = 12
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.pixel_filter_type = 'BLACKMAN_HARRIS'
    cy.filter_width = 1.5
    cy.seed = 0
    cy.use_animated_seed = False
    r.threads_mode = 'FIXED'
    r.threads = 4
    sc.view_settings.view_transform = 'Standard'     # hex in = hex out: the palette and the contrast figures hold
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0.0
    sc.view_settings.gamma = 1.0
    sc.display_settings.display_device = 'sRGB'
    return sc


def basis(pitch_deg, yaw_deg=0.0):
    """forward, right, up for a camera facing west, yawed toward the south by yaw_deg and pitched up by pitch_deg
    (identical to boards/gpdraw.basis and plan_checks/common.py)"""
    p, y = math.radians(pitch_deg), math.radians(yaw_deg)
    fwd = np.array([-math.cos(p)*math.cos(y), -math.cos(p)*math.sin(y), math.sin(p)])
    right = np.array([-math.sin(y), math.cos(y), 0.0])
    up = np.cross(right, fwd)
    return fwd, right, up


class Cam:
    def __init__(self, pos, pitch, yaw, focal):
        self.pos = np.asarray(pos, float)
        self.pitch, self.yaw, self.focal = float(pitch), float(yaw), float(focal)
        self.fwd, self.right, self.up = basis(pitch, yaw)
        self.fpx = focal/SENSOR_W*W

    def to_cam(self, P):
        r = np.asarray(P, float)-self.pos
        return np.stack([r @ self.right, r @ self.up, r @ self.fwd], axis=-1)

    def px(self, P):
        c = self.to_cam(P)
        z = c[..., 2]
        return W/2+c[..., 0]/z*self.fpx, H/2-c[..., 1]/z*self.fpx, z


def camera_at(t, sc=None, clip_start=0.05, clip_end=2.0e6, dof=None):
    """the film's camera at film time t (campath.cam_at: position, pitch up, yaw toward the south, focal),
    as a Blender camera with the boards' 36 mm sensor across 1920 px"""
    import campath
    from mathutils import Matrix
    p, pitch, yaw, f = campath.cam_at(t)
    cam = Cam(p, pitch, yaw, f)
    sc = sc or bpy.context.scene
    cd = bpy.data.cameras.new('cam')
    cd.lens = f
    cd.sensor_fit = 'HORIZONTAL'
    cd.sensor_width = SENSOR_W
    cd.clip_start, cd.clip_end = clip_start, clip_end
    if dof:
        cd.dof.use_dof = True
        cd.dof.focus_distance = dof[0]
        cd.dof.aperture_fstop = dof[1]
    co = bpy.data.objects.new('cam', cd)
    sc.collection.objects.link(co)
    R, U, F = cam.right, cam.up, cam.fwd
    co.matrix_world = Matrix(((R[0], U[0], -F[0], p[0]), (R[1], U[1], -F[1], p[1]), (R[2], U[2], -F[2], p[2]), (0, 0, 0, 1)))
    sc.camera = co
    return cam


# ------------------------------------------------------------------ node building
class NB:
    """tiny shader-graph builder: numbers and colour tuples become constants, sockets pass through"""

    def __init__(self, nt):
        self.nt = nt
        self.x = 0

    def node(self, typ, **props):
        n = self.nt.nodes.new(typ)
        for k, v in props.items():
            setattr(n, k, v)
        n.location = (self.x, 0)
        self.x += 40
        return n

    def _set(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.nt.links.new(v, sock)
        elif v is not None:
            if isinstance(v, str):
                v = lin(v)
            if sock.type == 'RGBA' and len(v) == 3:
                v = tuple(v)+(1.0,)
            sock.default_value = v

    def math(self, op, a, b=None, c=None, clamp=False):
        n = self.node('ShaderNodeMath', operation=op, use_clamp=clamp)
        self._set(n.inputs[0], a)
        if b is not None:
            self._set(n.inputs[1], b)
        if c is not None:
            self._set(n.inputs[2], c)
        return n.outputs[0]

    def add(self, a, b): return self.math('ADD', a, b)
    def mul(self, a, b): return self.math('MULTIPLY', a, b)
    def sub(self, a, b): return self.math('SUBTRACT', a, b)
    def clamp01(self, a): return self.math('MULTIPLY', a, 1.0, clamp=True)

    def smooth(self, e0, e1, x):
        n = self.node('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP', clamp=True)
        self._set(n.inputs['Value'], x)
        self._set(n.inputs['From Min'], e0)
        self._set(n.inputs['From Max'], e1)
        return n.outputs['Result']

    def maprange(self, x, a0, a1, b0, b1, clamp=True):
        n = self.node('ShaderNodeMapRange', interpolation_type='LINEAR', clamp=clamp)
        for k, v in (('Value', x), ('From Min', a0), ('From Max', a1), ('To Min', b0), ('To Max', b1)):
            self._set(n.inputs[k], v)
        return n.outputs['Result']

    def vmath(self, op, a, b=None, scale=None):
        n = self.node('ShaderNodeVectorMath', operation=op)
        self._set(n.inputs[0], a)
        if b is not None:
            self._set(n.inputs[1], b)
        if scale is not None:
            self._set(n.inputs['Scale'], scale)
        return n.outputs['Value'] if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else n.outputs['Vector']

    def dot(self, a, b): return self.vmath('DOT_PRODUCT', a, b)

    def mix(self, f, a, b, blend='MIX', clamp=True):
        n = self.node('ShaderNodeMix', data_type='RGBA', blend_type=blend, clamp_factor=clamp)
        self._set(n.inputs[0], f)
        self._set(n.inputs[6], a)
        self._set(n.inputs[7], b)
        return n.outputs[2]

    def cscale(self, c, s):
        """colour times scalar"""
        n = self.node('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY', clamp_factor=False)
        self._set(n.inputs[0], 1.0)
        self._set(n.inputs[6], c)
        cs = self.node('ShaderNodeCombineColor')
        for i in range(3):
            self._set(cs.inputs[i], s)
        self.nt.links.new(cs.outputs[0], n.inputs[7])
        return n.outputs[2]

    def cadd(self, a, b):
        n = self.node('ShaderNodeMix', data_type='RGBA', blend_type='ADD', clamp_factor=False)
        self._set(n.inputs[0], 1.0)
        self._set(n.inputs[6], a)
        self._set(n.inputs[7], b)
        return n.outputs[2]

    def cmul(self, a, b):
        n = self.node('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY', clamp_factor=False)
        self._set(n.inputs[0], 1.0)
        self._set(n.inputs[6], a)
        self._set(n.inputs[7], b)
        return n.outputs[2]

    def rgb(self, h):
        n = self.node('ShaderNodeRGB')
        n.outputs[0].default_value = lin(h)
        return n.outputs[0]

    def vec(self, v):
        n = self.node('ShaderNodeCombineXYZ')
        for i in range(3):
            n.inputs[i].default_value = v[i]
        return n.outputs[0]

    def sep(self, v):
        n = self.node('ShaderNodeSeparateXYZ')
        self._set(n.inputs[0], v)
        return n.outputs[0], n.outputs[1], n.outputs[2]

    def comb(self, x, y, z):
        n = self.node('ShaderNodeCombineXYZ')
        for i, v in enumerate((x, y, z)):
            self._set(n.inputs[i], v)
        return n.outputs[0]

    def attr(self, name, kind='GEOMETRY'):
        n = self.node('ShaderNodeAttribute', attribute_name=name, attribute_type=kind)
        return n

    def geo(self):
        return self.node('ShaderNodeNewGeometry')

    def camdist(self):
        return self.node('ShaderNodeCameraData').outputs['View Distance']

    def noise(self, vec, scale, detail=2.0, rough=0.5, w=None):
        n = self.node('ShaderNodeTexNoise', noise_dimensions='3D' if w is None else '4D')
        self._set(n.inputs['Vector'], vec)
        self._set(n.inputs['Scale'], scale)
        self._set(n.inputs['Detail'], detail)
        self._set(n.inputs['Roughness'], rough)
        if w is not None:
            self._set(n.inputs['W'], w)
        return n.outputs['Fac']

    def white(self, vec, w=None):
        n = self.node('ShaderNodeTexWhiteNoise', noise_dimensions='3D' if w is None else '4D')
        self._set(n.inputs['Vector'], vec)
        if w is not None:
            self._set(n.inputs['W'], w)
        return n.outputs['Value']

    def group(self, name, **ins):
        n = self.node('ShaderNodeGroup')
        n.node_tree = bpy.data.node_groups[name]
        for k, v in ins.items():
            self._set(n.inputs[k.replace('_', ' ')], v)
        return n

    def out_emission(self, col, alpha=None, strength=1.0):
        em = self.node('ShaderNodeEmission')
        self._set(em.inputs['Color'], col)
        self._set(em.inputs['Strength'], strength)
        sh = em.outputs[0]
        if alpha is not None:
            tr = self.node('ShaderNodeBsdfTransparent')
            mx = self.node('ShaderNodeMixShader')
            self._set(mx.inputs[0], alpha)
            self.nt.links.new(tr.outputs[0], mx.inputs[1])
            self.nt.links.new(sh, mx.inputs[2])
            sh = mx.outputs[0]
        o = self.node('ShaderNodeOutputMaterial', target='ALL')
        self.nt.links.new(sh, o.inputs['Surface'])
        return o


def new_material(name, blend_alpha=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    return m, NB(m.node_tree)


def _group(name, ins, outs):
    if name in bpy.data.node_groups:
        bpy.data.node_groups.remove(bpy.data.node_groups[name])
    g = bpy.data.node_groups.new(name, 'ShaderNodeTree')
    for (n, t, d) in ins:
        s = g.interface.new_socket(n, in_out='INPUT', socket_type=t)
        if d is not None:
            s.default_value = d
    for (n, t) in outs:
        g.interface.new_socket(n, in_out='OUTPUT', socket_type=t)
    gi = g.nodes.new('NodeGroupInput')
    go = g.nodes.new('NodeGroupOutput')
    return g, NB(g), gi, go


# ------------------------------------------------------------------ shared node groups
def make_groups():
    # SF_Haze: colour -> colour mixed toward the haze colour by the view distance (Beer-Lambert), capped
    g, b, gi, go = _group('SF_Haze', [('Color', 'NodeSocketColor', (0.5, 0.5, 0.5, 1)), ('Haze', 'NodeSocketColor', lin(PAL['haze'])),
                                      ('Distance', 'NodeSocketFloat', 7000.0), ('Max', 'NodeSocketFloat', 1.0),
                                      ('Start', 'NodeSocketFloat', 0.0)],
                          [('Color', 'NodeSocketColor'), ('Fac', 'NodeSocketFloat')])
    d = b.math('MAXIMUM', b.sub(b.camdist(), gi.outputs['Start']), 0.0)
    f = b.mul(b.sub(1.0, b.math('EXPONENT', b.math('DIVIDE', b.mul(d, -1.0), gi.outputs['Distance']))), gi.outputs['Max'])
    c = b.mix(f, gi.outputs['Color'], gi.outputs['Haze'])
    g.links.new(c, go.inputs['Color'])
    g.links.new(f, go.inputs['Fac'])

    # SF_Cloud: the cloud look without volumes
    g, b, gi, go = _group('SF_Cloud', [
        ('Shadow', 'NodeSocketColor', lin(PAL['cloud_shadow'])), ('Lit', 'NodeSocketColor', lin(PAL['cloud_lit'])),
        ('Rim', 'NodeSocketColor', lin(PAL['cloud_rim'])), ('Glow', 'NodeSocketColor', lin(PAL['cloud_glow'])),
        ('Light', 'NodeSocketVector', (-1.0, 0.0, 0.1)), ('Wrap', 'NodeSocketFloat', 0.6),
        ('RimAmount', 'NodeSocketFloat', 0.5), ('GlowAmount', 'NodeSocketFloat', 0.4), ('GlowMask', 'NodeSocketFloat', 1.0),
        ('EdgeSoft', 'NodeSocketFloat', 0.35), ('Normal', 'NodeSocketVector', (0, 0, 0)), ('UseNormal', 'NodeSocketFloat', 0.0)],
        [('Color', 'NodeSocketColor'), ('Alpha', 'NodeSocketFloat'), ('Lit', 'NodeSocketFloat')])
    geo = b.geo()
    N = b.vmath('NORMALIZE', b.mix(gi.outputs['UseNormal'], geo.outputs['Normal'], gi.outputs['Normal']))
    L = b.vmath('NORMALIZE', gi.outputs['Light'])
    I = geo.outputs['Incoming']
    ndl = b.dot(N, L)
    wr = gi.outputs['Wrap']
    d = b.smooth(0.0, 1.0, b.math('DIVIDE', b.add(ndl, wr), b.add(1.0, wr)))
    facing = b.math('ABSOLUTE', b.dot(N, I))
    back = b.clamp01(b.mul(b.dot(I, L), -1.0))
    edge = b.sub(1.0, facing)
    rim = b.mul(b.mul(edge, edge), b.add(0.3, b.mul(0.7, back)))
    col = b.mix(d, gi.outputs['Shadow'], gi.outputs['Lit'])
    glow = b.cscale(gi.outputs['Glow'], b.mul(b.mul(gi.outputs['GlowAmount'], gi.outputs['GlowMask']), b.sub(1.0, b.mul(0.6, d))))
    col = b.mix(b.clamp01(b.mul(gi.outputs['GlowAmount'], gi.outputs['GlowMask'])), col, b.cadd(b.cscale(col, 0.55), glow))
    col = b.cadd(col, b.cscale(gi.outputs['Rim'], b.mul(gi.outputs['RimAmount'], rim)))
    alpha = b.smooth(0.0, gi.outputs['EdgeSoft'], facing)
    alpha = b.mul(alpha, b.sub(1.0, geo.outputs['Backfacing']))
    g.links.new(col, go.inputs['Color'])
    g.links.new(alpha, go.inputs['Alpha'])
    g.links.new(d, go.inputs['Lit'])


# ------------------------------------------------------------------ materials
def mat_emit(name, col, strength=1.0, alpha=None):
    m, b = new_material(name)
    b.out_emission(col, alpha=alpha, strength=strength)
    return m


def mat_text(name, col):
    """must-read text: unlit, ungraded, its exact colour (cream light #FCF3E0, luminance 0.90)"""
    return mat_emit(name, col)


def hazed(b, col, haze=PAL['haze'], D=7000.0, mx=1.0, start=0.0):
    g = b.group('SF_Haze', Color=col, Haze=haze, Distance=D, Max=mx, Start=start)
    return g.outputs['Color']


# ------------------------------------------------------------------ mesh helpers
def mesh_obj(name, verts, faces, attrs=None, smooth=False, mat=None, coll=None):
    """verts (n,3); faces (m,k) int (all faces with the same corner count) or a list of such arrays"""
    verts = np.asarray(verts, np.float32)
    if isinstance(faces, np.ndarray):
        faces = [faces]
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(verts))
    me.vertices.foreach_set('co', verts.ravel())
    loops = np.concatenate([f.ravel() for f in faces]).astype(np.int32)
    sizes = np.concatenate([np.full(len(f), f.shape[1], np.int32) for f in faces])
    starts = np.concatenate([[0], np.cumsum(sizes)[:-1]]).astype(np.int32)
    me.loops.add(len(loops))
    me.loops.foreach_set('vertex_index', loops)
    me.polygons.add(len(sizes))
    me.polygons.foreach_set('loop_start', starts)
    me.update(calc_edges=True)
    me.validate(clean_customdata=False)
    if smooth:
        me.shade_smooth()
    if attrs:
        for k, (dom, arr) in attrs.items():
            arr = np.asarray(arr, np.float32)
            if arr.ndim == 2 and arr.shape[1] in (3, 4):
                if arr.shape[1] == 3:
                    arr = np.concatenate([arr, np.ones((len(arr), 1), np.float32)], 1)
                a = me.attributes.new(k, 'FLOAT_COLOR', dom)
                a.data.foreach_set('color', arr.ravel())
            else:
                a = me.attributes.new(k, 'FLOAT', dom)
                a.data.foreach_set('value', arr.ravel())
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    if mat is not None:
        me.materials.append(mat)
    return ob


def grid_faces(nr, na):
    """quad faces of an nr x na vertex grid (row-major)"""
    i = np.arange(nr-1)[:, None]*na
    j = np.arange(na-1)[None, :]
    a = (i+j).ravel()
    return np.stack([a, a+1, a+na+1, a+na], 1)


def polar_xy(cx, cy, r0, r1, az0, az1, na, growth):
    """camera-adaptive polar grid on the ground plane: rings r_k = r0 growth^k out to r1, na azimuths in [az0, az1]
    (radians, 0 = east, counter-clockwise). Returns (X, Y) arrays of shape (nr, na)."""
    nr = int(math.ceil(math.log(r1/r0)/math.log(growth)))+1
    r = r0*growth**np.arange(nr)
    a = np.linspace(az0, az1, na)
    X = cx+r[:, None]*np.cos(a)[None, :]
    Y = cy+r[:, None]*np.sin(a)[None, :]
    return X, Y


def worley_lobes(X, Y, cell, rad=(0.55, 0.8), depth=(15.0, 40.0), seed=0, shape=0.5, p=4.0):
    """soft domes (cloud lobes) on a fixed jittered world grid, joined by a smooth union (the p-norm of the 3x3
    neighbouring cells' domes, so the creases between lobes are rounded, never sharp cusps); dome profile
    (1-(d/r)^2)^shape. Deterministic (world grid + fixed hash)."""
    ix = np.floor(X/cell).astype(np.int64)
    iy = np.floor(Y/cell).astype(np.int64)
    acc = np.zeros_like(X)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            cx_, cy_ = ix+dx, iy+dy
            fx = (cx_+0.15+0.7*hsh_np(cx_, cy_, 11.0+seed))*cell
            fy = (cy_+0.15+0.7*hsh_np(cx_, cy_, 12.0+seed))*cell
            rr = cell*(rad[0]+(rad[1]-rad[0])*hsh_np(cx_, cy_, 13.0+seed))
            dd = depth[0]+(depth[1]-depth[0])*hsh_np(cx_, cy_, 14.0+seed)
            q = 1.0-((X-fx)**2+(Y-fy)**2)/(rr*rr)
            v = dd*np.clip(q, 0.0, 1.0)**shape
            acc += v**p
    return acc**(1.0/p)


def worley_lobes_q(X, Y, cell, rad=(0.55, 0.8), depth=(15.0, 40.0), seed=0, shape=0.5, p=4.0):
    """worley_lobes, also returning q: the nearest lobe's interior fraction (1 at its centre, 0 at its rim and in the
    seams between lobes) and its cell's hash, for shading pouches (a darker core, a lit rim, honey in the seams)"""
    ix = np.floor(X/cell).astype(np.int64)
    iy = np.floor(Y/cell).astype(np.int64)
    acc = np.zeros_like(X)
    qm = np.zeros_like(X)
    hm = np.zeros_like(X)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            cx_, cy_ = ix+dx, iy+dy
            fx = (cx_+0.15+0.7*hsh_np(cx_, cy_, 11.0+seed))*cell
            fy = (cy_+0.15+0.7*hsh_np(cx_, cy_, 12.0+seed))*cell
            rr = cell*(rad[0]+(rad[1]-rad[0])*hsh_np(cx_, cy_, 13.0+seed))
            dd = depth[0]+(depth[1]-depth[0])*hsh_np(cx_, cy_, 14.0+seed)
            q = np.clip(1.0-((X-fx)**2+(Y-fy)**2)/(rr*rr), 0.0, 1.0)
            v = dd*q**shape
            acc += v**p
            better = q > qm
            qm = np.where(better, q, qm)
            hm = np.where(better, hsh_np(cx_, cy_, 15.0+seed), hm)
    return acc**(1.0/p), qm, hm


def value_noise(X, Y, cell, seed=0.0):
    """smooth value noise in [0, 1] on a fixed world lattice (quintic fade), deterministic"""
    gx, gy = X/cell, Y/cell
    ix, iy = np.floor(gx), np.floor(gy)
    fx, fy = gx-ix, gy-iy
    ux = fx*fx*fx*(fx*(fx*6-15)+10); uy = fy*fy*fy*(fy*(fy*6-15)+10)
    a = hsh_np(ix, iy, 41.0+seed); b = hsh_np(ix+1, iy, 41.0+seed)
    c = hsh_np(ix, iy+1, 41.0+seed); d = hsh_np(ix+1, iy+1, 41.0+seed)
    return a+(b-a)*ux+(c-a)*uy+(a-b-c+d)*ux*uy


def fbm(X, Y, cell, octaves=4, rough=0.55, seed=0.0):
    acc, amp, tot, c = np.zeros_like(X), 1.0, 0.0, cell
    for o in range(octaves):
        acc += amp*value_noise(X, Y, c, seed+7.0*o)
        tot += amp; amp *= rough; c *= 0.5
    return acc/tot


def cloud_thickness(X, Y, cell=340.0, warp=0.55, k=0.12, seed=0.0, clump_cell=1400.0):
    """the cloud's thickness on a world grid (numpy; the same recipe the shader version used, now per vertex so a
    shot pays nothing per sample): soft cells (a smooth minimum of the distances to the 3x3 neighbouring jittered
    points, in cell units), domain-warped by a slow noise, broken by an fbm so cell edges are fuzzy, clumped by a 1.4 km
    noise. 1 thick core, 0 thin seam. Deterministic, fixed in the world (no swimming with a moving camera)."""
    wx = (fbm(X, Y, 2.2*cell, 2, 0.5, seed+1.0)-0.5)*2.0*warp*cell
    wy = (fbm(X, Y, 2.2*cell, 2, 0.5, seed+2.0)-0.5)*2.0*warp*cell
    gx, gy = (X+wx)/cell, (Y+wy)/cell
    ix, iy = np.floor(gx), np.floor(gy)
    acc = np.zeros_like(X)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            cx, cy = ix+dx, iy+dy
            px = cx+0.05+0.9*hsh_np(cx, cy, 51.0+seed); py = cy+0.05+0.9*hsh_np(cx, cy, 52.0+seed)
            dd = np.sqrt((gx-px)**2+(gy-py)**2)
            acc += np.exp(-dd/k)
    dmin = -k*np.log(np.maximum(acc, 1e-30))
    core = 1.0-np.clip((dmin-0.36)/(0.80-0.36), 0.0, 1.0)
    core = core*core*(3-2*core)
    fb = fbm(X+wx, Y+wy, cell/3.1, 4, 0.6, seed+3.0)
    t = np.clip(0.85*core+0.55*(fb-0.5), 0.0, 1.0)
    clump = fbm(X, Y, clump_cell, 2, 0.5, seed+4.0)
    return np.clip(t*(0.55+0.9*clump)+0.25*(clump-0.5), 0.0, 1.0)


def soft_cells(X, Y, cell, warp=0.5, k=0.12, seed=0.0, lo=0.30, hi=0.75):
    """rounded merged cells (the smooth minimum of the distances to the 3x3 jittered points, in cell units), domain
    warped; 1 at a cell's centre, 0 between cells; no fine noise (for cloud heads seen from above: soft puffs, never
    hemispheres or crumpled paper)"""
    wx = (fbm(X, Y, 2.2*cell, 2, 0.5, seed+1.0)-0.5)*2.0*warp*cell
    wy = (fbm(X, Y, 2.2*cell, 2, 0.5, seed+2.0)-0.5)*2.0*warp*cell
    gx, gy = (X+wx)/cell, (Y+wy)/cell
    ix, iy = np.floor(gx), np.floor(gy)
    acc = np.zeros_like(X)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            cx, cy = ix+dx, iy+dy
            px = cx+0.05+0.9*hsh_np(cx, cy, 51.0+seed); py = cy+0.05+0.9*hsh_np(cx, cy, 52.0+seed)
            acc += np.exp(-np.sqrt((gx-px)**2+(gy-py)**2)/k)
    dmin = -k*np.log(np.maximum(acc, 1e-30))
    c = 1.0-np.clip((dmin-lo)/(hi-lo), 0.0, 1.0)
    return c*c*(3-2*c)


def lowfreq(X, Y, scale=1.0, k=0.0):
    """a smooth deterministic field in [-1, 1] at 300-900 m scales (sums of sines at incommensurate frequencies)"""
    X = X/scale; Y = Y/scale
    a = np.sin(X/430.0+1.3*np.sin(Y/610.0+k))*np.sin(Y/520.0+0.7*np.sin(X/770.0+2*k))
    b = np.sin((X+Y)/890.0+0.5+k)*np.cos((X-Y)/1130.0+1.7)
    return np.clip(0.65*a+0.35*b, -1, 1)


def vertex_normals(X, Y, Z):
    """normals of a grid surface (nr, na) by central differences, pointing up"""
    dXr = np.gradient(X, axis=0); dYr = np.gradient(Y, axis=0); dZr = np.gradient(Z, axis=0)
    dXa = np.gradient(X, axis=1); dYa = np.gradient(Y, axis=1); dZa = np.gradient(Z, axis=1)
    n = np.cross(np.stack([dXr, dYr, dZr], -1), np.stack([dXa, dYa, dZa], -1))
    n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
    n[n[..., 2] < 0] *= -1
    return n


def set_normals(ob, normals):
    me = ob.data
    me.shade_smooth()
    me.normals_split_custom_set_from_vertices([tuple(v) for v in np.asarray(normals, float).reshape(-1, 3)])


# ------------------------------------------------------------------ text
_FONTS = {}
FONT = dict(
    lora='/home/claude/q4/wt/assets/fonts/Lora-SemiBold.ttf',
    hand='/mnt/skills/examples/canvas-design/canvas-fonts/NothingYouCouldDo-Regular.ttf',
    times='/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',
)


def font(key):
    if key not in _FONTS:
        _FONTS[key] = bpy.data.fonts.load(FONT.get(key, key))
    return _FONTS[key]


_EMK = {}


def em_factor(fkey):
    """Blender scales a font so that its head-table yMax - yMin spans the text size (measured: Lora's cap height comes out
    at 0.488 of the size, not 0.70), so the size that gives a true em of E is E x (yMax - yMin)/unitsPerEm"""
    if fkey not in _EMK:
        from fontTools.ttLib import TTFont
        f = TTFont(FONT.get(fkey, fkey))
        hd = f['head']
        _EMK[fkey] = (hd.yMax-hd.yMin)/hd.unitsPerEm
    return _EMK[fkey]


def text_obj(name, body, fkey, em_m, loc, u, v, mat, align_x='CENTER', align_y='CENTER', extrude=0.0, coll=None, offset=0.0):
    """a text object whose font size (em, as the shot plan measures it: the font's units-per-em square) is em_m metres,
    set on the plane spanned by u (reading direction) and v (up), facing u x v (see em_factor)"""
    from mathutils import Matrix, Vector
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.font = font(fkey)
    cu.size = em_m*em_factor(fkey)
    cu.align_x = align_x
    cu.align_y = align_y
    cu.extrude = extrude
    cu.offset = offset
    cu.resolution_u = 6
    ob = bpy.data.objects.new(name, cu)
    (coll or bpy.context.scene.collection).objects.link(ob)
    u = np.asarray(u, float); v = np.asarray(v, float); n = np.cross(u, v)
    ob.matrix_world = Matrix(((u[0], v[0], n[0], loc[0]), (u[1], v[1], n[1], loc[1]), (u[2], v[2], n[2], loc[2]), (0, 0, 0, 1)))
    cu.materials.append(mat)
    return ob


# ------------------------------------------------------------------ world
def world_gradient(stops, name='sky', strength=1.0):
    """background by elevation angle (degrees): stops [(elev_deg, hex), ...], smooth (ease) interpolation"""
    w = bpy.data.worlds.new(name)
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    b = NB(nt)
    tc = b.node('ShaderNodeTexCoord')
    z = b.sep(b.vmath('NORMALIZE', tc.outputs['Generated']))[2]
    el = b.mul(b.math('ARCSINE', b.math('MINIMUM', b.math('MAXIMUM', z, -1.0), 1.0)), 57.29578)
    e0, e1 = stops[0][0], stops[-1][0]
    f = b.maprange(el, e0, e1, 0.0, 1.0)
    ramp = b.node('ShaderNodeValToRGB')
    cr = ramp.color_ramp
    cr.interpolation = 'EASE'
    while len(cr.elements) > 1:
        cr.elements.remove(cr.elements[-1])
    for i, (e, hx) in enumerate(stops):
        el_ = cr.elements[0] if i == 0 else cr.elements.new((e-e0)/(e1-e0))
        el_.position = (e-e0)/(e1-e0)
        el_.color = lin(hx)
    nt.links.new(f, ramp.inputs[0])
    bg = b.node('ShaderNodeBackground')
    nt.links.new(ramp.outputs[0], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    o = b.node('ShaderNodeOutputWorld')
    nt.links.new(bg.outputs[0], o.inputs['Surface'])
    return w


# ------------------------------------------------------------------ render, masks, save
def render_timed(path, warm=True):
    """render the still (cold: scene sync + BVH + render), then again with persistent data (warm: the per-frame cost
    once the static stage is built). Returns dict of seconds."""
    sc = bpy.context.scene
    sc.render.filepath = path
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    t1 = time.time()
    out = dict(cold=round(t1-t0, 2))
    if warm:
        bpy.ops.render.render(write_still=True)
        out['warm'] = round(time.time()-t1, 2)
    return out


def render_mask(path, objs):
    """a black/white mask of the given objects (the must-read text) from the same camera: Workbench, flat, object
    colours, no AA filter beyond the default, for measuring glyph cores and rings on the beauty render"""
    sc = bpy.context.scene
    keep = (sc.render.engine, sc.render.filepath)
    names = set(o.name for o in objs)
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading
    sh.light = 'FLAT'
    sh.color_type = 'OBJECT'
    sh.background_type = 'WORLD'
    sc.display.render_aa = '8'
    sc.world.color = (0, 0, 0)
    old = {}
    for o in sc.objects:
        if o.type in ('MESH', 'FONT', 'CURVE', 'META'):
            old[o.name] = (tuple(o.color), o.hide_render)
            o.color = (1, 1, 1, 1) if o.name in names else (0, 0, 0, 1)
    sc.render.filepath = path
    vt = sc.view_settings.view_transform
    sc.view_settings.view_transform = 'Standard'
    bpy.ops.render.render(write_still=True)
    for o in sc.objects:
        if o.name in old:
            o.color = old[o.name][0]
    sc.render.engine, sc.render.filepath = keep
    sc.view_settings.view_transform = vt


def save_blend(path):
    for _ in range(3):
        bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True, check_existing=False)
    b1 = path+'1'
    if os.path.exists(b1):
        os.remove(b1)
    return os.path.getsize(path)/1e6


def log_json(path, d):
    with open(path, 'w') as f:
        json.dump(d, f, indent=1)


def stroke_obj(name, pts, width, mat, closed=False, coll=None, flat_n=None):
    """a marker or ink stroke along world points: a flat ribbon of the given width (metres) lying in the plane whose
    normal is flat_n (the board's normal), with round caps; emission material (flat ink)"""
    pts = np.asarray(pts, float)
    n = np.asarray(flat_n, float) if flat_n is not None else np.array([1.0, 0, 0])
    V, F = [], []
    m = len(pts)
    if closed:
        pts = np.vstack([pts, pts[:1]]); m += 1
    tang = np.gradient(pts, axis=0)
    tang /= np.maximum(np.linalg.norm(tang, axis=1, keepdims=True), 1e-9)
    side = np.cross(n[None, :], tang)
    side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9)
    for i in range(m):
        V.append(pts[i]-side[i]*width/2); V.append(pts[i]+side[i]*width/2)
    for i in range(m-1):
        F.append((2*i, 2*i+1, 2*i+3, 2*i+2))
    if not closed:                                   # round caps
        for (p, t) in ((pts[0], -tang[0]), (pts[-1], tang[-1])):
            c0 = len(V)
            s_ = np.cross(n, t); s_ /= max(np.linalg.norm(s_), 1e-9)
            ring = [p+(s_*math.cos(a)+t*math.sin(a))*width/2 for a in np.linspace(0, math.pi, 7)]
            V.append(p)
            V += ring
            for k in range(6):
                F.append((c0, c0+1+k, c0+2+k))
    quads = [f for f in F if len(f) == 4]; tris = [f for f in F if len(f) == 3]
    faces = [np.array(quads, np.int32)] + ([np.array(tris, np.int32)] if tris else [])
    return mesh_obj(name, np.array(V), faces, mat=mat, coll=coll)


def disc_obj(name, centres, radii, mat, flat_n=(1.0, 0, 0), seg=16, coll=None):
    n = np.asarray(flat_n, float)
    a = np.cross(n, [0, 0, 1.0]) if abs(n[2]) < 0.9 else np.cross(n, [0, 1.0, 0])
    a /= np.linalg.norm(a); b_ = np.cross(n, a)
    V, T = [], []
    for c, r in zip(centres, radii):
        c0 = len(V)
        V.append(np.asarray(c, float))
        for k in range(seg):
            q = 2*math.pi*k/seg
            V.append(np.asarray(c, float)+(a*math.cos(q)+b_*math.sin(q))*r)
        for k in range(seg):
            T.append((c0, c0+1+k, c0+1+(k+1) % seg))
    return mesh_obj(name, np.array(V), np.array(T, np.int32), mat=mat, coll=coll)


def shaped_text_obj(name, body, font_path, em_m, origin, u, v, mat, align='left', coll=None, index=0):
    """real public text correctly written in any script (Arabic joined right to left, Devanagari with its conjuncts,
    Chinese from a .ttc): shaped by HarfBuzz (boards/shaped.ShapedFont, the animatic's own shaper), its glyph outlines
    filled as a 2D curve (holes by Blender's curve fill), at font size em_m metres (the units-per-em square), baseline
    starting at origin on the plane spanned by u (reading direction) and v (up)"""
    from mathutils import Matrix
    from shapely.geometry import Polygon
    from shapely.affinity import translate
    import shaped
    sf = shaped.ShapedFont(font_path, index)
    glyphs, wem = sf.shape(body)
    x0 = {'left': 0.0, 'center': -wem/2, 'right': -wem}[align]
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '2D'
    cu.fill_mode = 'BOTH'
    cu.resolution_u = 1
    for gid, gx, gy in glyphs:
        g = sf.geom(gid)
        if g is None:
            continue
        g = translate(g, x0+gx, gy)
        polys = [g] if isinstance(g, Polygon) else [p for p in getattr(g, 'geoms', []) if isinstance(p, Polygon)]
        for pg in polys:
            for ring in [pg.exterior]+list(pg.interiors):
                c = np.array(ring.coords[:-1])*em_m
                sp = cu.splines.new('POLY')
                sp.points.add(len(c)-1)
                for k, (x, y) in enumerate(c):
                    sp.points[k].co = (x, y, 0.0, 1.0)
                sp.use_cyclic_u = True
    ob = bpy.data.objects.new(name, cu)
    (coll or bpy.context.scene.collection).objects.link(ob)
    u = np.asarray(u, float); v = np.asarray(v, float); n = np.cross(u, v)
    ob.matrix_world = Matrix(((u[0], v[0], n[0], origin[0]), (u[1], v[1], n[1], origin[1]), (u[2], v[2], n[2], origin[2]), (0, 0, 0, 1)))
    cu.materials.append(mat)
    return ob, wem*em_m


def mat_prelit(name, col, lamp=None, lamp_col='#E8B878', lamp_r=1.6, lamp_k=0.55, amb=0.62, sky=(0.0, 0.0, 1.0), sky_k=0.25,
            down_k=0.30, noise=0.04, alpha=None):
    """a pre-lit surface: ambient + a soft sky term from above + faces that look down shaded; inside, a lamp's warm pool
    falling off with distance (no rays: the bake's equivalent, as the stage)"""
    m, b = new_material(name)
    geo = b.geo()
    N = geo.outputs['Normal']; P = geo.outputs['Position']
    nx, ny, nz = b.sep(N)
    lt = b.add(amb, b.add(b.mul(sky_k, b.math('MAXIMUM', nz, 0.0)), b.mul(down_k, b.math('MINIMUM', nz, 0.0))))
    c = b.cscale(col, lt)
    if noise:
        c = b.cscale(c, b.add(1.0-noise, b.mul(2*noise, b.noise(P, 3.0, detail=2.0))))
    if lamp is not None:
        dl = b.vmath('DISTANCE', P, b.vec(lamp))
        pool = b.math('EXPONENT', b.mul(b.math('POWER', b.math('DIVIDE', dl, lamp_r), 2.0), -1.0))
        c = b.cadd(c, b.cscale(b.cmul(col, lamp_col), b.mul(lamp_k, pool)))
    b.out_emission(c, alpha=alpha)
    return m
