"""The render rule's moving test (review-bible-v1 section 3, condition c): one shot, timed per frame.

2 s at 30 fps, 1920x1080, the film's settings: the static set baked to UV lightmaps (bbake.py), the deck over the
city drifting (3 m/s) and churning (a slow displacement of its near band), her walking toward the camera with her
phone (12 walk phases as shape keys), foot contact-shadow decals, a shadow probe on her (baked set ray-cast toward the
key per frame), the word rising from her phone on its own view layer at 64 spp, motion blur (shutter 0.5), the
words layer composited over the picture with the paper grain. Each frame is rendered on its own and timed (wall and
CPU), including the per-frame scene update.

usage: python3.13 mt_test.py OUTDIR [--frames 60] [--res 1920 1080] [--start 1] [--still F] [--save]
"""
import sys, os, math, time, json, argparse, resource
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Vector
import blib
import bbake
import cloud2
import corner
import bpeople
from blib import BP

ap = argparse.ArgumentParser()
ap.add_argument('outdir')
ap.add_argument('--frames', type=int, default=60)
ap.add_argument('--res', type=int, nargs=2, default=(1920, 1080))
ap.add_argument('--still', type=int, default=0)
ap.add_argument('--no-blur', action='store_true')
ap.add_argument('--no-churn', action='store_true')
ap.add_argument('--texel', type=float, default=0.015)
ap.add_argument('--save', action='store_true')
ap.add_argument('--bake-from', default='')
ap.add_argument('--tmax', type=int, default=12)
ap.add_argument('--opaque-cloud', action='store_true')
ap.add_argument('--no-words', action='store_true')
ap.add_argument('--spp', type=int, default=16)
ap.add_argument('--words-spp', type=int, default=64)
ap.add_argument('--no-deck', action='store_true')
ap.add_argument('--tag', default='')
ap.add_argument('--ablate', type=int, default=0)
a = ap.parse_args([x for x in sys.argv[1:] if x != '--'])
OUT = a.outdir
os.makedirs(OUT+'/frames', exist_ok=True)
os.makedirs(OUT+'/bake', exist_ok=True)
LOG = open(OUT+'/log.txt', 'a')


def log(*x):
    s = ' '.join(str(v) for v in x)
    print(s, flush=True)
    LOG.write(s+'\n'); LOG.flush()


def cpu():
    r = resource.getrusage(resource.RUSAGE_SELF)
    return r.ru_utime+r.ru_stime


T0 = time.time(); C0 = cpu()
look = blib.LOOK_DUSK2
sc = blib.new_scene('mt', 'cycles', a.res[0], a.res[1])
blib.set_engine(sc, 'paint', spp=a.spp)
sc.cycles.transparent_max_bounces = a.tmax
sc.render.fps = 30
sc.frame_start, sc.frame_end = 1, a.frames
blib.sky_world(blib.SKY_DUSK_W, blib.SKY_DUSK_E, light_k=0.0, west=(-0.86, -0.38))
FPS = 30.0
N = a.frames


def lerp(p, q, t):
    return tuple(p[i]+(q[i]-p[i])*t for i in range(3))


def ease(t):
    return t*t*(3-2*t)


# ---------------------------------------------------------------- camera: a slow push-in and pan with her
CAM0, CAM1 = (3.05, -9.2, 1.42), (3.25, -8.1, 1.52)
AIM0, AIM1 = (1.4, 20.0, 7.6), (0.6, 20.0, 8.0)
cam = blib.camera(CAM0, AIM0, focal=24.0)

# ---------------------------------------------------------------- the static set, baked
G, live, looks = corner.build_set(look)
tb = time.time(); cb = cpu()
if a.bake_from:
    baked = bbake.load_groups(G, look, a.bake_from, looks=looks, log=log); bst = {}
