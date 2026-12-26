"""Read-only Unit 3 geometry and timing checks. blender -b FILE --python-exit-code 1 -P validate03.py [-- --dense --unbound]
--dense checks each timeline frame. --unbound is only for diagnostic checks before the print is packed.
"""
import bpy, json, math, sys, hashlib
from collections import Counter, defaultdict
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s = bpy.context.scene
objects = s.objects
spec = Path(bpy.data.filepath).parent / 'spec'
read = lambda key: json.loads((spec / (key + '.json')).read_text())
hub = Vector(read('sets')['grid']['instance']['origin'])
leads = read('leaders')
arrows = {a['boat']: a for a in read('boats_map')['boats']}
life = read('u3-hide-render')['objects']
# GEN correction begins once the plaque has reached the boat.
assert s.get('galleon_leader_entry')==219
life['Leader | galleon']['runs'][0][0]=219
fades = read('fades')['groups']
fail, evidence, samples = Counter(), defaultdict(list), Counter()
def check(value, name, *extra):
    if not value:
        fail[name] += 1
        if fail[name] < 4:
            print('ERROR', name, s.frame_current, *extra)
def active(name):
    return any(lo <= s.frame_current <= hi for lo,hi in life[name]['runs'])
def bounds(o):
    uv = [world_to_camera_view(s,s.camera,o.matrix_world @ Vector(c)) for c in o.bound_box]
    return tuple(round(fn(p[i] for p in uv),5) for i in [0,1] for fn in [min,max])
def steady(o):
    return all(math.isfinite(v) for row in o.matrix_world for v in row)
def attached(o,loc):
    return objects[o].matrix_world @ Vector(loc)
def extent(k):
    o=objects[k]
    return bounds(o)
def visible(name):
    o = objects[name]
    check((not o.hide_render) == active(name),'visibility '+name)
    if not o.hide_render:
        check(steady(o),'matrix '+name)
        samples[name]+=1
    return not o.hide_render
check(len(arrows)==12,'twelve arrows')
check((s.frame_start,s.frame_end,s.render.fps)==(1,4084,30),'timebase')
check(not any(l.is_missing for l in bpy.data.libraries),'libraries')
hooks = leads['items'] + leads.get('more_items',[])
for item in hooks:
    o=objects[item['id']]
    check(not o.visible_shadow and o.parent is None,'annotation '+o.name)
    for suffix,end in [('A','from'),('B','to')]:
        anchor=objects['Tether.'+suffix+' | '+o.name]
        check(anchor.parent==objects[item[end]['obj']], 'anchor parent '+o.name+suffix)
