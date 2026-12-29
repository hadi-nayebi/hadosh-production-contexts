"""Reopen the actual camera rig under different clocks, without the production media.

blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P test_rail09.py
Only temporary rigs and marker data are created. This is a geometry test.
"""
import sys
from pathlib import Path
import tempfile
from unittest.mock import patch

import bpy
from mathutils import Matrix, Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from test_clock09 import clock09, performance, test_words
from rail09 import bind_camera

def run(path, pattern):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('35 mm'))
    scene.collection.objects.link(cam)
    scene.camera=cam
    scene.render.fps=30
    entry=clock09.read('entrance')['shared_scene']
    layout=clock09.read('camera')
    bind_camera(cam,entry,layout['rail'],layout.get('reference_rail'))
    original=clock09.read('staging')
    for name,f in original['markers']:
        scene.timeline_markers.new(name,frame=f)
    markers=dict(original['markers'])
    scene.frame_end=original['frame_end']
    if pattern:
        data,_=performance(test_words(),*pattern)
        source=clock09.read
        with patch.object(clock09,'read',side_effect=lambda k:data[k] if k in data else source(k)):
            clock09.apply(bpy,scene)
        scene.frame_end=data['timing']['frames']
        markers=dict(data['render']['markers'])
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(path))
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    assert {m.name:m.frame for m in s.timeline_markers}==markers
    assert len([o for o in s.objects if o.type=='CAMERA'])==1
    ref=Matrix(entry['camera']['optical_world'])
    start=s.camera.matrix_world
    assert max(abs(start[i][j]-ref[i][j]) for i in range(4) for j in range(4))<.000045
    largest=angle=0.
    # A smooth lens path can still lurch on screen after speech retiming.
    # Project the same fixed English mean, independent of the moving artwork.
    mean=Vector(entry['english_mean'])
    hub=Vector(entry['distant_origin'])
    def pixel(mat,point=mean):
        x,y,z=mat.inverted()@point
        assert z<0
        return Vector((-x/z,-y/z))*(1280*35/36.)
    projected=[pixel(start)]
    hub_path=[pixel(start,hub)]
    hub_peak=(0.,0)
    peak=(0.,0)
    last=[]
    prev=start.copy()
    for f in range(2,s.frame_end+2):
        s.frame_set(f)
        current=s.camera.matrix_world.copy()
        step=(current.translation-prev.translation).length
        turn=prev.to_quaternion().rotation_difference(current.to_quaternion()).angle
        assert step<1.5 and turn<.02,(pattern,f,step,turn)
        largest=max(largest,step)
        angle=max(angle,turn)
        if f>=s.frame_end-2:
            assert step>.00001
            last.append(current)
        projected.append(pixel(current))
        hub_path.append(pixel(current,hub))
        if len(hub_path)>2:
            a=(hub_path[-1]-2*hub_path[-2]+hub_path[-3]).length
            hub_peak=max(hub_peak,(a,f-1))
        if len(projected)>2:
            accel=(projected[-1]-2*projected[-2]+projected[-3]).length
            peak=max(peak,(accel,f-1))
        prev=current
    print('OPTICAL09',pattern,'max change in screen velocity',peak,flush=True)
    print('HUB09',pattern,'max change in screen velocity',hub_peak,flush=True)
    assert hub_peak[0]<1.,(pattern,hub_peak)
    assert peak[0]<1.1,(pattern,peak)
    print('CAMERA',pattern,'frames',s.frame_end,'max step',largest,'max turn',angle,flush=True)
    return last

if __name__=='__main__':
    assert bpy.app.version==(4,3,2),bpy.app.version
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp)
        reference=run(root/'base.blend',None)
        for i,pattern in enumerate([(120,2.5,.29),(160,.4,.15),(210,0,.29)]):
            poses=run(root/f'rail-{i}.blend',pattern)
            for a,b in zip(reference,poses,strict=True):
                assert max(abs(a[x][y]-b[x][y]) for x in range(4) for y in range(4))<.000045
    print('Inherited pose and final four optical samples verified on all clocks.')
