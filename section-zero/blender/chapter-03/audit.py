"""Evaluate the generated Blender file after reopening it from a private copy."""
import bpy,sys,json,pathlib,math,random
from mathutils import Vector as V, Quaternion as Q
from bpy_extras.object_utils import world_to_camera_view as project
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P/'filmwork'))
import grammar
s=bpy.context.scene
cam=s.camera
o=s.objects
ref=json.loads((P/'review/exit.json').read_text())
assert len(bpy.data.scenes)==len(bpy.data.cameras)==1
assert [k for k in s.objects if k.type=='CAMERA']==[cam] and not cam.parent
assert not any(m.camera for m in s.timeline_markers)
assert all(not lib.is_missing and lib.filepath.startswith('//') for lib in bpy.data.libraries)
assert not s.sequence_editor or all(x.type=='SOUND' and x.sound.packed_file for x in s.sequence_editor.sequences_all)
assert (s.frame_start,s.frame_end,s.render.fps,s.render.resolution_x,s.render.resolution_y)==(1,6850,30,1280,720)
assert not cam.constraints and cam.data.lens==35 and cam.data.sensor_width==36
assert not cam.data.animation_data
assert len([k for k in s.objects if k.name.startswith('Strand | ')])==500
assert len([k for k in s.objects if k.name.startswith('Leaf | ')])==500
assert len(o['Crossing | boat · shaft'].data.vertices)==2316
assert o['Crossing | boat · shaft'].data.shape_keys.key_blocks.get('Reveal the local origins')
assert o['Text | Home'].data.body=='boat'
assert o['Text | Quality • clever'].data.body=='clever'
def frame(f):
    n=math.floor(f)
    s.frame_set(n,subframe=f-n)
def pixel(p):
    a=project(s,cam,p)
    assert a.z>0
    return V((1280*a.x,720*(1-a.y)))
def tip(k):return o[k+' · head'].matrix_world@V((0,0,1))
def active(k):return not o[k].hide_render and o[k].visible_camera and o[k].color[3]>1.e-4
def pose(f):
    frame(f)
    return [round(v,6) for row in cam.matrix_world for v in row]+[round(v,6) for v in o['Guide | one inward bearing'].matrix_world.translation]
def check():
    result={'grammar':grammar.audit(),'frames':s.frame_end}
    diffs=[]
    for row in ref['camera']['last_three']:
        frame(row['frame'])
        diffs.append(max(abs(cam.matrix_world[i][j]-x) for i,r in enumerate(row['optical_world']) for j,x in enumerate(r)))
        assert (pixel(tip('Concept | boat'))-V(row['boat_pixel'])).length<.1
    assert max(diffs)<.00001,diffs
    result['max_R8_matrix_error']=max(diffs)
    qprev=None; angles=[]
    for k in range(2391*4,2402*4+1):
        frame(k/4)
        cur=cam.rotation_quaternion.normalized()
        if qprev:
            assert qprev.dot(cur)>0
            angles.append(math.degrees(qprev.rotation_difference(cur).angle))
        qprev=cur
    assert max(angles)<.15,max(angles)
    result['max_quarter_frame_join_degrees']=max(angles)
    # Raw quaternion norms catch the zero-interpolation failure even when
    # the normalized world matrices at both ends would agree.
    cs=cam.animation_data.action.fcurves
    curves=[cs.find('rotation_quaternion',index=j) for j in range(4)]
    last=None; floor=1.; peaks=[]
    for i in range(2394*4,6850*4+1):
        q=Q([c.evaluate(i/4) for c in curves]);floor=min(floor,q.magnitude)
        q.normalize()
        if last:
            assert q.dot(last)>0
            peaks.append((math.degrees(last.rotation_difference(q).angle),i/4))
        last=q
    assert floor>.995 and max(peaks)[0]<2,(floor,max(peaks))
    result.update(quaternion_norm_floor=floor,peak_quarter_step=max(peaks))
    names=json.loads((P/'filmwork/fleet.json').read_text())['tips']
    assert len(names)==13
    errors=[]; gaps=[]
    for f in range(2495,2791):
        frame(f)
        center=sum((tip('Fleet | '+n) for n in names),V())/13
        display=tip('Fleet | boatness')
        assert all(active('Fleet | '+n+' · head') for n in names)
        errors.append(((center-display).length,(pixel(center)-pixel(display)).length))
        if f>=2577:gaps.append((pixel(display)-pixel(tip('Concept | boat'))).length)
    result.update(fleet_frames=len(errors),max_mean_world=max(e[0] for e in errors),max_mean_px=max(e[1] for e in errors),step_px=[min(gaps),max(gaps)])
    assert result['max_mean_world']<.00003 and result['max_mean_px']<.1 and 5<min(gaps)<max(gaps)<38
    for f in [2394,2660,2800]:
        frame(f); assert not active('Crossing | boat · shaft') or f==2800
    for f in [3555,3900,3980,4039]:
        frame(f)
        assert all(k.hide_render for k in o if k.name.startswith(('Grammar | verb ·','Text | Sail as an action','Shade | Sail as an action','Fold • slipstream')))
        assert not active('Warm origin')
    # Every exposed suffix label must remain inside the landscape crop.
    tag=o['Text | Ending at origin']
    clearance=1280.
    for f in range(5510,5681,4):
        frame(f)
        if not active(tag.name):continue
        for corner in tag.bound_box:
            pt=pixel(tag.matrix_world@V(corner));clearance=min(clearance,pt.x,1280-pt.x,pt.y,720-pt.y)
    assert 18<clearance<720,clearance
    result['suffix_clearance_px']=clearance
    frame(5620);root=V(ref['world_origin']);inside=[];cells=set(); count=0
    for obj in o:
        if not obj.name.startswith('Strand | '):continue
        assert active(obj.name)
        spl=obj.data.splines[0].points
        assert (obj.matrix_world@spl[0].co.xyz-root).length<.00002
        a=project(s,cam,obj.matrix_world@spl[14].co.xyz)
        if a.z>0 and 0<a.x<1 and 0<a.y<1:
            inside.append(obj.name);cells.add((int(a.x*480),int(a.y*270)))
        count+=1
    result['root_midpoints']={'in_frame':len(inside),'occupied_cells_480x270':len(cells),'total':count,'measurement':'projection before occlusion'}
    assert len(inside)>400 and len(cells)>300,result
    ordered=[1,941,951,2394,2395,2670,2820,2930,3390,4040,4920,5310,5390,5620,6040,6280,6780]
    values={i:pose(i) for i in ordered}
    for mark in list(s.timeline_markers):s.timeline_markers.remove(mark)
    random.Random(3).shuffle(ordered)
    assert all(pose(i)==values[i] for i in ordered)
    result['seek_checks_without_index_markers']=len(ordered)
    return result
report=check()
print(json.dumps(report,indent=2),flush=True)
if '--' in sys.argv:
    pathlib.Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(report,indent=2)+'\n')
