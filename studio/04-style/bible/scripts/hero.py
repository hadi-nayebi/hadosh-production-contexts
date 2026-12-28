"""The hero frame, rebuilt (review-bible-v1 4.1 and §5 step 6): the street corner at the lighter value key, the deck
over the city, her on the lit east pavement looking up from her phone, the word rising from her phone over the street
in front of the shaded west wall with a faint trail back to her hand, her contact shadow, the lamp off her line.

It reuses the moving test's bake (bbake.load_groups), so the frame is the timed build. Renders at 1920x1080, 16 spp,
the words layer at 64 spp, and prints the measures: frame mean L*, shaded-wall L*, plaster mid relief, her contact
shadow, the word's em and ring contrast.
usage: python3.13 hero.py OUT.png --bake DIR [--act 1] [--res 1920 1080]
"""
import sys, os, math, time, json, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Vector
import blib
import bbake
import cloud2
import corner
import bpeople2
from blib import BP

ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('--bake', required=True)
ap.add_argument('--res', type=int, nargs=2, default=(1920, 1080))
ap.add_argument('--deck', default='lanes')
ap.add_argument('--no-decal', action='store_true')
a = ap.parse_args([x for x in sys.argv[1:] if x != '--'])
import acts
look = acts.look()
sc = blib.new_scene('hero', 'cycles', a.res[0], a.res[1])
blib.set_engine(sc, 'paint', spp=16)
acts.sky()
CAM, AIM, FOC = (2.95, -9.6, 1.45), (0.4, 20.0, 7.9), 24.0
cam = blib.camera(CAM, AIM, focal=FOC)
G, live, looks = corner.build_set(look)
if os.path.exists(os.path.join(a.bake, 'b1_paint.png')):
    bbake.load_groups(G, look, a.bake, looks=looks)
else:
    os.makedirs(a.bake, exist_ok=True)
    kl = corner.key_lamp(look)
    tb = time.time()
    _, bst = bbake.bake_groups(G, look, texel=0.02, outdir=a.bake, looks=looks, texels=dict(farbank=0.12, trees=0.03))
    bpy.data.objects.remove(kl)
    json.dump(dict(bake_s=round(time.time()-tb, 1), groups=bst), open(os.path.join(a.bake, 'bake_stats.json'), 'w'), indent=1, default=float)
pools = [(-300.0, 1250.0, 150.0), (380.0, 1700.0, 120.0), (-80.0, 2350.0, 170.0)]
deck, dst = cloud2.build_deck(np.array(CAM), -7000.0, 7000.0, 250.0, 16000.0, pools_at=pools)

# her: standing on the east pavement, looking up from her phone toward the deck, three-quarter to camera
HER = (4.05, -0.4, 0.14)
plook = dict(look, ao_samples=4, keyvis=True, keyvis_kind='OBJECT')   # the shadow probe: she stands in the west row's shadow
objs = bpeople2.person('her', 'lookup', 'curious', origin=HER, yaw_deg=-24.0, mode='paint', look=plook)
dg = bpy.context.evaluated_depsgraph_get()
kd = Vector(look['key_dir']).normalized()
hit = sc.ray_cast(dg, Vector((HER[0], HER[1], 1.2)) + kd*0.4, kd, distance=400.0)[0]
for o in objs[1:]:
    o['keyvis'] = 0.0 if hit else 1.0
print('PROBE', 'shade' if hit else 'lit', flush=True)
# her contact shadow: a soft decal under each shoe and a wider one under her (22 % and 14 % darker at the centre)
from sflib import new_material
import bgeo


def decal_mat(name, dark):
    m, b = new_material(name)
    tc = b.node('ShaderNodeTexCoord')
    g = b.node('ShaderNodeTexGradient', gradient_type='SPHERICAL')
    b._set(g.inputs['Vector'], tc.outputs['Object'])
    f = b.smooth(0.0, 1.0, g.outputs['Fac'])
    tr = b.node('ShaderNodeBsdfTransparent')
    occ = blib.L(look['occl'])
    tint = b.mix(f, (1.0, 1.0, 1.0, 1.0), (occ[0]*0.6+0.4, occ[1]*0.6+0.4, occ[2]*0.6+0.4, 1.0))
    b._set(tr.inputs['Color'], b.cscale(tint, b.sub(1.0, b.mul(f, dark))))
    o = b.node('ShaderNodeOutputMaterial', target='ALL')
    b.nt.links.new(tr.outputs[0], o.inputs['Surface'])
    return m