else:
    kl = corner.key_lamp(look)
    baked, bst = bbake.bake_groups(G, look, texel=a.texel, outdir=OUT+'/bake', log=log, looks=looks,
                                   texels=dict(farbank=max(0.12, a.texel), trees=max(0.03, a.texel)))
    bpy.data.objects.remove(kl)
log('BAKE total wall', round(time.time()-tb, 1), 's cpu', round(cpu()-cb, 1), 's', json.dumps(bst, default=float))
json.dump(bst, open(OUT+'/bake_stats.json', 'w'), indent=1, default=float)

# ---------------------------------------------------------------- the deck over the city (built after the bake: casts nothing)
tdk = time.time()
pools = [(-300.0, 1250.0, 150.0), (380.0, 1700.0, 120.0), (-80.0, 2350.0, 170.0)]
if a.opaque_cloud:
    os.environ['CLOUD_OPAQUE'] = '1'
deck, dst = cloud2.build_deck(np.array(CAM0), -7000.0, 7000.0, 250.0, 16000.0, pools_at=pools) if not a.no_deck else ([], [])
log('DECK', round(time.time()-tdk, 1), 's', json.dumps(dst, default=float))
drift = np.array([2.6, 1.5, 0.0])          # 3 m/s toward the north-east, with the wind
for ob in deck:
    ob.location = (0, 0, 0)
    ob.keyframe_insert('location', frame=1)
    ob.location = tuple(drift*(N-1)/FPS)
    ob.keyframe_insert('location', frame=N)
    for fc in ob.animation_data.action.fcurves if hasattr(ob.animation_data.action, 'fcurves') else []:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
if not a.no_churn:
    # churn: a slow displacement of the near band along its own normals, its pattern drifting 1.2 m/s (deterministic)
    tex = bpy.data.textures.new('churn', 'CLOUDS')
    tex.noise_scale = 120.0
    tex.noise_depth = 1
    emp = bpy.data.objects.new('churn_space', None); sc.collection.objects.link(emp)
    emp.location = (0, 0, 0); emp.keyframe_insert('location', frame=1)
    emp.location = (0, 1.2*(N-1)/FPS, 0.6*(N-1)/FPS); emp.keyframe_insert('location', frame=N)
    for ob in deck[:1]:
        md = ob.modifiers.new('churn', 'DISPLACE')
        md.texture = tex
        md.texture_coords = 'OBJECT'
        md.texture_coords_object = emp
        md.strength = 5.0
        md.mid_level = 0.5

# ---------------------------------------------------------------- her, walking (12 phases as shape keys)
plook = dict(look, keyvis=True, keyvis_kind='OBJECT', ao_samples=4)
SPEED = 0.9
PERIOD = 1.40
P0 = np.array([4.10, 1.10, 0.14])
NPH = 12
tw = time.time()
base_objs = bpeople.person('her', bpeople.walk_pose(0.0), 'curious', origin=(0, 0, 0), yaw_deg=0.0, mode='paint', look=plook, tag='her')
root = base_objs[0]
parts = [o for o in base_objs[1:] if o.type == 'MESH']
for o in parts:
    o.shape_key_add(name='Basis')
for k in range(NPH):
    tmp = bpeople.person('her', bpeople.walk_pose(2*math.pi*k/NPH), 'curious', origin=(0, 0, 0), yaw_deg=0.0, mode='paint', look=plook, tag=f'tmp{k}')
    tm = {o.name.replace(f'tmp{k}', 'her'): o for o in tmp[1:] if o.type == 'MESH'}
    for o in parts:
        src = tm[o.name]
        sk = o.shape_key_add(name=f'ph{k}')
        co = np.empty(len(src.data.vertices)*3, np.float32); src.data.vertices.foreach_get('co', co)
        sk.data.foreach_set('co', co)
    for o in tmp:
        bpy.data.objects.remove(o)


def phase_at(f):
    return 2*math.pi*((f-1)/FPS)/PERIOD


