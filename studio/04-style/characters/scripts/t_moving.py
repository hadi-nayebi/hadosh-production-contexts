"""3-second moving test (72 frames at 24 fps): her typing (fingers and hands tap), head turns from the screen
toward the window and back, a blink, a smile rising. Proves the rig deforms cleanly (armature + shape keys only).
Frames to ../frames/moving/, then ffmpeg to ../renders/moving_test.mp4."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Euler
import crender as R, cposes as P, csets as S, crig

res = (960, 540)
spp = int(sys.argv[1]) if len(sys.argv) > 1 else 24
start = int(sys.argv[2]) if len(sys.argv) > 2 else 0
end = int(sys.argv[3]) if len(sys.argv) > 3 else 71
out = os.path.join(R.ROOT, 'frames', 'moving')
os.makedirs(out, exist_ok=True)
sc = R.new_scene(res, spp=spp, denoise=True, world='#7A6A9C', world_str=1.2)
sc.render.fps = 24
sc.frame_start, sc.frame_end = 0, 71
rig, coll = R.append_char('her')
P.typing(rig, seat_z=0.47, desk_z=0.73, lean=8, head_down=8, look=16)
props = P.chair((0, 0.05), col='#5A3428') + P.desk((0, -0.42), size=(0.95, 0.55)) + P.laptop((0, -0.40), 0.73)
lp, li = S.lamp((-0.40, -0.22, 0.73), power=60.0)
props += lp
pb = rig.pose.bones
ik_rest = {s: pb['ik_hand.' + s].matrix.copy() for s in ('L', 'R')}
FING = ['index', 'middle', 'ring', 'pinky']
BASE = {'index': (22, 30, 18), 'middle': (20, 28, 16), 'ring': (24, 30, 16), 'pinky': (28, 30, 16)}


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def key_all(f):
    for b in pb:
        b.keyframe_insert('location', frame=f)
        b.keyframe_insert('rotation_euler', frame=f)
    for nm in ('her_head', 'her_mouth'):
        for k in bpy.data.objects[nm].data.shape_keys.key_blocks[1:]:
            k.keyframe_insert('value', frame=f)


for f in range(0, 72, 2):
    t = f / 24.0
    # head: looks at the screen, turns toward the window (camera side) 0.8-1.6 s, back by 2.6 s
    turn = ease((t - 0.7) / 0.8) - ease((t - 1.9) / 0.7)
    crig.rot(rig, 'neck', x=8 * 0.4 * (1 - 0.6 * turn), y=10 * turn)
    crig.rot(rig, 'head', x=8 * 0.6 * (1 - 0.8 * turn), y=16 + 22 * turn, z=4 - 6 * turn)
    crig.rot(rig, 'chest', x=4, y=4 * turn)
    blink = max(0.0, 1 - abs(t - 1.05) / 0.09)
    P.set_expr(rig, smile=0.35 + 0.35 * turn, blink=blink, look=(18 * turn, -12 * (1 - turn) + 2 * turn))
    # typing: each finger taps on its own phase (fixed), hands lift a few mm; typing pauses while she looks away
    act = 1 - turn
    for side, ph0 in (('L', 0.0), ('R', 0.5)):
        lift = 0.004 * act * (0.5 + 0.5 * math.sin(2 * math.pi * (t * 3.0 + ph0)))
        M = ik_rest[side].copy(); M.translation.z += lift
        pb['ik_hand.' + side].matrix = M
        bpy.context.view_layer.update()
        for k, fn in enumerate(FING):
            tap = act * max(0.0, math.sin(2 * math.pi * (t * 4.0 + ph0 + k * 0.27))) ** 2
            b = BASE[fn]
            crig.curl(rig, side, {fn: (b[0] + 14 * tap, b[1] + 6 * tap, b[2])})
    bpy.context.view_layer.update()
    key_all(f)
stage = bpy.data.objects.new('stage', None); sc.collection.objects.link(stage)
for o in props + [rig, li]:
    o.parent = stage
stage.location = (0.40, 1.30, 0)
stage.rotation_euler = (0, 0, math.radians(-82))
S.window_room(sill=0.70, top=2.15, half_w=0.78)
R.area_light('room_fill', (0.2, 1.9, 2.45), (0.2, 1.3, 0.8), 170, '#FFC898', size=1.4)
R.area_light('sky_fill', (-4.0, -4.0, 4.0), (0, 0, 1.2), 900, '#B8A8E0', size=4.0)
R.area_light('rim', stage.matrix_world @ Vector((-0.35, 0.75, 1.55)), stage.matrix_world @ Vector((0, 0, 1.15)), 35, '#FFB890', size=0.5)
bpy.context.view_layer.update()
head = rig.matrix_world @ rig.data.bones['head'].head_local
cam_dir = Vector((-math.sin(math.radians(30)), -math.cos(math.radians(30)), 0))
cam = R.camera(head + cam_dir * 2.3 + Vector((0, 0, 0.2)), head + Vector((-0.12, 0, -0.18)), lens=40)
sc.render.image_settings.file_format = 'PNG'
import time
for f in range(start, end + 1):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(out, f'f{f:03d}.png')
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f'FRAME {f} {time.time() - t0:.1f}s load {os.getloadavg()[0]:.1f}', flush=True)
