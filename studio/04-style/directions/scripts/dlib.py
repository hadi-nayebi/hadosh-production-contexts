"""Visual directions (04-style/directions): the small shared Blender library for the three direction tests.

Every direction renders the same three hard frames (KF02, KF12, KF20) from the same layout (dlayout.py). This module
holds only plumbing: scene settings, the camera (bearing/pitch/lens, the key-frame convention: 36 mm sensor across
1920 px), numpy -> mesh, numpy -> point cloud (Mesh to Points, radius per point), SDF-union meshes from spheres,
attribute-driven emission materials, the type (sflib's em-true text object), a bloom compositor and a timed render.
Nothing here is random: every position comes from dlayout's fixed hash.
"""
import math
import os
import sys
import time
import json
import numpy as np
import bpy
from mathutils import Matrix, Vector

STUDIO = '/home/claude/q4/wt/studio'
DIR = STUDIO + '/04-style/directions'
sys.path.insert(0, STUDIO + '/04-style/scripts')
import sflib  # noqa: E402  (em_factor, font, text_obj: the bible's type rule)

W, H = 1920, 1080
SENSOR_W = 36.0


def lin(h, a=1.0):
    return sflib.lin(h, a)


def lin3(h):
    return np.array(sflib.lin(h)[:3], np.float32)


