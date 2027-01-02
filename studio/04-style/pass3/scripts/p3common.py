"""Pass 3 shared helpers: characters and sets rendered in ONE scene with one paint system.

  * two view layers: 'env' (the set; characters excluded) and 'chars' (characters; the set is a holdout, so window
    frames and railings cut the people correctly; no sky)
  * comp: the set's own comp (reflections, glow) -> Kuwahara 4; characters -> Kuwahara 3 -> alpha over; then the
    canvas tooth over everything (env_common.paint_finish with size 0)
  * characters appended from characters/blend (or P3_BLEND_OUT while iterating); their CharPaint materials read the
    scene rig set by env_paint.set_char_rig
No random generator anywhere: every variation is a written rule."""
import math
import os
import sys
import time
import json

STUDIO = '/home/claude/q4/wt/studio'
ENVS = STUDIO + '/04-style/environment/scripts'
CHS = STUDIO + '/04-style/characters/scripts'
P3 = STUDIO + '/04-style/pass3'
for p in (ENVS, CHS, P3 + '/scripts'):
    if p not in sys.path:
        sys.path.insert(0, p)
import bpy  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402
import env_common as E  # noqa: E402
import env_paint as EP  # noqa: E402

BAKE = P3 + '/bake'
FRAMES = P3 + '/frames'
os.makedirs(BAKE, exist_ok=True)
os.makedirs(FRAMES, exist_ok=True)
CHAR_BLEND = os.environ.get('P3_BLEND_OUT') or STUDIO + '/04-style/characters/blend'


def append_char(name, coll_parent=None):
    path = os.path.join(CHAR_BLEND, name + '.blend')
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.collections = ['CH_' + name]
    coll = dst.collections[0]
    (coll_parent or bpy.context.scene.collection).children.link(coll)
    rig = bpy.data.objects[name + '_rig']
    return rig, coll


def layers(sc, chars_coll_name='CHARS', env_coll_name='ENV'):
    """rename the first layer 'env' and add 'chars'. Collections: ENV (set) and CHARS (people) under the scene."""
    vl_env = sc.view_layers[0]
    vl_env.name = 'env'
    vl_ch = sc.view_layers.get('chars') or sc.view_layers.new('chars')
    vl_env.layer_collection.children[chars_coll_name].exclude = True
    vl_ch.layer_collection.children[env_coll_name].holdout = True
    vl_ch.use_sky = False
    vl_env.use_pass_object_index = True
    return vl_env, vl_ch


def into(coll, objs):
    for o in objs:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o)


def collect_new(before, coll, skip=()):
    """move every object created since `before` (a set of names) into coll"""
    for o in list(bpy.data.objects):
        if o.name in before or o.name in skip:
            continue
        if any(c.name.startswith('CH_') for c in o.users_collection):
            continue
        if o.type == 'CAMERA':
            continue
        into(coll, [o])


def char_comp(ng, env_out, env_kw=4.0, ch_kw=3.0, canvas=0.35):
    """env_out: the set's comp result before any finish. Returns the final socket."""
    N, L = ng.nodes, ng.links.new
    e = E.kuwahara(ng, env_out, env_kw) if env_kw > 0 else env_out
    rl = N.new('CompositorNodeRLayers'); rl.layer = 'chars'
    c = E.kuwahara(ng, rl.outputs['Image'], ch_kw) if ch_kw > 0 else rl.outputs['Image']
    ao = N.new('CompositorNodeAlphaOver')
    L(e, ao.inputs['Background']); L(c, ao.inputs['Foreground'])
    return E.paint_finish(ng, ao.outputs['Image'], size=0.0, canvas=canvas)


