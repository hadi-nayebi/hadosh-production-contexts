import bpy, sys, json, math
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit')
import film_frame as FF
from mathutils import Vector
bpy.context.preferences.edit.use_global_undo = False
sc = bpy.context.scene
O = Vector((3.7927, 2.2242, 1.0270)); FAR = O - Vector((-1, -1, 1)).normalized() * 1.023
NAMES = ['canoe','kayak','longship','coracle','runabout','speedboat','galleon','yacht','hovercraft','houseboat','cutter','carrack','trireme']
shafts = ['Shaft | ' + k for k in NAMES]
out = {}
# local grid + shafts at O (settled windows); distant grid + shafts at FAR
out['local'] = FF.check_scene({'Origin grid | line Px': 'local'}, list(range(200, 880, 40)),
                              hub_shafts={'local': shafts})[:10]
out['distant'] = FF.check_scene({'Common grid | line Px': 'distant'}, list(range(1000, 1740, 40)) + list(range(2300, 2970, 40)),
                                hub_shafts={'distant': shafts})[:10]
# grid alpha median per window, camera up, O screen travel, hearth radius
cam = sc.camera
def proj(p):
    m = cam.matrix_world.inverted(); q = m @ p
    if q.z >= 0: return None
    fx = 1280 * cam.data.lens / cam.data.sensor_width
    return (640 + fx * q.x / -q.z, 360 - fx * q.y / -q.z)
segs = {g: [bpy.data.objects[g + ' | lean mesh']] for g in ('Origin grid', 'Common grid')}
out['objects'] = len(bpy.data.objects); out['actions'] = len(bpy.data.actions)
import resource; out['rss_mb_after_load'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
med = {}
for f in (300, 700, 1200, 1600, 1900, 2200, 2500, 2900, 3100, 3236):
    sc.frame_set(f)
    med[f] = {g: round(sorted(o.color[3] for o in segs[g])[len(segs[g]) // 2], 4) for g in segs}
out['grid_alpha_median'] = med
ups, travel, prev = {}, 0.0, None
for f in range(2972, 3237):
    sc.frame_set(f)
    p = proj(O)
    if prev and p: travel += math.dist(p, prev)
    prev = p
    if f in (2972, 3100, 3236):
        up = cam.matrix_world.col[1].xyz.normalized()
        ups[f] = [round(math.degrees(math.acos(max(-1, min(1, up.z)))), 1), [round(x) for x in p] if p else None]
out['lookback_O_travel_px'] = round(travel)
out['cam_up_deg_from_worldZ_and_O_px'] = ups
for f in (441, 1500, 1800, 3236):
    sc.frame_set(f)
    up = cam.matrix_world.col[1].xyz.normalized()
    out.setdefault('cam_up', {})[f] = round(math.degrees(math.acos(max(-1, min(1, up.z)))), 1)
sc.frame_set(1800)
h = bpy.data.objects['Distant | hearth']
out['hearth'] = [list(h.matrix_world.translation), h.matrix_world.to_scale().x]
out['hubs'] = {k: list(v.matrix_world.translation) for k, v in FF.hubs().items()}
print(json.dumps(out, indent=1, default=str))
json.dump(out, open('/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/fix-v8/proof.json', 'w'), indent=1, default=str)