for f in range(1, N+1):
    ph = phase_at(f) % (2*math.pi)
    x = ph/(2*math.pi)*NPH
    k0 = int(math.floor(x)) % NPH
    t = x-math.floor(x)
    for o in parts:
        for k in range(NPH):
            w = (1-t) if k == k0 else (t if k == (k0+1) % NPH else 0.0)
            kb = o.data.shape_keys.key_blocks[f'ph{k}']
            kb.value = w
            kb.keyframe_insert('value', frame=f)
    hu = 1.66/5.0
    pos = P0 + np.array([0.0, -SPEED*(f-1)/FPS, 0.012*math.cos(2*ph)])
    root.location = tuple(pos)
    root.keyframe_insert('location', frame=f)
log('WALK', NPH, 'phases', round(time.time()-tw, 1), 's')

# contact shadows: a soft decal under each foot (Transparent BSDF multiplies what is under it: 22 % darker at the
# centre), keyframed with the foot targets; a fainter, wider one under the whole figure
from sflib import new_material


def decal_mat(name, dark):
    m, b = new_material(name)
    tc = b.node('ShaderNodeTexCoord')
    g = b.node('ShaderNodeTexGradient', gradient_type='SPHERICAL')
    b._set(g.inputs['Vector'], tc.outputs['Object'])
    f = b.smooth(0.0, 1.0, g.outputs['Fac'])
    k = b.sub(1.0, b.mul(f, dark))
    tr = b.node('ShaderNodeBsdfTransparent')
    occ = blib.L(look['occl'])
    tint = b.mix(f, (1.0, 1.0, 1.0, 1.0), (occ[0]*0.6+0.4, occ[1]*0.6+0.4, occ[2]*0.6+0.4, 1.0))
    b._set(tr.inputs['Color'], b.cscale(tint, k))
    o = b.node('ShaderNodeOutputMaterial', target='ALL')
    b.nt.links.new(tr.outputs[0], o.inputs['Surface'])
    return m


md_foot = decal_mat('decal_foot', 0.24)
md_body = decal_mat('decal_body', 0.14)
import bgeo
decals = []
for nm, sx, sy, mt in (('foot_l', 0.17, 0.26, md_foot), ('foot_r', 0.17, 0.26, md_foot), ('body', 0.55, 0.45, md_body)):
    acc = bgeo.Acc(); acc.quad((-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0))
    d = acc.build('decal_'+nm, mt)
    d.scale = (sx, sy, 1.0)
    d.visible_shadow = False
    decals.append(d)
hu = 1.66/5.0
for f in range(1, N+1):
    ph = phase_at(f)
    P = bpeople.walk_pose(ph)
    rl = np.array(root.matrix_world.translation) if False else None
    pos = P0 + np.array([0.0, -SPEED*(f-1)/FPS, 0.0])
    for d, (fx, fy, fz) in zip(decals[:2], P['feet']):
        lift = fz/0.22
        d.location = (pos[0]+fx*hu, pos[1]+fy*hu-0.17*hu, 0.146)
        s = 1.0 + 0.6*lift
        d.scale = (0.17*s, 0.26*s, 1.0)
        d.keyframe_insert('location', frame=f); d.keyframe_insert('scale', frame=f)
    decals[2].location = (pos[0], pos[1]-0.05, 0.145)
    decals[2].keyframe_insert('location', frame=f)

# the shadow probe: the baked set ray-cast from her chest toward the key (10 deg cone, 9 rays), keyframed on her parts
dg = bpy.context.evaluated_depsgraph_get()
kd = Vector(look['key_dir']).normalized()
cone = []
for i in range(9):
    a_ = 2*math.pi*i/9
    rr = math.radians(5.0)*(0.0 if i == 0 else 1.0)
    t1 = kd.orthogonal().normalized(); t2 = kd.cross(t1)
    cone.append((kd + t1*math.tan(rr)*math.cos(a_) + t2*math.tan(rr)*math.sin(a_)).normalized())
for o in parts:
    o['keyvis'] = 1.0
