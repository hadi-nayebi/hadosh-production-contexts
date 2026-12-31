"""Measure saved native geometry from the package root, without rebuilding the scene.
blender -b -t 1 --factory-startup --disable-autoexec final5/Chapter-2.blend --python-exit-code 1 -P geometry5.py
"""
import hashlib
import json
from pathlib import Path
import sys
import bpy
import numpy as np
from numpy.linalg import norm

ROOT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
import r4data as D

s = bpy.context.scene
objects = s.objects
source = Path(bpy.data.filepath)
assert source == ROOT/'final5/Chapter-2.blend'
digest = hashlib.sha256(source.read_bytes()).hexdigest()
assert len(bpy.data.scenes) == 1 and s.camera and not any(x.camera for x in s.timeline_markers)
assert sum(o.type == 'CAMERA' for o in objects) == 1 and s.render.fps == 30
assert json.loads(s['fixtures']) == [list(x) for x in D._FIXTURE]
assert len(D.HOMES) == 12
vectors = [tuple(objects['arrow/home.'+n+'/'+k] for k in ('head','shaft','bend')) for n in D.HOMES]
groups = {k: [D.HOMES.index(n) for n in members] for k,members in D.GROUPS.items()}
ci,vi = map(D.HOMES.index, ('cabin','villa'))
measurements = json.loads((ROOT/'r2/motion/measurements.json').read_text())
H = np.array(measurements['house'])
B = np.array(measurements['dwellings']['basis'])
trans = np.array(json.loads(s['display_coordinates']))
assert np.linalg.matrix_rank(trans) == 3
TOL = 2.e-6   # Blender world units, about four float32 increments near x=5
peaks = {}
def check(name, delta, tol=TOL):
    e = float(np.max(norm(np.atleast_2d(delta),axis=1)))
    assert e <= tol, (s.frame_current,name,e,tol)
    peaks[name] = max(e,peaks.get(name,0.))
def mark(name):
    return np.array(objects[name].matrix_world.translation)
def on(o):
    return not o.hide_render and not o.hide_viewport and o.color[3] > 0
from timeline5 import warped as frame
def cap_center(mesh, z):
    # Estimate the actual mesh cap center from the vertices, independent of
    # object origin conventions. Verify a full ring exists on this plane.
    ring = [v.co[:] for v in mesh.vertices if abs(v.co.z-z)<1.e-7]
    assert len(ring) >= 8
    return np.r_[np.mean(ring,axis=0),1.]
caps = {}
for head,rod,bend in vectors:
    assert not head.modifiers and not rod.modifiers
    for obj,planes in ((head,(0,-1)),(rod,(0,1))):
        if obj.data.name not in caps:
            caps[obj.data.name] = np.stack([cap_center(obj.data,z) for z in planes],axis=1)
def ends(o):
    return (np.array(o.matrix_world)[:3] @ caps[o.data.name]).T

# Recompute all property coordinates directly from the saved illustrative data.
fixture = np.array([r[1:] for r in json.loads(s['fixtures'])])
def zscore(x):
    return (x-x.mean(axis=0))/x.std(axis=0)