# ------------------------------------------------------------------ scene
def scene(name, samples=16, diffuse=0, glossy=0, transparent=8, max_b=None, view='Standard', look='None', exposure=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    sc = bpy.context.scene
    sc.name = name
    r = sc.render
    r.engine = 'CYCLES'
    r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
    r.use_persistent_data = True
    r.dither_intensity = 1.0
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_depth = '8'
    r.threads_mode = 'FIXED'
    r.threads = 4
    cy = sc.cycles
    cy.device = 'CPU'
    cy.samples = samples
    cy.use_adaptive_sampling = False
    cy.use_denoising = True
    cy.denoiser = 'OPENIMAGEDENOISE'
    cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    cy.max_bounces = max_b if max_b is not None else max(2, diffuse + glossy + 1)
    cy.diffuse_bounces = diffuse
    cy.glossy_bounces = glossy
    cy.transmission_bounces = 0
    cy.volume_bounces = 0
    cy.transparent_max_bounces = transparent
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.pixel_filter_type = 'BLACKMAN_HARRIS'
    cy.filter_width = 1.5
    cy.seed = 0
    sc.view_settings.view_transform = view
    sc.view_settings.look = look
    sc.view_settings.exposure = exposure
    sc.display_settings.display_device = 'sRGB'
    return sc


class Cam:
    """bearing (deg, 0 north, 90 east), pitch (deg up), lens (mm on 36 mm across 1920 px)"""

    def __init__(self, pos, bearing, pitch, lens):
        self.pos = np.asarray(pos, float)
        b, p = math.radians(bearing), math.radians(pitch)
        self.bearing, self.pitch, self.lens = bearing, pitch, lens
        self.fwd = np.array([math.sin(b) * math.cos(p), math.cos(b) * math.cos(p), math.sin(p)])
        self.right = np.array([math.cos(b), -math.sin(b), 0.0])
        self.up = np.cross(self.right, self.fwd)
        self.fpx = lens / SENSOR_W * W

    def cam(self, P):
        r = np.asarray(P, float) - self.pos
        return np.stack([r @ self.right, r @ self.up, r @ self.fwd], axis=-1)

    def px(self, P):
        c = self.cam(P)
        z = c[..., 2]
        return W / 2 + c[..., 0] / z * self.fpx, H / 2 - c[..., 1] / z * self.fpx, z

    def ray(self, u, v):
        """world direction through pixel (u, v)"""
        d = self.fwd + (u - W / 2) / self.fpx * self.right - (v - H / 2) / self.fpx * self.up
        return d / np.linalg.norm(d)


def camera(c, clip=(0.05, 4.0e5), dof=None, shift=(0.0, 0.0)):
    cd = bpy.data.cameras.new('cam')
    cd.lens = c.lens
    cd.sensor_fit = 'HORIZONTAL'
    cd.sensor_width = SENSOR_W
    cd.clip_start, cd.clip_end = clip
    cd.shift_x, cd.shift_y = shift
    if dof:
        cd.dof.use_dof = True
        cd.dof.focus_distance = dof[0]
        cd.dof.aperture_fstop = dof[1]
        cd.dof.aperture_blades = 0
    co = bpy.data.objects.new('cam', cd)
    bpy.context.scene.collection.objects.link(co)
    R, U, F, p = c.right, c.up, c.fwd, c.pos
    co.matrix_world = Matrix(((R[0], U[0], -F[0], p[0]), (R[1], U[1], -F[1], p[1]), (R[2], U[2], -F[2], p[2]), (0, 0, 0, 1)))
    bpy.context.scene.camera = co
    return co


def coll(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


# ------------------------------------------------------------------ geometry
def mesh(name, V, F, mat=None, smooth=False, pattrs=None, fattrs=None, c=None):
    """V (n,3), F: list of index lists or (m,k) array. pattrs/fattrs: {name: array (n,) or (n,3)/(n,4)}"""
    V = np.asarray(V, np.float32)
    me = bpy.data.meshes.new(name)
    if isinstance(F, np.ndarray) and F.ndim == 2:
        k = F.shape[1]
        me.vertices.add(len(V))
        me.vertices.foreach_set('co', V.ravel())
        me.loops.add(F.size)
        me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel())
        me.polygons.add(len(F))
        me.polygons.foreach_set('loop_start', (np.arange(len(F)) * k).astype(np.int32))
        me.update(calc_edges=True)
    else:
        me.from_pydata(V.tolist(), [], [list(f) for f in F])
    for d, dom in ((pattrs, 'POINT'), (fattrs, 'FACE')):
        for k_, a in (d or {}).items():
            a = np.asarray(a, np.float32)
            if a.ndim == 1:
                at = me.attributes.new(k_, 'FLOAT', dom)
                at.data.foreach_set('value', a)
            else:
                if a.shape[1] == 3:
                    a = np.concatenate([a, np.ones((len(a), 1), np.float32)], axis=1)
                at = me.attributes.new(k_, 'FLOAT_COLOR', dom)
                at.data.foreach_set('color', a.ravel())
    if smooth:
        me.shade_smooth()
    if mat:
        me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    (c or bpy.context.scene.collection).objects.link(ob)
    return ob


def points(name, P, R, mat, attrs=None, c=None):
    """a point cloud (rendered as spheres in Cycles): Mesh to Points with a per-point radius; attrs ride along"""
    P = np.asarray(P, np.float32)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(P))
    me.vertices.foreach_set('co', P.ravel())
    a = me.attributes.new('rad', 'FLOAT', 'POINT')
    a.data.foreach_set('value', np.broadcast_to(np.asarray(R, np.float32), (len(P),)).copy())
    for k_, v in (attrs or {}).items():
        v = np.asarray(v, np.float32)
        if v.ndim == 1:
            at = me.attributes.new(k_, 'FLOAT', 'POINT')
            at.data.foreach_set('value', v)
        else:
            if v.shape[1] == 3:
                v = np.concatenate([v, np.ones((len(v), 1), np.float32)], axis=1)
            at = me.attributes.new(k_, 'FLOAT_COLOR', 'POINT')
            at.data.foreach_set('color', v.ravel())
    ob = bpy.data.objects.new(name, me)
    (c or bpy.context.scene.collection).objects.link(ob)
    # one group per material: a point cloud made by Mesh to Points carries no material of its own (measured: the
    # object's slot is ignored and the points render with the default grey), so Set Material names it
    gname = 'to_points_' + mat.name
    ng = bpy.data.node_groups.get(gname)
    if ng is None:
        ng = bpy.data.node_groups.new(gname, 'GeometryNodeTree')
        ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
        ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
        gi = ng.nodes.new('NodeGroupInput'); go = ng.nodes.new('NodeGroupOutput')
        na = ng.nodes.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs['Name'].default_value = 'rad'
        mp = ng.nodes.new('GeometryNodeMeshToPoints')
        ng.links.new(gi.outputs[0], mp.inputs['Mesh'])
        ng.links.new(na.outputs[0], mp.inputs['Radius'])
        sm = ng.nodes.new('GeometryNodeSetMaterial')
        sm.inputs['Material'].default_value = mat
        ng.links.new(mp.outputs[0], sm.inputs['Geometry'])
        ng.links.new(sm.outputs[0], go.inputs[0])
    mod = ob.modifiers.new('pts', 'NODES')
    mod.node_group = ng
    ob.data.materials.append(mat)
    return ob