for f in range(1, N+1):
    pos = P0 + np.array([0.0, -SPEED*(f-1)/FPS, 1.15])
    vis = 0.0
    for dvec in cone:
        hit = sc.ray_cast(dg, Vector(pos)+dvec*0.4, dvec, distance=400.0)[0]
        vis += 0.0 if hit else 1.0
    vis /= len(cone)
    for o in parts:
        o['keyvis'] = vis
        o.keyframe_insert('["keyvis"]', frame=f)
log('PROBE first', parts[0]['keyvis'])

# ---------------------------------------------------------------- the word, rising from her phone (its own layer)
wc = bpy.data.collections.new('words'); sc.collection.children.link(wc)
from sflib import text_obj
wm = blib.mat_emit('word', BP['cream_light'])
EM = 0.46
text_obj('word', 'is it open?', 'lora', EM, (0, 0, 0), (1, 0, 0), (0, 0, 1), wm, coll=wc)
wo = bpy.data.objects['word']
for f in range(1, N+1):
    t = (f-1)/max(1, N-1)
    pos = P0 + np.array([0.0, -SPEED*(f-1)/FPS, 0.0])
    phone = pos + np.array([-0.10, -0.34, 1.02])
    rise = np.array([-2.3*ease(t), 0.0, 0.55 + 1.15*t])
    p = phone + rise
    wo.location = tuple(p)
    cl = Vector(lerp(CAM0, CAM1, ease(t)))
    dvec = (cl - Vector(p)); dvec.z = 0.0
    wo.rotation_euler = (math.radians(90), 0.0, math.atan2(dvec.y, dvec.x) + math.pi/2)
    wo.keyframe_insert('location', frame=f); wo.keyframe_insert('rotation_euler', frame=f)
    s = min(1.0, 0.35+0.65*ease(min(1.0, t*3.0)))          # it unfolds out of the phone over the first 0.7 s
    wo.scale = (s, s, s); wo.keyframe_insert('scale', frame=f)

# camera keys
for f in range(1, N+1):
    t = ease((f-1)/max(1, N-1))
    cam.location = lerp(CAM0, CAM1, t)
    d = Vector(lerp(AIM0, AIM1, t)) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)


# the words layer must see the words only: everything else goes into a 'set' collection that it excludes (objects
# linked to the scene's master collection cannot be excluded; measured: the words layer at 64 spp was rendering the
# whole scene, +37 s a frame, and compositing black where the sky was off)
setc = bpy.data.collections.new('set'); sc.collection.children.link(setc)
for ob in list(sc.collection.objects):
    setc.objects.link(ob); sc.collection.objects.unlink(ob)
# ---------------------------------------------------------------- view layers, motion blur, compositor
vl = sc.view_layers[0]; vl.name = 'picture'
vl.layer_collection.children['words'].exclude = True
wl = sc.view_layers.new('words')
for c in wl.layer_collection.children:
    c.exclude = (c.name != 'words')
vl.layer_collection.children['set'].exclude = False
wl.use_sky = False
wl.samples = a.words_spp
if a.no_words:
    wl.use = False
