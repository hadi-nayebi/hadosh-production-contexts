"""Inspect authored motion and evaluated geometry on the saved native clock.
Run blender -b -t 1 --factory-startup --disable-autoexec final11/Chapter-2.blend --python-exit-code 1 -P motion11.py
"""
import hashlib
import json
from pathlib import Path
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Quaternion, Vector
import numpy as np
from numpy.linalg import norm

root = Path(bpy.data.filepath).resolve().parent
scene = bpy.context.scene
obj, cam = scene.objects, scene.camera
frames = np.arange(scene.frame_start, scene.frame_end+1)
assert len(bpy.data.scenes) == len(bpy.data.cameras) == 1
assert len(frames) == 12470 and frames[0] == 1 and scene.render.fps == 30
assert all(m.camera is None for m in scene.timeline_markers)
assert not cam.parent and cam.rotation_mode == 'QUATERNION'
assert len(scene.sequence_editor.sequences_all) == 1
assert scene.sequence_editor.sequences[0].type == 'SOUND'
digest = hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
report = {'scene_sha256': digest, 'camera':cam.name, 'frames':len(frames)}
cues = {c['name']:c for c in json.loads((root/'cues.json').read_text())}

def F(seconds):
    return round(30*seconds)+1

def channel(o, name, ix, fs):
    fc = o.animation_data.action.fcurves.find(name,index=ix) if o.animation_data and o.animation_data.action else None
    if fc:
        return np.array([fc.evaluate(int(f)) for f in fs])
    val = getattr(o,name)
    return np.full(len(fs), val[ix] if hasattr(val,'__len__') else val)

def series(o, fs=frames, name='location', n=3):
    assert name!='location' or not o.parent
    values = np.stack([channel(o,name,i,fs) for i in range(n)],axis=1)
    assert np.isfinite(values).all()
    return values

def unit(a):
    return a / norm(a,axis=-1,keepdims=True)

def angle(a,b):
    return np.rad2deg(np.arccos(np.clip((unit(a)*unit(b)).sum(-1),-1,1)))

def peak(vals):
    return {'max':float(vals.max()),'from_frame':int(frames[vals.argmax()])}

def on(o):
    return not o.hide_render and not o.hide_viewport and o.color[3]>.01

# Evaluate the camera's only constraint alongside its F-curves at every frame.
con, = cam.constraints
assert con.type == 'TRACK_TO' and not con.mute and not con.use_target_z
assert con.track_axis == 'TRACK_NEGATIVE_Z' and con.up_axis == 'UP_Y'
assert not con.target.parent and not con.target.constraints
pos = series(cam)
rot = unit(series(cam,frames,'rotation_quaternion',4))
influence = channel(cam,con.path_from_id('influence'),0,frames)
targets = series(con.target,frames[influence>0])
for i, point in zip(np.flatnonzero(influence>0), targets):
    aimed = Vector(point-pos[i]).to_track_quat('-Z','Y')
    rot[i] = Quaternion(rot[i]).slerp(aimed,float(influence[i]))
rot = unit(rot)
turn = 2*np.rad2deg(np.arccos(np.clip(abs((rot[:-1]*rot[1:]).sum(1)),0,1)))
travel = norm(np.diff(pos,axis=0),axis=1)
lens,sx,sy = (channel(cam.data,k,0,frames) for k in ('lens','shift_x','shift_y'))
assert lens.min()>0
lens_change = abs(np.diff(np.log(lens)))
shift_change = np.hypot(np.diff(sx),np.diff(sy))
report['camera_per_frame'] = dict(degrees=peak(turn),distance_world=peak(travel),
                                  absolute_log_lens_change=peak(lens_change),sensor_shift=peak(shift_change))
assert turn.max()<1.5 and travel.max()<.55 and shift_change.max()<.006 and lens_change.max()<.1
print(report['camera_per_frame'],flush=True)
samples = set()
def seek(f):
    scene.frame_set(int(f))
    eye = cam.matrix_world
    assert norm(np.array(eye.translation)-pos[f-1])<2e-5
    assert abs(np.dot(unit(np.array(eye.to_quaternion())),rot[f-1]))>1.-2e-9
    assert abs(cam.data.lens-lens[f-1])<1e-5
    samples.add(int(f))

for f in sorted({1,240,900,2738,2775,2795,2808,2809,4895,4970,4971,5154,5155,7444,7445,
                 9184,9185,9186,9187,11947,12470}|{F(v['start']) for v in cues.values()}):
    seek(f)
print('Camera samples checked',len(samples),flush=True)

# Repeated bent neighborhoods have thirteen physical shafts and one tip each.
for family in ('boat','concept'):
    assert len([o for o in obj if o.name.startswith('arrow/'+family+'.') and o.name.endswith('/head')])==13