def sdf_union(name, S, voxel, fillet=2, zcut=None, mat=None, c=None, smooth=True):
    """spheres S (n,4: x y z r) -> one closed smooth mesh (OpenVDB SDF union through Geometry Nodes), applied.
    zcut: keep only z >= zcut (a flat condensation base, used by clouds)."""
    S = np.asarray(S, float)
    me = bpy.data.meshes.new(name + '_src')
    me.from_pydata([tuple(p) for p in S[:, :3]], [], [])
    a = me.attributes.new('r', 'FLOAT', 'POINT')
    a.data.foreach_set('value', S[:, 3].astype(np.float32))
    ob = bpy.data.objects.new(name, me)
    (c or bpy.context.scene.collection).objects.link(ob)
    ng = bpy.data.node_groups.new('sdf_' + name, 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    na = N.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs['Name'].default_value = 'r'
    mp = N.new('GeometryNodeMeshToPoints')
    ng.links.new(gi.outputs[0], mp.inputs['Mesh']); ng.links.new(na.outputs[0], mp.inputs['Radius'])
    sd = N.new('GeometryNodePointsToSDFGrid'); sd.inputs['Voxel Size'].default_value = voxel
    ng.links.new(mp.outputs[0], sd.inputs['Points'])
    na2 = N.new('GeometryNodeInputNamedAttribute'); na2.data_type = 'FLOAT'; na2.inputs['Name'].default_value = 'r'
    ng.links.new(na2.outputs[0], sd.inputs['Radius'])
    g = sd.outputs[0]
    if fillet:
        fl = N.new('GeometryNodeSDFGridFillet'); fl.inputs['Iterations'].default_value = fillet
        ng.links.new(g, fl.inputs['Grid']); g = fl.outputs[0]
    if zcut is not None:
        lo = S[:, :3] - S[:, 3:4]; hi = S[:, :3] + S[:, 3:4]
        lo = lo.min(0) - 10 * voxel; hi = hi.max(0) + 10 * voxel
        cb = N.new('GeometryNodeMeshCube')
        sz = (hi[0] - lo[0], hi[1] - lo[1], hi[2] - zcut)
        cb.inputs['Size'].default_value = sz
        tf = N.new('GeometryNodeTransform')
        tf.inputs['Translation'].default_value = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, zcut + sz[2] / 2)
        ng.links.new(cb.outputs[0], tf.inputs['Geometry'])
        ms = N.new('GeometryNodeMeshToSDFGrid'); ms.inputs['Voxel Size'].default_value = voxel
        ms.inputs['Band Width'].default_value = 3
        ng.links.new(tf.outputs[0], ms.inputs['Mesh'])
        bo = N.new('GeometryNodeSDFGridBoolean'); bo.operation = 'INTERSECT'
        ng.links.new(g, bo.inputs[1]); ng.links.new(ms.outputs[0], bo.inputs[1])
        g = bo.outputs[0]
    gm = N.new('GeometryNodeGridToMesh')
    gm.inputs['Threshold'].default_value = 0.0
    ng.links.new(g, gm.inputs['Grid']); ng.links.new(gm.outputs[0], go.inputs[0])
    mod = ob.modifiers.new('sdf', 'NODES'); mod.node_group = ng
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    m2 = bpy.data.meshes.new_from_object(ev)
    ob.modifiers.clear()
    old = ob.data
    ob.data = m2
    bpy.data.meshes.remove(old)
    bpy.data.node_groups.remove(ng)
    m2.name = name
    m2.materials.clear()        # Grid to Mesh leaves one empty slot: faces on slot 0 would render the default grey
    if smooth:
        m2.shade_smooth()
    if mat:
        m2.materials.append(mat)
    return ob


def mesh_arrays(ob):
    me = ob.data
    V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
    me.calc_loop_triangles() if hasattr(me, 'calc_loop_triangles') else None
    T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3)
    Nn = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get('normal', Nn)
    return V, T, Nn.reshape(-1, 3)


