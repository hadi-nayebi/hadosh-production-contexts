"""Check the word field and the three *actual* curves on a saved Unit 9 scene.
blender -b --factory-startup --disable-autoexec /path/to/Picture-09-GEN.blend \
  --python-exit-code 1 -P test_languages09.py
"""
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

root = Path(bpy.data.filepath).resolve().parents[1]
sys.path.insert(0, str(root / 'kit'))
from clock09 import curve

scene = bpy.context.scene
objects = scene.objects
spec = root / 'unit9-build/spec'
data = json.loads((spec / 'map.json').read_text())
pairs = json.loads((spec / 'examples.json').read_text())['pairs']
at = curve(json.loads(scene['staging_clock']))
assert at(1) == 1 and len(pairs) == 3

def seek(t):
    f = at(t * 30 + 1)
    scene.frame_set(int(f), subframe=f - int(f))

def pos(name):
    return objects[name].matrix_world.translation

def tip(name):
    return objects[name + ' · head'].matrix_world @ Vector((0, 0, 1))

def visible(ob):
    return not ob.hide_render and ob.color[3] > .34

def pixel(v):
    p = world_to_camera_view(scene, scene.camera, v)
    assert p.z > 0
    return Vector((1280*p.x, 720*p.y))

def vectors(i, a, b):
    origin = pos('Hub | common')
    return [tip(f'Sentence tip | {i} | {k}') - origin for k in (a, b)]

def angle(vs):
    return math.degrees(vs[0].angle(vs[1]))

seek(21.45)
eye = scene.camera.matrix_world.to_quaternion()
origin = pos('Hub | common')
for a,b,word in data['atlas']['shared']:
    assert visible(objects['Text | Between | '+word])
    direction = (tip('Between | '+word) - origin).normalized()
    centers = [(pos('Mean | '+k) - origin).normalized() for k in (a,b)]
    assert (direction - sum(centers, Vector()).normalized()).length < .0001
    for v in centers:
        assert direction.angle(v) > .08
seek(31.2)
yaw = math.degrees(eye.rotation_difference(scene.camera.matrix_world.to_quaternion()).angle)
assert yaw > 19., yaw
print('Arc in degrees',yaw,flush=True)
assert len(data['language'])>=13 and 'Turkish' in data['language']
assert data['language']['Turkish'][1]=='tekne'
word_ids=set()
for lang in data['language']:
    _,show,release,_=data['name_windows'][lang]
    assert at(30*release+1)-at(30*show+1)>20,(lang,show,release)
    seek((show+release)*.5)
    cone = objects['Cone | '+lang]
    assert visible(objects['Text | Language | '+lang])
    assert (cone.matrix_world.translation - origin).length < .00005
    banks = [o for o in objects if o.parent == cone and o.name.endswith(' | head')]
    assert len(banks) == data['atlas']['banks']
    population=data['atlas']['regions'][lang]['words']
    assert sum(o['words'] for o in banks)==population>=35
    for bank in banks:
        ids=json.loads(bank['word_ids'])
        assert len(ids)==bank['words'] and not word_ids.intersection(ids)
        word_ids.update(ids)
    # Each cone must actually change populations. A simple map fade is insufficient.
    levels = []
    for t in (21.5,22.3,23.2,24.2,25.1,26.,27.2,28.3,29.3,31.2):
        seek(t)
        levels.append(sum(o['words'] for o in banks if visible(o)))
    assert min(levels) >= 9 and max(levels) == population and max(levels) > min(levels), (lang,levels)
    print(lang,levels,flush=True)

assert len(word_ids)==700
for t in (0,21.5,44.65,47.33,50.7,78.9,80.6,86.5,89.96):
    seek(t)
    core=[o for o in objects if o.name.startswith('Tip | ')]
    assert len(core)==13
    mean=sum((o.matrix_world.translation for o in core),Vector())/13
    assert (mean-pos('Mean | English')).length < .00008,(t,mean,pos('Mean | English'))
    for o in core:
        assert (tip('Concept | '+o['concept_id'])-o.matrix_world.translation).length<.0001
for i,row in enumerate(pairs):
    a,b = row['languages']
    seek(row['start']+.12)
    opening = angle(vectors(i,a,b))
    path = objects[f'Evidence | {a} / {b}']
    assert json.loads(path['examples']) == row['lines']
    bounds = []
    for t in (row['start']+1.1,row['start']+1.99,54.79,55.12):
        seek(t)
        assert visible(path)
        ends = vectors(i,a,b)
        # Use evaluated shape-key vertices instead of the undeformed data.
        live = path.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh = live.to_mesh()
        try:
            count = len(path.data.splines[0].points)
            assert len(mesh.vertices)%count == 0 and live.data.bevel_factor_end > .999
            ring = len(mesh.vertices)//count
            coords = [live.matrix_world @ (sum((mesh.vertices[k*ring+j].co for j in range(ring)), Vector())/ring)
                      for k in range(count)]
        finally:
            live.to_mesh_clear()
        for p,v in zip((coords[0],coords[-1]),ends):
            bounds.append((p-origin-v).length)
        center = pixel(coords[len(coords)//2])
        labels = [objects[f'Evidence {i}.{j}'] for j in range(2)]
        assert [ob.data.body for ob in labels] == row['lines']
        assert all(visible(o) for o in labels)
        pixels = [pixel(o.matrix_world.translation) for o in labels]
        assert pixels[0].y > center.y + 15 and pixels[1].y < center.y - 15,(i,t,center,pixels,bounds)
        assert max(abs(center.x-pt.x) for pt in pixels) < 12, (center,pixels)
    closing = angle(ends)
    print(a,b,'opening',opening,'closing',closing,'anchor gap',max(bounds),flush=True)
    assert closing < .94*opening and closing > 10
    assert max(bounds) < .11, bounds
print('Thirteen moving language regions, common words and three matched sentence pairs verified.')

# A final fading label can drift beyond the safe margin between checkpoints.
# Protect the language names throughout the accelerated return, including the
# last readable frames. The complete lettering test covers all other text.
margins=[]
for f in range(round(at(79.7*30+1)),round(at(86.7*30+1))+1):
    scene.frame_set(f)
    view=scene.camera.matrix_world.inverted()
    for k in data['language']:
        ob=objects['Text | Language | '+k]
        if ob.hide_render or ob.color[3]<.25:continue
        transform=view @ ob.matrix_world
        for corner in ob.bound_box:
            pt=transform@Vector(corner)
            edge=640-abs(1280*35/36*pt.x/pt.z)
            margins.append((edge,f,k))
assert margins and min(margins)[0]>=6.,min(margins)
print('Language return minimum horizontal margin px',min(margins),flush=True)
