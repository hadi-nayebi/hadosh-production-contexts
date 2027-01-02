"""One head, one shaft and a world-space cubic when a bearing bends."""
import bpy, math
import numpy as np
from mathutils import Vector
from animate import visible, vector
import motion
Z = Vector((0,0,1))

def orient(v, last):
    q = Z.rotation_difference(Vector(v)) if sum(x*x for x in v)>1e-24 else last or Z.rotation_difference(Z)
    if last and last.dot(q)<0:
        q.negate()
    return q

def spans(keys, test):
    opened=None
    for k in keys:
        if test(k):
            if opened is None:
                opened=k.frame
        elif opened is not None:
            yield (opened,k.frame-1)
            opened=None
    if opened is not None:
        yield (opened,keys[-1].frame)

def draw(name, keys, collection, meshes):
    def make(part, data, test):
        o=bpy.data.objects.new('arrow/'+name+'/'+part,data)
        o.rotation_mode='QUATERNION'
        o['identity']=name
        o['part']=part
        collection.objects.link(o)
        visible(o,list(spans(keys,test)))
        return o
    tip=make('head',meshes['tip'],lambda k:k.visible)
    body=make('shaft',meshes['rod'],lambda k:k.shaft_visible and k.bend is None)
    times=[]; hq=[]; sq=[]; size=[]; path=[]
    q1=q2=None
    for p in keys:
        times.append(p.frame)
        q1=orient(p.direction,q1)
        hq.append(tuple(q1))
        seat=Vector(p.tip)-Vector(p.direction)*p.head_length
        diff=seat-Vector(p.tail)
        q2=orient(diff,q2)
        sq.append(tuple(q2))
        size.append((p.shaft_radius,p.shaft_radius,diff.length))
        if p.bend:
            path.append(p)
    for o, pos, rot, scale, tint in (
        (tip,'tip',hq,[(p.head_radius,p.head_radius,p.head_length) for p in keys],'color'),
        (body,'tail',sq,size,'shaft_color')):
        vector(o,'location',times,[getattr(p,pos) for p in keys])
        vector(o,'rotation_quaternion',times,rot)
        vector(o,'scale',times,scale)
        vector(o,'color',times,[getattr(p,tint) for p in keys])
    if path:
        c=bpy.data.curves.new(name+' · curved bearing','CURVE')
        c.dimensions='3D'
        c.bevel_resolution=2
        c.resolution_u=22
        c.use_fill_caps=True
        c.materials.append(meshes['rod'].materials[0])
        bend=make('bend',c,lambda k:k.shaft_visible and k.bend is not None)
        spline=c.splines.new('BEZIER')
        spline.bezier_points.add((len(path[0].bend)-1)//3)
        bt=[k.frame for k in path]
        vector(c,'bevel_depth',bt,[k.shaft_radius for k in path])
        vector(bend,'color',bt,[k.shaft_color for k in path])
        for j,pt in enumerate(spline.bezier_points):
            pt.handle_left_type=pt.handle_right_type='FREE'
            for off,key in ((0,'co'),(-1,'handle_left'),(1,'handle_right')):
                k=3*j+off
                if 0<=k<len(path[0].bend):
                    vector(c,'splines[0].bezier_points[%s].%s'%(j,key),bt,[row.bend[k] for row in path])

def profile(width, studio, registry):
    """The apex-anchored and base-anchored profiles share a single radial definition."""
    base={v['label']:studio[k] for k,v in registry.items()}
    meshes={'tip':base['tip'],'rod':base['Concept | Boat shaft']}
    assert len(meshes['tip'].vertices)==72
    for mesh,offset in ((meshes['tip'], -1.),(base['Concept | Shared head'],0.)):
        for j,v in enumerate(mesh.vertices):
            ring,idx=divmod(j,24)
            r=(.94,1.,.002)[ring]*width
            angle=2*math.pi*idx/24
            v.co=(r*math.cos(angle),r*math.sin(angle),offset+(0,.035,1)[ring])
        mesh.update()
    return meshes

def build(collection, meshes, controls):
    for name,tr in motion.tracks(copy_scale=controls.get('copy_scale',1.)).items():
        draw(name,tr.keys,collection,meshes)

def derived(width,studio,registry):
    """Change the radius in each bearing's local plane, keeping tips and points fixed."""
    if width==1:return
    for key,definition in registry.items():
        mesh=studio[key];label=definition['label']
        if label.startswith('Crowns • wave'):
            basis=mesh.shape_keys.key_blocks[0]
            for start in range(0,len(mesh.vertices),8):
                ring=[basis.data[i] for i in range(start,start+8)]
                center=sum((p.co for p in ring),Vector())/8
                for j,p in enumerate(ring):
                    p.co=center+(p.co-center)*width
                    mesh.vertices[start+j].co=p.co
            mesh.update()
        elif label.startswith('Point and cone'):
            for mode in ('Cone to address','Address to cone'):
                keyblock=mesh.shape_keys.key_blocks[mode]
                axis=keyblock.data[0].co.normalized()
                for p in keyblock.data:
                    center=axis*p.co.dot(axis)
                    p.co=center+(p.co-center)*width
            mesh.update()