families = {}
for name, pair, frame in [('man','woman',10761),('brother','sister',10854),('king','queen',10947),
                          ('boat','boats',11325),('house','houses',11325)]:
    seek(frame)
    prefix = name+' | local '
    assert len([o for o in obj if o.name.startswith(prefix)])==26
    bends=[]
    for j in range(13):
        shaft,head=[obj[prefix+str(j)+' · '+k] for k in ('shaft','head')]
        assert on(shaft) and on(head) and shaft.parent==head.parent
        a,b,c,d = [np.array(p.co) for p in shaft.data.splines[0].bezier_points]
        assert (shaft.matrix_world @ Vector(d)-head.matrix_world.translation).length<2e-6
        bends.append(float(angle(b-a,d-c)))
    labels = [name,pair]+[o.name.split(' · ')[-1] for o in obj if o.name.startswith('Text | '+name+' · ') and on(o)]
    assert on(obj['Text | '+name]) and on(obj['Text | '+pair])
    assert 3<=len(labels)<=5 and min(bends)>74 and max(bends)<110
    families[name] = dict(frame=frame, arrows=len(bends), names=labels, turn_degrees=[min(bends),max(bends)])
report['bent_families'] = families
print('Family geometry checked',len(families),flush=True)

# Compute both centers from actual tips. The mansion joins only after the answer.
homes = {r[0]:obj['arrow/home.'+r[0]+'/head'] for r in json.loads(scene['fixtures'])}
assert len(homes)==12
span = np.arange(4965,7407)
tips = {k:series(o,span) for k,o in homes.items()}
drift = float(max(norm(x-x[0],axis=1).max() for x in tips.values()))
assert drift<2e-6,drift
p = {k:v[0] for k,v in tips.items()}
H = np.mean(list(p.values()),axis=0)
three = ('villa','high-rise','townhouse')
M = p['mansion']
T = np.mean([p[k] for k in three],axis=0)
U = (3*T+M)/4
estimate = obj['Material | R6 estimate head']
rod = obj['Material | R6 estimate shaft']
pivot = obj['Material | R6 pin three to four']
reveal = F(cues['U7.11']['start'])
hold = np.arange(F(222.45),reveal+1)
end = np.arange(F(240.6),F(241.25)+1)
for t,goal in [(hold,T),(end,U)]:
    for o,expected in [(estimate,goal),(pivot,goal),(rod,H)]:
        err = norm(series(o,t)-expected,axis=1).max()
        assert err<2e-6,(o.name,err)
assert 0 < angle(T-H,U-H) < 5 and norm(M-H)>norm(T-H)
assert abs(cues['U7.11']['start']-cues['U7.10']['end']-1.6)<.05
wall = obj['Study 11 • mansion | face 1']
separation=[]
for f in [F(214.65), F(219.5), F(225), *range(F(232),reveal,10), reveal-1, reveal,
          reveal+9, F(240.6), F(241.25)]:
    seek(f)
    if f<reveal:
        assert not on(wall)
    if f>=reveal+9:
        assert on(wall)
    if F(232)<=f<reveal:
        assert on(estimate) and on(rod)
        projected = [np.array(world_to_camera_view(scene,cam,Vector(v))) for v in (T,M)]
        assert all(v[2]>0 and np.all((v[:2]>0)&(v[:2]<1)) for v in projected)
        separation.append(float(norm((projected[0]-projected[1])[:2]*[1280,720])))
    if f>=hold[0]:
        # Cylinder runs from 0 to +1 in Z. The cone occupies -1 to 0.
        seat = estimate.matrix_world @ Vector((0,0,-1))
        neck = rod.matrix_world @ Vector((0,0,1))
        assert (seat-neck).length<2e-6
print('Prediction separation',min(separation),flush=True)
assert min(separation)>35
flight = np.arange(F(240.6),F(253.3)+1)
base = series(obj['arrow/concept.brick/shaft'],flight)
dest = series(obj['arrow/concept.brick/head'],flight)
error = float(angle(dest-base,U-H).max())
assert error<.002,error
report['house_study'] = dict(homes=len(p),stable_frames=[int(span[0]),int(span[-1])],max_tip_drift=drift,
    three=three, fourth='mansion', house=H.tolist(),mean_of_three=T.tolist(),mean_of_four=U.tolist(),
    answer_frame=reveal,answer_pause_seconds=cues['U7.11']['start']-cues['U7.10']['end'],
    minimum_sampled_mansion_separation_pixels=min(separation),update_degrees=float(angle(T-H,U-H)),
    copied_direction_max_degrees_error=error)
report['evaluated_camera_checks'] = sorted(samples)
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==digest
(root/'qa'/'motion.json').write_text(json.dumps(report,indent=2)+'\n')
print('Verified',digest,'with',len(samples),'Blender camera samples',flush=True)