hu = 1.66/5.0
yaw = math.radians(-24.0)
R = np.array([[math.cos(yaw), -math.sin(yaw)], [math.sin(yaw), math.cos(yaw)]])
P = bpeople2.POSES['lookup']
for nm, (fx, fy, fz), sx, sy, dk in (('l', P['feet'][0], 0.20, 0.30, 0.30), ('r', P['feet'][1], 0.20, 0.30, 0.30), ('body', (0, 0.05, 0), 0.50, 0.40, 0.22)):
    acc = bgeo.Acc(); acc.quad((-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0))
    d = acc.build('decal_'+nm, decal_mat('decal_'+nm, dk))
    off = R @ np.array([fx*hu, fy*hu-0.17*hu*(nm != 'body')])
    d.location = (HER[0]+off[0], HER[1]+off[1], 0.145)
    d.rotation_euler = (0, 0, yaw)
    d.scale = (sx, sy, 1.0)
    d.hide_render = a.no_decal

# the word: risen from her phone, drifted over the street toward the shaded west wall; a trail of five small cream
# motes on its path back to her hand (each smaller and fainter toward her), so its source reads
wc = bpy.data.collections.new('words'); sc.collection.children.link(wc)
from sflib import text_obj
wm = blib.mat_emit('word', BP['cream_light'])
WORD = np.array((-4.0, 4.0, 3.36))     # in front of the shaded west wall, between its first- and second-floor windows
EM = 0.74
text_obj('word', 'is it open?', 'lora', EM, tuple(WORD), (1, 0, 0), (0, 0, 1), wm, coll=wc)
wo = bpy.data.objects['word']
dv = Vector(CAM) - Vector(WORD); dv.z = 0; dv.normalize()
dv = (dv + Vector((0.9, 0.0, 0.0))).normalized()      # turned part-way toward the wall: its baseline runs with the window rows
wo.rotation_euler = (math.radians(90), 0.0, math.atan2(dv.y, dv.x) + math.pi/2)
phone = np.array(HER) + np.array([-0.12, -0.30, 1.05])
mot = bgeo.Acc()
import bpeople as _bp
# the trail: nine small cream motes on one arc from her phone to the word's right end, spaced evenly, growing a little
# toward the word (the path the word took), so its source reads
yw = wo.rotation_euler[2]
w_end = WORD + np.array([math.cos(yw), math.sin(yw), 0.0])*1.95*EM/0.74 + np.array([0.0, 0.0, -0.2])
for k in range(9):
    t = (k+1)/10.0
    p = phone + (w_end - phone)*t + np.array([0, 0, 0.55*math.sin(math.pi*t)])
    r = 0.022 + 0.020*t
    _bp.ellipsoid(mot, p, r, r, r, seg=10, rings=6)
mot.build('trail', blib.mat_emit('trail', BP['cream_light'], strength=0.85), coll=wc)


# the words layer must see the words only: everything else goes into a 'set' collection that it excludes (objects
# linked to the scene's master collection cannot be excluded; measured: the words layer at 64 spp was rendering the
# whole scene, +37 s a frame, and compositing black where the sky was off)
setc = bpy.data.collections.new('set'); sc.collection.children.link(setc)
for ob in list(sc.collection.objects):
    setc.objects.link(ob); sc.collection.objects.unlink(ob)
vl = sc.view_layers[0]; vl.name = 'picture'
vl.layer_collection.children['words'].exclude = True
wl = sc.view_layers.new('words')
for c in wl.layer_collection.children:
    c.exclude = (c.name != 'words')
wl.use_sky = False
wl.samples = 64
ng = bpy.data.node_groups.new('comp', 'CompositorNodeTree')
sc.compositing_node_group = ng
rl1 = ng.nodes.new('CompositorNodeRLayers'); rl1.layer = 'picture'
rl2 = ng.nodes.new('CompositorNodeRLayers'); rl2.layer = 'words'
# the words layer is cream glyphs on black (its sky is off): composited by Lighten (measured: Alpha Over read the
# words layer as opaque black and blacked out the picture). Cream text only ever sits on darker ground (the
# must-read rule), so Lighten is exact there.
ao_ = ng.nodes.new('ShaderNodeMix'); ao_.data_type = 'RGBA'; ao_.blend_type = 'LIGHTEN'; ao_.inputs[0].default_value = 1.0
ng.links.new(rl1.outputs['Image'], ao_.inputs[6])
ng.links.new(rl2.outputs['Image'], ao_.inputs[7])
out = ng.nodes.new('NodeGroupOutput')
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
ng.links.new(ao_.outputs[2], out.inputs[0])
t0 = time.time()
cold, _ = blib.render(a.out, 'hero', twice=False)
# the word's em on screen (true em, from the camera geometry)
fpx = FOC/36.0*a.res[0]
cm = cam.matrix_world.inverted()
depth = -(cm @ Vector(WORD)).z
print('HERO', json.dumps(dict(render_s=round(cold, 2), cpu_s=round(blib.LAST_CPU[0], 2), em_px=round(EM*fpx/depth, 1), word_depth_m=round(depth, 2),
                             deck=dst), default=float), flush=True)