def set_pattr(ob, name, a):
    me = ob.data
    a = np.asarray(a, np.float32)
    if a.ndim == 1:
        at = me.attributes.new(name, 'FLOAT', 'POINT'); at.data.foreach_set('value', a)
    else:
        if a.shape[1] == 3:
            a = np.concatenate([a, np.ones((len(a), 1), np.float32)], axis=1)
        at = me.attributes.new(name, 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', a.ravel())


def sample_triangles(V, T, density, seed=0, max_n=None):
    """deterministic area-proportional surface sampling: n_i = floor(area*density + frac hash); barycentric points from
    a fixed low-discrepancy sequence (R2). Returns points, triangle index."""
    A = V[T[:, 1]] - V[T[:, 0]]; B = V[T[:, 2]] - V[T[:, 0]]
    area = 0.5 * np.linalg.norm(np.cross(A, B), axis=1)
    want = area * density
    frac = (np.sin(np.arange(len(T)) * 12.9898 + seed * 78.233) * 43758.5453) % 1.0
    n = np.floor(want + frac).astype(np.int64)
    tot = int(n.sum())
    tri = np.repeat(np.arange(len(T)), n)
    k = np.arange(tot)
    g = 1.32471795724474602596
    u = (0.5 + k / g) % 1.0
    v = (0.5 + k / (g * g)) % 1.0
    flip = u + v > 1
    u[flip], v[flip] = 1 - u[flip], 1 - v[flip]
    P = V[T[tri, 0]] + A[tri] * u[:, None] + B[tri] * v[:, None]
    return P, tri


# ------------------------------------------------------------------ materials
def nodes(m):
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    return nt


def mat_emit(name, col, strength=1.0):
    m = bpy.data.materials.new(name)
    nt = nodes(m)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = lin(col) if isinstance(col, str) else tuple(col) + (1,)
    e.inputs['Strength'].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs['Surface'])
    return m


def mat_attr_emit(name, attr='col', strength=1.0, kind='GEOMETRY'):
    """emission whose colour is a per-point/per-face attribute (pre-lit: the light is computed in numpy)"""
    m = bpy.data.materials.new(name)
    nt = nodes(m)
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = attr; at.attribute_type = kind
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = strength
    nt.links.new(at.outputs['Color'], e.inputs['Color'])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs['Surface'])
    return m


def world_color(col, strength=1.0):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = lin(col) if isinstance(col, str) else col
    bg.inputs['Strength'].default_value = strength
    return w


def world_gradient(stops, strength=1.0, az=None):
    """sky by elevation (deg) [(elev, hex)]; az=(bearing_deg, width_deg, hex, k) adds a warm afterglow lobe toward a bearing"""
    w = bpy.data.worlds.new('sky'); bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nm = nt.nodes.new('ShaderNodeVectorMath'); nm.operation = 'NORMALIZE'
    nt.links.new(tc.outputs['Generated'], nm.inputs[0])
    sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(nm.outputs[0], sp.inputs[0])
    asn = nt.nodes.new('ShaderNodeMath'); asn.operation = 'ARCSINE'; nt.links.new(sp.outputs[2], asn.inputs[0])
    deg = nt.nodes.new('ShaderNodeMath'); deg.operation = 'MULTIPLY'; deg.inputs[1].default_value = 57.29578
    nt.links.new(asn.outputs[0], deg.inputs[0])
    e0, e1 = stops[0][0], stops[-1][0]
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = e0; mr.inputs[2].default_value = e1
    nt.links.new(deg.outputs[0], mr.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); cr = ramp.color_ramp; cr.interpolation = 'B_SPLINE'
    cr.elements[0].position = 0.0; cr.elements[0].color = lin(stops[0][1])
    cr.elements[1].position = 1.0; cr.elements[1].color = lin(stops[-1][1])
    for e, hx in stops[1:-1]:
        el = cr.elements.new((e - e0) / (e1 - e0)); el.color = lin(hx)
    nt.links.new(mr.outputs[0], ramp.inputs[0])
    col = ramp.outputs[0]
    if az:
        b, wd, hx, k = az
        bx, by = math.sin(math.radians(b)), math.cos(math.radians(b))
        dp = nt.nodes.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'
        dp.inputs[1].default_value = (bx, by, 0.0)
        nt.links.new(nm.outputs[0], dp.inputs[0])
        # lobe: cos of the horizontal angle, sharpened, faded with elevation
        pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.use_clamp = True
        cl = nt.nodes.new('ShaderNodeMath'); cl.operation = 'MAXIMUM'; cl.inputs[1].default_value = 0.0
        nt.links.new(dp.outputs['Value'], cl.inputs[0]); nt.links.new(cl.outputs[0], pw.inputs[0])
        pw.inputs[1].default_value = wd
        el = nt.nodes.new('ShaderNodeMapRange'); el.inputs[1].default_value = 0.0; el.inputs[2].default_value = 22.0
        el.inputs[3].default_value = 1.0; el.inputs[4].default_value = 0.0
        nt.links.new(deg.outputs[0], el.inputs[0])
        mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
        nt.links.new(pw.outputs[0], mu.inputs[0]); nt.links.new(el.outputs[0], mu.inputs[1])
        mu2 = nt.nodes.new('ShaderNodeMath'); mu2.operation = 'MULTIPLY'; mu2.inputs[1].default_value = k
        nt.links.new(mu.outputs[0], mu2.inputs[0])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'
        nt.links.new(mu2.outputs[0], mx.inputs[0]); nt.links.new(col, mx.inputs[6]); mx.inputs[7].default_value = lin(hx)
        col = mx.outputs[2]
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = strength
    nt.links.new(col, bg.inputs['Color'])
    o = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0], o.inputs['Surface'])
    return w


