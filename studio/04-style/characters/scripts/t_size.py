"""Size test: her typing in a warm lit room seen through the window (like KF01), 1920x1080, 40 mm from 4.2 m.
Renders the beauty, then the characters' own layer (environment as holdout) to time the character cost.
Usage: t_size.py [spp] [denoise 0/1] [engine]"""
import sys, os, math, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
import crender as R, cposes as P, csets as S, cmat

spp = int(sys.argv[1]) if len(sys.argv) > 1 else 24
den = bool(int(sys.argv[2])) if len(sys.argv) > 2 else False
engine = sys.argv[3] if len(sys.argv) > 3 else 'CYCLES'
tag = sys.argv[4] if len(sys.argv) > 4 else f'{engine.lower()}_{spp}{"_dn" if den else ""}'
out = os.path.join(R.ROOT, 'bake', 'size')
os.makedirs(out, exist_ok=True)
sc = R.new_scene((1920, 1080), spp=spp, denoise=den, engine=engine, world='#7A6A9C', world_str=1.4)
env = bpy.data.collections.new('ENV'); sc.collection.children.link(env)
before = set(bpy.data.objects)
rig, coll = R.append_char('her')
P.typing(rig, seat_z=0.47, desk_z=0.73, lean=8, head_down=8, look=16)
P.set_expr(rig, smile=0.55, look=(0, -12))
props = P.chair((0, 0.05), col='#5A3428') + P.desk((0, -0.42), size=(0.95, 0.55)) + P.laptop((0, -0.40), 0.73)
lp, li = S.lamp((-0.40, -0.22, 0.73), power=60.0)
props += lp
stage = bpy.data.objects.new('stage', None); sc.collection.objects.link(stage)
for o in props + [rig, li]:
    o.parent = stage
stage.location = (0.40, 1.30, 0)
stage.rotation_euler = (0, 0, math.radians(-82))
bpy.context.view_layer.update()
S.window_room(sill=0.70, top=2.15, half_w=0.78)
for o in bpy.data.objects:
    if o not in before and o.name not in coll.objects and o.type != 'CAMERA':
        for c in list(o.users_collection):
            c.objects.unlink(o)
        env.objects.link(o)
# room lights: ceiling fill (warm), rim behind her (warm), the lamp (in the stage), screen glow (emissive)
fill = R.area_light('room_fill', (0.2, 1.9, 2.45), (0.2, 1.3, 0.8), 170, '#FFC898', size=1.4)
sky = R.area_light('sky_fill', (-4.0, -4.0, 4.0), (0, 0, 1.2), 900, '#B8A8E0', size=4.0)
rim = R.area_light('rim', stage.matrix_world @ Vector((-0.35, 0.75, 1.55)), stage.matrix_world @ Vector((0, 0, 1.15)), 35, '#FFB890', size=0.5)
for o in (fill, rim, sky):
    for c in list(o.users_collection):
        c.objects.unlink(o)
    env.objects.link(o)
head = rig.matrix_world @ rig.pose.bones['head'].head
cam_dir = Vector((-math.sin(math.radians(30)), -math.cos(math.radians(30)), 0))
cam = R.camera(head + cam_dir * 4.5 + Vector((0, 0, 0.30)), head + Vector((-0.35, 0, -0.20)), lens=35)
MEASURE = os.environ.get('MEASURE_ONLY') == '1'
t_beauty = 0.0 if MEASURE else R.render(os.path.join(out, f'size_{tag}.png'))
# measures: her head top (crown + hair) and the sill's top edge below her, as fractions of frame height
h = rig['height'] / rig.get('hr', 5.5)
crown = rig.matrix_world @ rig.pose.bones['head'].tail + Vector((0, 0, 0.0))
hair_top = max((rig.matrix_world @ Vector(v.co)).z for v in bpy.data.objects['her_hair'].data.vertices) if False else None
ev = bpy.data.objects['her_hair'].evaluated_get(bpy.context.evaluated_depsgraph_get())
zmax = max((ev.matrix_world @ v.co) for v in ev.data.vertices) if False else None
dg = bpy.context.evaluated_depsgraph_get()
pts = []
for nm in ('her_hair', 'her_head'):
    e = bpy.data.objects[nm].evaluated_get(dg)
    me = e.to_mesh()
    pts += [e.matrix_world @ v.co for v in me.vertices]
    e.to_mesh_clear()
top_pt = max(pts, key=lambda p: world_to_camera_view(sc, cam, p).y)
chin_pt = min([p for p in pts], key=lambda p: world_to_camera_view(sc, cam, p).y)
sill_pt = Vector((head.x, -0.2, 0.70))
ft = world_to_camera_view(sc, cam, top_pt).y
fs = world_to_camera_view(sc, cam, sill_pt).y
# head height on screen: crown to chin of the head mesh only
hp = []
# crown (top of hair) to chin: the chin is the head mesh's lowest point in front of the neck (head-local y < -0.2 h)
pbh = rig.pose.bones['head']
Mh = rig.matrix_world @ pbh.matrix
inv = Mh.inverted()
e = bpy.data.objects['her_head'].evaluated_get(dg); me = e.to_mesh()
front = [e.matrix_world @ v.co for v in me.vertices if (inv @ (e.matrix_world @ v.co)).z < 0.0]
front = [p for p in front if (Mh.to_3x3().inverted() @ (p - Mh.translation)).z < -0.15 * h]
chin_y = min(world_to_camera_view(sc, cam, p).y for p in front) if front else ft
e.to_mesh_clear()
hp = [ft, chin_y]
# characters' own layer: environment held out
vl = sc.view_layers[0]
vl.layer_collection.children['ENV'].holdout = True
sc.render.film_transparent = True
t_chars = 0.0 if MEASURE else R.render(os.path.join(out, f'size_{tag}_chars.png'))
info = dict(tag=tag, spp=spp, denoise=den, engine=engine, beauty_s=round(t_beauty, 1), chars_layer_s=round(t_chars, 1),
            head_top_to_sill_frac=round(ft - fs, 3), head_px=round((max(hp) - min(hp)) * 1080),
            lens=35, dist_m=4.5, load=os.getloadavg()[0])
print('SIZEINFO', json.dumps(info), flush=True)
if not MEASURE:
    with open(os.path.join(out, f'size_{tag}.json'), 'w') as f:
        json.dump(info, f)
