"""Check one local edit without saving or modifying the original .blend.

blender -b Direction-05.blend -t 2 --python-exit-code 1 -P test_edit.py
"""
from pathlib import Path
import hashlib, json, sys
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector, Quaternion
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
import light

project_file=Path(bpy.data.filepath)
digest=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
original=digest(project_file)
s=bpy.context.scene
cam=s.camera
width,height=s.render.resolution_x,s.render.resolution_y
assert (width,height,s.render.resolution_percentage,s.render.fps)==(1280,720,100,30)
s.frame_set(1)
guide=json.loads((root/'assets'/'camera-handoff.json').read_text())
last=guide['unit4_end'][-1]
eye=cam.matrix_world.translation
error=(eye-Vector(guide['suggested_next_position_if_constant_speed'])).length
assert error<1e-6 and abs((eye-Vector(last['position'])).length-guide['exit_step'])<1e-6
assert abs(cam.matrix_world.to_quaternion().dot(Quaternion(last['rotation_wxyz'])))>0.999999
assert abs(cam.data.lens-last['lens_mm'])<1e-5
for name in ('B033-exposure.png','B040-exposure.png'):
    img=bpy.data.images[name]
    assert img.packed_file and tuple(img.size)==(width,height)
    assert hashlib.sha256(img.packed_file.data).hexdigest()==digest(root/'assets'/name)
fonts=[f for f in bpy.data.fonts if f.filepath!='<builtin>']
sounds=list(bpy.data.sounds)
assert fonts and all(a.packed_file for a in fonts+sounds)

word=s.objects['Name • boatness']
assert word.type=='FONT' and word.data.body=='boatness' and word.parent is None
name_onset=json.loads((root/'motion-plan.json').read_text())['B055']['speech_cues']['name']
center=max(s.timeline_markers['B055'].frame+8*s.render.fps+1,round(name_onset*s.render.fps)+2)
frames=range(center-1,center+2)
assert center+1<s.timeline_markers['B056'].frame
s.frame_set(center)
assert word.color[3]>.98 and not word.hide_render
action=word.animation_data.action
assert all(action.fcurves.find('color',index=j) for j in range(3))

def project(point):
    q=world_to_camera_view(s,cam,point)
    return np.array([width*q.x,height*(1-q.y)])

def bounds():
    corners=np.array([project(word.matrix_world@Vector(p)) for p in word.bound_box])
    return np.stack([corners.min(axis=0),corners.max(axis=0)])

def render(frame):
    s.frame_set(frame)
    return renderer.render()

renderer=light.Renderer(s)
try:
    prior={f:render(f) for f in frames}
    s.frame_set(center)
    start=bounds()
    # Re-key the ink to deep teal for one frame while retaining opacity,
    # placement and the silhouettes casting or blocking the studio glow.
    edit=action.copy()
    word.animation_data.action=edit
    for j,value in enumerate((.012,.17,.15)):
        source=action.fcurves.find('color',index=j)
        changed=edit.fcurves.find('color',index=j)
        for f in frames:
            key=changed.keyframe_points.insert(f,value if f==center else source.evaluate(f))
            key.interpolation='LINEAR'
        changed.update()
        assert all(source.evaluate(f)==changed.evaluate(f)
                   for f in range(s.frame_start,s.frame_end+1) if f!=center)
    word.update_tag()
    after={f:render(f) for f in reversed(frames)}
    assert prior[center-1]==after[center-1] and prior[center+1]==after[center+1]
    s.frame_set(center)
    end=bounds()
    assert np.allclose(start,end,atol=.001)
    mask=np.frombuffer(prior[center],dtype='u1')!=np.frombuffer(after[center],dtype='u1')
    y,x=np.where(mask.reshape(height,width,3).any(axis=2))
    assert 100<len(x)<.02*width*height
    lower=np.minimum(start[0],end[0])-2
    upper=np.maximum(start[1],end[1])+2
    assert x.min()>=lower[0] and x.max()<=upper[0] and y.min()>=lower[1] and y.max()<=upper[1]
finally:
    word.animation_data.action=action
    word.update_tag()
    renderer.close()
renderer=light.Renderer(s)
try:
    assert all(prior[f]==render(f) for f in frames)
finally:
    renderer.close()
assert digest(project_file)==original
print(json.dumps(dict(local_frames=list(frames),master_frame=center+s['preceding frames'],
    camera_position_error=error,exact_packed_exposures=2,packed_fonts=len(fonts),packed_sounds=len(sounds),
    target=word.name,linear_rgb_edit=[.012,.17,.15],changed_pixels=[0,len(x),0],
    changed_bounds_xyxy=[int(x.min()),int(y.min()),int(x.max()),int(y.max())],
    outside_label_changes=0,restored_frames=3,source_sha256=original),indent=2))