r = sc.render
r.use_motion_blur = not a.no_blur
r.motion_blur_shutter = 0.5
r.motion_blur_position = 'CENTER'
# paper grain: one fixed 1920x1080 grain image (seeded), overlaid at 1.5 %
gp = OUT+'/paper_grain.png'
if not os.path.exists(gp):
    from PIL import Image
    rng = np.random.default_rng(7)
    g = rng.normal(0.5, 0.25, (a.res[1]//2, a.res[0]//2)).clip(0, 1)
    Image.fromarray((g*255).astype(np.uint8)).resize(a.res, Image.BILINEAR).save(gp)
ng = bpy.data.node_groups.new('comp', 'CompositorNodeTree')
sc.compositing_node_group = ng
rl1 = ng.nodes.new('CompositorNodeRLayers'); rl1.layer = 'picture'
rl2 = ng.nodes.new('CompositorNodeRLayers'); rl2.layer = 'words'
ao_ = ng.nodes.new('ShaderNodeMix'); ao_.data_type = 'RGBA'; ao_.blend_type = 'LIGHTEN'; ao_.inputs[0].default_value = 1.0   # see hero.py
im = ng.nodes.new('CompositorNodeImage'); im.image = bpy.data.images.load(gp)
out = ng.nodes.new('NodeGroupOutput')
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
# Blender 5.x: Alpha Over inputs are (Background, Foreground, Factor ...)
ng.links.new(rl1.outputs['Image'], ao_.inputs[6])
ng.links.new(rl2.outputs['Image'], ao_.inputs[7])
mx = ng.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'OVERLAY'
mx.inputs[0].default_value = 0.06
ng.links.new(ao_.outputs[2], mx.inputs[6])
ng.links.new(im.outputs['Image'], mx.inputs[7])
ng.links.new(mx.outputs[2], out.inputs[0])
log('SETUP wall', round(time.time()-T0, 1), 's cpu', round(cpu()-C0, 1), 's; objects', len(sc.objects))
if a.save:
    blib.save_blend(OUT+'/mt.blend')

# ---------------------------------------------------------------- ablation: one frame under each config, warm
if a.ablate:
    f = a.ablate
    sc.frame_set(f)
    r.use_persistent_data = True

    def shot(name):
        t0 = time.time(); c0 = cpu()
        r.filepath = f'{OUT}/frames/abl_{name}.png'
        bpy.ops.render.render(write_still=True)
        d = dict(config=name, wall_s=round(time.time()-t0, 2), cpu_s=round(cpu()-c0, 2), load=round(os.getloadavg()[0], 2))
        log('ABLATE', json.dumps(d))
        return d
    res = [shot('warmup')]
    res.append(shot('full'))
    sc.cycles.transparent_max_bounces = 64; res.append(shot('tmax64'))
    r.use_motion_blur = False; res.append(shot('tmax64_noblur'))
    wl.use = False; res.append(shot('tmax64_noblur_nowords'))
    for ob in deck:
        for m_ in ob.modifiers:
            m_.show_render = False
    res.append(shot('tmax64_noblur_nowords_nochurn'))
    for ob in deck:
        ob.hide_render = True
    res.append(shot('no_cloud_at_all'))
    for ob in deck:
        ob.hide_render = False
    sc.cycles.samples = 8; res.append(shot('tmax64_noblur_nowords_nochurn_8spp'))
    json.dump(res, open(OUT+'/ablation.json', 'w'), indent=1)
    sys.exit(0)

# ---------------------------------------------------------------- render, frame by frame, timed
r.use_persistent_data = True
frames = [a.still] if a.still else range(1, N+1)
times = []
for f in frames:
    t0 = time.time(); c0 = cpu()
    sc.frame_set(f)
    r.filepath = f'{OUT}/frames/{a.tag}f{f:03d}.png'
    bpy.ops.render.render(write_still=True)
    wt = time.time()-t0; ct = cpu()-c0
    times.append(dict(tag=a.tag, frame=f, wall_s=round(wt, 2), cpu_s=round(ct, 2), load=round(os.getloadavg()[0], 2)))
    log('FRAME', json.dumps(times[-1]))
    json.dump(times, open(OUT+f'/frame_times{a.tag}.json', 'w'), indent=0)
if len(times) > 1:
    w = np.array([t['wall_s'] for t in times]); c = np.array([t['cpu_s'] for t in times])
    log('SUMMARY frames', len(times), 'wall mean', round(w.mean(), 2), 'median', round(np.median(w), 2), 'max', round(w.max(), 2),
        'first', round(w[0], 2), 'cpu/4 mean', round(c.mean()/4, 2), 'film 4362 frames at mean', round(w.mean()*4362/3600, 1), 'h')