def simple_comp(sc, env_kw=4.0, ch_kw=3.0, glow=True):
    """a set without reflections: env layer -> fog glow -> Kuwahara; chars over; canvas"""
    ng = E.comp_tree(sc)
    N, L = ng.nodes, ng.links.new
    rl = N.new('CompositorNodeRLayers'); rl.layer = 'env'
    out = rl.outputs['Image']
    if glow:
        fg = N.new('CompositorNodeGlare'); fg.inputs['Type'].default_value = 'Fog Glow'
        fg.inputs['Threshold'].default_value = 0.85; fg.inputs['Size'].default_value = 7
        fg.inputs['Strength'].default_value = 0.8
        L(out, fg.inputs['Image']); out = fg.outputs['Image']
    fin = char_comp(ng, out, env_kw, ch_kw)
    go = N.new('NodeGroupOutput'); L(fin, go.inputs[0])
    return ng


def timed_render(path, label):
    """wall time, cpu time / 4 and the 1-minute load before and after"""
    import resource
    sc = bpy.context.scene
    sc.render.filepath = path
    l0 = os.getloadavg()[0]
    c0 = resource.getrusage(resource.RUSAGE_SELF)
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t0
    c1 = resource.getrusage(resource.RUSAGE_SELF)
    cpu = (c1.ru_utime - c0.ru_utime) + (c1.ru_stime - c0.ru_stime)
    l1 = os.getloadavg()[0]
    rec = dict(label=label, wall_s=round(dt, 2), cpu4_s=round(cpu / 4.0, 2), load_before=round(l0, 2),
               load_after=round(l1, 2), res='%dx%d@%d%%' % (sc.render.resolution_x, sc.render.resolution_y,
                                                          sc.render.resolution_percentage),
               spp=sc.cycles.samples, when=time.strftime('%Y-%m-%d %H:%M:%S'))
    print('P3RENDER', json.dumps(rec), flush=True)
    tj = os.path.join(BAKE, 'times.json')
    d = json.load(open(tj)) if os.path.exists(tj) else {}
    d[label] = rec
    json.dump(d, open(tj, 'w'), indent=1)
    return dt


def look(cam_ob, pos, target, lens):
    cam_ob.location = pos
    d = Vector(target) - Vector(pos)
    cam_ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam_ob.data.lens = lens
    cam_ob.data.sensor_width = 36.0


def new_cam(pos, target, lens, name='P3Cam'):
    cd = bpy.data.cameras.new(name)
    cd.clip_start = 0.05
    cd.clip_end = 4.0e5
    ob = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(ob)
    look(ob, pos, target, lens)
    bpy.context.scene.camera = ob
    return ob


def proj(sc, cam, p):
    from bpy_extras.object_utils import world_to_camera_view
    v = world_to_camera_view(sc, cam, Vector(p))
    return v.x * sc.render.resolution_x, (1 - v.y) * sc.render.resolution_y, v.z


def head_px(sc, cam, name):
    """crown (hair top) to chin, in pixels, at the evaluated pose. The chin is the lowest rest-pose head vertex in
    the front 35 % of the head's depth (so the neck below and behind it is not counted); subdivision keeps the
    original vertices first, so the same indices are read from the evaluated mesh."""
    import numpy as np
    dg = bpy.context.evaluated_depsgraph_get()
    hd = bpy.data.objects[name + '_head']
    V = np.array([v.co[:] for v in hd.data.vertices])
    ymin, ymax = V[:, 1].min(), V[:, 1].max()
    front = np.where(V[:, 1] < ymin + 0.35 * (ymax - ymin))[0]
    chin_i = int(front[np.argmin(V[front, 2])])
    e = hd.evaluated_get(dg)
    me = e.to_mesh()
    chin = proj(sc, cam, e.matrix_world @ me.vertices[chin_i].co)[1]
    top = min(proj(sc, cam, e.matrix_world @ v.co)[1] for v in me.vertices)
    e.to_mesh_clear()
    hr = bpy.data.objects.get(name + '_hair')
    if hr is not None:
        e = hr.evaluated_get(dg); me = e.to_mesh()
        top = min(top, min(proj(sc, cam, e.matrix_world @ v.co)[1] for v in me.vertices))
        e.to_mesh_clear()
    return chin - top, top, chin