# ------------------------------------------------------------------ type
def text(name, body, em_m, loc, u, v, mat, fkey='lora', align_x='CENTER', align_y='CENTER', c=None):
    return sflib.text_obj(name, body, fkey, em_m, loc, u, v, mat, align_x=align_x, align_y=align_y, coll=c)


def em_px(c, loc, em_m):
    """true em in px of text at loc facing the camera (depth along the view axis)"""
    z = c.cam(loc)[2]
    return em_m * c.fpx / z


def em_for(c, loc, px):
    return px * c.cam(loc)[2] / c.fpx


def facing(c, loc):
    """u (reading direction) and v (up) of a text plane at loc facing the camera, upright"""
    d = c.pos - np.asarray(loc, float)
    d[2] = 0
    d /= np.linalg.norm(d)
    u = np.array([d[1], -d[0], 0.0])        # right as seen from the camera
    u = -u if np.dot(u, c.right) < 0 else u
    return u, np.array([0.0, 0.0, 1.0])


# ------------------------------------------------------------------ compositor (all in Blender)
def bloom(threshold=0.8, size=6, mix=0.0, quality='HIGH', glare='BLOOM', strength=1.0):
    sc = bpy.context.scene
    ng = bpy.data.node_groups.new('comp', 'CompositorNodeTree')
    sc.compositing_node_group = ng
    rl = ng.nodes.new('CompositorNodeRLayers')
    gl = ng.nodes.new('CompositorNodeGlare')
    for k, v in (('Type', glare), ('Quality', quality)):
        if k in gl.inputs:
            gl.inputs[k].default_value = v.title() if k == 'Type' else v.title()
    try:
        gl.glare_type = glare
        gl.quality = quality
    except Exception:
        pass
    for k, v in (('Threshold', threshold), ('Size', size), ('Strength', strength)):
        if k in gl.inputs:
            gl.inputs[k].default_value = v
    ng.links.new(rl.outputs['Image'], gl.inputs['Image'])
    out = ng.nodes.new('NodeGroupOutput')
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    ng.links.new(gl.outputs[0], out.inputs[0])
    return ng


# ------------------------------------------------------------------ render
def render(path, twice=False):
    sc = bpy.context.scene
    sc.render.filepath = path
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    out = dict(cold=round(time.time() - t0, 1))
    if twice:
        t1 = time.time()
        bpy.ops.render.render(write_still=True)
        out['warm'] = round(time.time() - t1, 1)
    return out


def save_blend(path):
    for img in bpy.data.images:
        pass
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    b1 = path + '1'
    if os.path.exists(b1):
        os.remove(b1)


def log(path, d):
    old = {}
    if os.path.exists(path):
        old = json.load(open(path))
    old.update(d)
    json.dump(old, open(path, 'w'), indent=1)