xy = zscore(np.log(fixture[:,:2]))
density = -zscore(fixture[:,2])
pitch = fixture[:,4:]
seams = np.divide(1,pitch,out=np.zeros_like(pitch),where=pitch!=0).sum(axis=1)
features = np.column_stack([zscore(seams),zscore(fixture[:,3]),density])
assert np.allclose(features,D.MATERIAL)
# The final drawing has its own (non-orthogonal) display basis. Verify the
# density column in feature coordinates, independently of that perspective.
final = H+features@trans@B.T
turn = range(frame(238.2),frame(243.8)+1)
rests = {frame(t): t for t in (184,191,206,224,228.4,230.2,234)}
samples = sorted(set(rests) | set(turn) | {frame(t) for t in (187.7,203.5,204.5,217.5,218.9)})
straight = bent = 0
bent_start = None
for f in samples:
    s.frame_set(f)
    tips = []
    tails = []
    for head,shaft,bend in vectors:
        assert on(head) and (on(shaft) != on(bend)), (f,head.name)
        tip,seat = ends(head)
        tips.append(tip)
        if on(shaft):
            straight += 1
            tail,neck = ends(shaft)
            check('straight_cap_to_head',neck-seat)
            check('straight_origin',tail-H)
        else:
            bent += 1
            if bent_start is None:
                bent_start = f
            assert f in turn
            curve = bend.data.splines[0]
            assert len(curve.bezier_points)==4 and bend.data.bevel_depth>0
            world = np.array(bend.matrix_world)[:3]
            tail,left,right,last = curve.bezier_points
            def point(p):
                return world @ np.r_[p,1.]
            neck = point(last.co)
            check('bend_end_to_head',neck-seat)
            direction = (tip-H)/norm(tip-H)
            for p in (right.co,right.handle_right,last.handle_left,last.co):
                check('bend_exit_off_radial',np.cross(point(p)-H,direction))
            assert np.dot(neck-H,direction)>0
            assert norm(point(left.co)-H)<.00411 and norm(point(right.co)-H)<.00411
            tails.append(point(tail.co))
    if tails:
        assert len(tails)==12
        check('common_bend_tail',np.array(tails)-tails[0])
    tips = np.array(tips)
    check('overall_mean',tips.mean(axis=0)-H)
    if f==frame(184):
        check('before_edit_anchors',tips-np.array([mark('Tip | Home %02d'%i) for i in range(12)]))
        assert norm(tips[ci]-tips[vi])>1.e-3
    if f==frame(191):
        flat = tips
        check('paired_xy',tips[ci]-tips[vi])
        check('initial_plane',((tips-H)@B[:,2])[:,None])
        plane = (tips-H)@B[:,:2]
        scales = (plane*xy).sum(axis=0)/(xy*xy).sum(axis=0)
        check('height_and_area_fit',plane-xy*scales)
        assert np.all(abs(scales)>1.e-3)
        assert len(np.unique(np.round(tips,5),axis=0))==11
    if frame(203)<=f<=frame(206):
        check('rise_off_normal',np.cross(tips-flat,B[:,2]))
    if f==frame(206):
        displacement = (tips-flat)@B[:,2]
        density_scale = np.dot(displacement,density)/np.dot(density,density)
        assert density_scale>0
        check('density_fit',(displacement-density*density_scale)[:,None])
        split = float(norm(tips[ci]-tips[vi]))
        assert split>.01 and len(np.unique(np.round(tips,5),axis=0))==12
        dg = bpy.context.evaluated_depsgraph_get()
        for i in range(12):
            dash = objects['Wood displacement Home %02d'%i]
            m = dash.modifiers['Screen dash']
            assert on(dash) and m.show_render and m['Socket_4']==s.camera
            assert m['Socket_5']>0 and m['Socket_6']>0
            check('dashed_foot',mark(m['Socket_2'].name)-flat[i])
            check('dashed_tip',mark(m['Socket_3'].name)-tips[i])
            assert len(dash.evaluated_get(dg).data.polygons)>0
    if f>=frame(224):
        check('final_display',tips-final)
        for tag,members in groups.items():
            check(tag+'_centroid',tips[members].mean(axis=0)-mark('Mean of words | '+tag))
        center = tips[groups['wood']].mean(axis=0)
        check('all_homes_marker',mark('Material | mean of 12')-tips.mean(axis=0))
        if f in (frame(228.4),frame(230.2)):
            for i in groups['wood']:
                obj = objects['Material | average '+D.HOMES[i]]
                assert on(obj)
                check('average_animation_endpoints',mark(obj.name)-(tips[i] if f==frame(228.4) else center))
        if f==frame(234):
            h,r = (objects['arrow/step.wood/'+k] for k in ('head','shaft'))
            assert on(h) and on(r)
            check('wood_arrow_from_mean',ends(r)[0]-tips.mean(axis=0))
            check('wood_arrow_to_group',ends(h)[0]-center)
            check('wood_arrow_connection',ends(h)[1]-ends(r)[1])
for key in ('stone','brick'):
    s.frame_set(7980)
    h,r = (objects['Material | '+key+' step '+k] for k in ('head','shaft'))
    assert on(h) and on(r)
    check(key+'_arrow_from_mean',ends(r)[0]-H)
    check(key+'_arrow_to_group',ends(h)[0]-final[groups[key]].mean(axis=0))
    check(key+'_arrow_connection',ends(h)[1]-ends(r)[1])
assert straight + bent == 12*len(samples) and bent>0 and bent_start in turn
assert hashlib.sha256(source.read_bytes()).hexdigest()==digest
report = dict(scene_sha256=digest, camera=s.camera.name, homes=len(vectors),
              checked_frames_outside_turn=sorted(set(samples)-set(turn)),
              turn_frames_inclusive=[turn.start,turn.stop-1],first_bent_frame=bent_start,
              straight_connections=straight,bent_connections=bent,
              projection_frame=frame(206), dashed_projections=12, cabin_villa_split=round(split,8),
              world_units_per_standard_deviation=np.round([*scales,density_scale],7).tolist(),
              tolerance_world_units=TOL, max_error_world_units={k:float('%.4g'%v) for k,v in peaks.items()})
dest=ROOT/'final5/qa/geometry.json'
dest.parent.mkdir(exist_ok=True)
dest.write_text(json.dumps(report,indent=2)+'\n')
print(dest.name,report)