optics = [n for n in life if n.startswith(('Viewfinder corner','Shutter blade')) or n in ('B033','Flash','Tag | 01','Ink | 01','01 | enamel')]
check(len(optics)==11,'optics count',optics)
exposure=leads['print']['exposure_frame']
check(exposure == life['Flash']['runs'][0][0]-1,'pre-flash frame')
if '--unbound' not in sys.argv:
    mat = objects['Photo | Full frame'].material_slots[0].material
    images = [n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE']
    check(len(images)>0 and all(i and i.name==s.get('unit3_exposure') and i.packed_file for i in images),'packed exposure')
    source=spec.parent/'B033-exposure.png'
    if source.exists():
        for img in images:
            check(img.packed_file and hashlib.sha256(img.packed_file.data).digest()==hashlib.sha256(source.read_bytes()).digest(),'print image bytes')
frames = set(range(1,4085,1 if '--dense' in sys.argv else 60))
frames.update([1,125,146,196,203,206,211,216,219,221,225,358,451,474,520,555,573,596,641,842,1100,1376,1490,1722,1800,1930,2400,2464,2549,2569,2579,2610,2880,3011,3046,3047,3500,3704,3739,3778,3813,3870,4084])
frames.update(range(126,147))
frames.update(range(2950,3048))
frames.update(range(3704,3852,5))
offset=None
for f in sorted(frames):
    s.frame_set(f)
    for name in ('Hub | tray','Origin grid | Grid • size and history'):
        check((objects[name].matrix_world.translation - hub).length<1e-5,'hub '+name)
    for a in list(arrows)+['B023 EARLIER','B023 RECENT']:
        head=objects['Arrowhead | '+a]
        shaft=objects[('Shaft | ' if a in arrows else 'Rod | ')+a]
        show=visible(head.name)
        check(visible(shaft.name)==show,'synchronized arrow '+a)
        if not show: continue
        tail=shaft.matrix_world.translation
        if a in arrows: check((tail-hub).length<1e-5,'shaft origin '+a)
        else: check(math.dist([tail.x,tail.z],[hub.x,hub.z])<1e-5,'history axis '+a)
        check((shaft.matrix_world @ Vector((1,0,0))-head.matrix_world.translation).length<1e-4,'shaft-head join '+a)
        tip=head.matrix_world @ max(head.data.vertices,key=lambda v:v.co.x).co
        check(abs(tip.z-hub.z)<1e-5 and min((head.matrix_world @ v.co).z for v in head.data.vertices)>=.0829,'seated '+a)
        if a in arrows and f in (2610,2964,4084):
            theta=math.radians(arrows[a]['angle_deg'])
            target=hub+Vector((math.cos(theta),math.sin(theta),0))*arrows[a]['length']
            check((tip-target).length < 1e-4,'story endpoint '+a, (tip-target).length)
    for item in hooks:
        name=item['id']
        if not visible(name): continue
        line=objects[name]
        for key,local in [('from',(0,0,0)),('to',(0,1,0))]:
            anchor=attached(item[key]['obj'],item[key]['local'])
            err=(line.matrix_world @ Vector(local)-anchor).length
            check(err<1e-4,'tether '+name+' '+key,err)
    for name in optics:
        if visible(name) and name in ['B033','Flash']:
            delta=s.camera.matrix_world.inverted() @ objects[name].matrix_world
            check((delta.translation-objects[name].location-objects[name].delta_location).length<1e-4,"optics "+name, list(delta.translation))
            if name=="Flash":check(abs(delta.translation.z+2.3)<.001 and abs(delta.to_scale().x-objects[name].scale.x*.5)<.001,"Shutter clearance")
    if 126<=f<=146:
        for g in fades:
            weight=objects[g['control']].get('sz_fade')
            for name in g['members']:
                value=objects[name].get('sz_fade')
                check(value is not None and weight is not None and abs(weight-value)<1e-4,'driver '+name,value,weight)
        for boat in ['canoe','galleon','yacht']:
            controls=[objects[k+' | '+boat] for k in ['Sticker','Model']]
            w=[o.get('sz_fade') for o in controls]
            check(all(v is not None for v in w) and abs(sum(w)-1)<.001,'fade '+boat,w)
            if f in (126,136,146):check(abs(w[0]-(f-126)/20.)<.001,'fade phase '+boat)
            if f in (126,136,146): evidence['fade '+boat].append([f,w])
    if 1722<=f<=2464:
        hulls=[objects[k] for k in ('Fleet | Canoe.002','Fleet | Kayak')]
        check(all(visible(o.name) for o in hulls),'both hulls')
        delta=max(abs(a-b)for r,t in zip(*(o.matrix_world.to_3x3() for o in hulls)) for a,b in zip(r,t))
        check(delta<1e-5,'aligned hulls',delta)
        if f in (1800,1930,2400):evidence['hulls'].append([f,[bounds(o) for o in hulls]])
    if f==2964:
        evidence['viewfinder']=[(name,extent(name)) for name in optics if objects[name].type!='EMPTY' and not objects[name].hide_render]
    if visible('Photo | Full frame'):
        photo=objects['B033 | Photograph']
        check(photo.parent is None and not photo.constraints,'world print')
        x,X,y,Y=extent('Photo | rim')
        check(0<=x<X<=1 and 0<=y<Y<=1,'photo crop',x,X,y,Y)
        for boat in ('longship','canoe','kayak','coracle'):
            l,r,b,t=extent('Rim | '+boat)
            check(max((l-X)*1280,(y-t)*720)>4,'photo to label clearance '+boat)
        if f==3011:
            # A paper inside the picture can still cut through the binding.
            rim=objects['Photo | rim']
            normal=photo.matrix_world.to_quaternion() @ Vector((0,0,1))
            lowest=min(normal.dot(rim.matrix_world @ Vector(c)) for c in rim.bound_box)
            for a in objects:
                if not a.name.startswith(('Spine |','Dictionary |','Binding |','Cover |')) or a.hide_render or a.type!='MESH':continue
                e=a.evaluated_get(bpy.context.evaluated_depsgraph_get())
                points=[e.matrix_world @ v.co for v in e.data.vertices]
                check(not any(normal.dot(v)>lowest+.0001 and -.3<v.y<.7 for v in points),'paper intersects '+a.name)
            evidence['print'].append([f,[x,X,y,Y]])
    if f>=2610:
        dx=objects['Word | speedboat'].matrix_world.translation.x-objects['Map pin | speedboat'].matrix_world.translation.x
        if offset is None:offset=dx
        check(abs(dx-offset)<1e-4,'speedboat travel',dx,offset)
        if f in (2610,2964,3500,3704,3739,3778,3813,3870,4084):
            evidence['label bounds'].append([f,extent('Rim | houseboat'),extent('Rim | speedboat')])
for name in optics + ['Photo | Full frame'] + ['Arrowhead | '+n for n in arrows] + [i['id'] for i in hooks]:
    check(samples[name]>0,'missing visible sample '+name)
print('OBSERVATIONS',json.dumps(evidence))
print('RESULT',len(frames),'frames',sum(samples.values()),'visible observations',dict(fail))
if fail:raise AssertionError(dict(fail))
