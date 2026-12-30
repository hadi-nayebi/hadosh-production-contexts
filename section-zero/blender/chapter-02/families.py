"""Chapter 2 local word diagrams. Added to the native scene after studio.build.

The pair tips, comparison vector, camera and surface attachment are inherited.
Each spoke has a short incoming tangent, one tight fillet, and a straight
outbound tangent. Angles, reaches, depths and labels live in families.json.
"""
from pathlib import Path
from math import sin, cos, radians
import json
import bpy
from mathutils import Vector
from animate import channel, visible, vector

CONFIG = Path(__file__).with_suffix('.json')
SLOTS = (1,2,3,5,6,7,8,9,10,11,12)
INKS = ((.47,.85,1.),(.68,.77,1.),(.51,.96,.88),(.97,.48,.31),
        (.71,.49,1.),(.30,.89,.81),(.42,.68,1.),(.96,.54,.32),
        (.64,.48,1.),(.90,.72,.42),(.29,.82,.98))
Z = Vector((0,0,1))


def settings():
    return json.loads(CONFIG.read_text(encoding='utf8'))['spaces']


def keys(obj,path,axis):
    if not obj.animation_data or not obj.animation_data.action:return []
    fc = obj.animation_data.action.fcurves.find(path,index=axis)
    return [(round(p.co.x),p.co.y) for p in fc.keyframe_points] if fc else []


def last(obj,path):
    return Vector([(keys(obj,path,i) or [(0,getattr(obj,path)[i])])[-1][1] for i in range(3)])


def link(template,obj):
    template.users_collection[0].objects.link(obj)
    return obj


def label(scene,hub,topic,word,side,tip,ink,a,b,size):
    """World-locked labels use the same live optical controls as the subject."""
    def clone(part):
        src = scene.objects[part+' | '+topic]
        obj = link(src,src.copy())
        obj.name = part+' | '+topic+' · '+word
        if part!='Optical size':
            obj.animation_data_clear()
        return obj
    tag=clone('Tag')
    tag.parent=hub
    tag.location=tip
    tag['pixel_size']=size
    distance=clone('Range')
    distance.constraints[0].target=tag
    optical=clone('Optical size')
    optical.parent=tag
    for fc in optical.animation_data.drivers:
        for v in fc.driver.variables:
            t=v.targets[0]
            if v.type=='TRANSFORMS':
                t.id=distance
            elif t.data_path=='["pixel_size"]':
                t.id=tag
    text=clone('Text')
    text.data=text.data.copy()
    text.data.name='Context • '+word
    text['design']=text.data.name
    text.data.body=word
    text.parent=optical
    text.scale=(1.,)*3
    text.location=((.42 if side=='right' else -.42),.06,0)
    text.data.align_x='LEFT' if side=='right' else 'RIGHT'
    text.color=(*ink,1)
    text['family_word']=word
    visible(text,[(a,b-1)])
    channel(text,'color',3,[(a,0),(a+9,.97),(b-10,.97),(b,0)])


def fillet(name,trunk,base,width):
    """Use the native Blender spline for an editable, localized corner."""
    c=bpy.data.curves.new(name,'CURVE')
    c.dimensions='3D'
    c.bevel_depth=width
    c.bevel_resolution=1
    c.resolution_u=5
    c.use_fill_caps=True
    c.materials.append(bpy.data.materials['Glass • object emission'])
    p=c.splines.new('BEZIER')
    p.bezier_points.add(3)
    r=.0023
    u,v=trunk.normalized(),base.normalized()
    a,b=-u*r,v*r
    # Only the interval a..b is curved. Both outer legs are lines.
    k=.56*r
    points=[(-trunk,-trunk,-trunk*.76),(a,a-u*k,a+u*k),
            (b,b-v*k,b+v*k),(base,base*.78,base)]
    for pt,(pos,left,right) in zip(p.bezier_points,points):
        pt.handle_left_type=pt.handle_right_type='FREE'
        pt.co,pt.handle_left,pt.handle_right=pos,left,right
        pt.radius=1
    return c


def dash_mesh(mesh):
    """Reusable surface registration guide, normalized to the parent lift."""
    new=bpy.data.meshes.new('Family • surface registration')
    verts,faces=[],[]
    count=10
    for j in range(count):
        idx=len(verts)
        verts.extend((v.co.x,v.co.y,(j+.18+.64*v.co.z)/count) for v in mesh.vertices)
        faces.extend([i+idx for i in f.vertices] for f in mesh.polygons)
    new.from_pydata(verts,[],faces)
    new.materials.append(bpy.data.materials['Glass • object emission'])
    return new


def keep_pair(scene,word):
    """Hold the six pair names until the gender comparison fades together."""
    for layer in ('Text','Shade'):
        text=scene.objects[layer+' | '+word]
        for fc in text.animation_data.action.fcurves:
            if fc.data_path in ('hide_render','hide_viewport') or (fc.data_path=='color' and fc.array_index==3):
                for pt in fc.keyframe_points:
                    if 10194<=round(pt.co.x)<=10206:
                        pt.co.x+=62
                        pt.handle_left.x+=62
                        pt.handle_right.x+=62
                fc.update()


def install(scene,cfg):
    guides=None
    for spec in settings():
        x,y=spec['pair']
        hub=scene.objects['Raised hub | '+x]
        basis=scene.objects['Local grid | '+x].rotation_quaternion.copy()
        ruler=scene.objects['Registration | '+x]
        if guides is None:
            guides=dash_mesh(ruler.data)
        ruler.data=guides
        ruler['design']=guides.name
        hub['family']=spec['family']
        head=lambda k:scene.objects[f'{x} | local {k} · head']
        shaft=lambda k:scene.objects[f'{x} | local {k} · shaft']
        plans={}
        for i in range(8):
            h=head(i)
            plans[i]=(keys(h,'scale',2),keys(h,'color',3),h.color[:3],last(h,'scale'),keys(shaft(i).data,'bevel_depth',0)[-1][1])
        plural=x in ('boat','house')
        layout={}
        for i,w in [(0,x),(4,y)]:
            pos=last(scene.objects['Tag | '+w],'location')-last(hub,'location')
            layout[i]=(w,pos,plans[i][2],None)
        for i,row,ink in zip(SLOTS,spec['neighbors'],INKS,strict=True):
            word,angle,reach,depth,*name=row
            t=radians(angle)
            pos=basis@Vector((cos(t)*reach,depth,sin(t)*reach))*.001
            layout[i]=(word,pos,ink,name[0] if name else None)
        for i,(word,tip,rgb,side) in layout.items():
            src=i if i<8 else (1,2,3,5,6)[i-8]
            motion,alpha,_,profile,width=plans[src]
            if i<8:
                h,s=head(i),shaft(i)
                h.animation_data_clear()
                s.animation_data_clear()
            else:
                h=link(head(0),bpy.data.objects.new(f'{x} | local {i} · head',head(0).data))
                s=link(shaft(0),bpy.data.objects.new(f'{x} | local {i} · shaft',shaft(0).data))
            primary=i in (0,4)
            weight=1 if i==0 else .84 if i==4 else 1.22 if side else 1.04
            profile=profile*weight
            direction=tip.normalized()
            base=tip-profile.z*direction
            h.rotation_mode='QUATERNION'
            h.rotation_quaternion=Z.rotation_difference(direction)
            s.rotation_mode='QUATERNION'
            s.rotation_quaternion=(1,0,0,0)
            s.location=(0,0,0)
            s.data=fillet('Elbow • '+x+' · '+word,basis@Vector((0,.007,0)),base,width*weight)
            level=1. if i==0 else .73 if i==4 else .82 if side else .57
            peak=max(v for t,v in alpha)
            exposure=[(t,v*level/peak) for t,v in alpha]
            windows=[(alpha[j][0],alpha[j+3][0]-1) for j in range(0,len(alpha),4)]
            times=[t for t,v in motion]
            # Keep the reveal on the whole original gesture. Scale on its
            # own describes the cone's early expansion, not the tip's travel.
            t0,t1=times[0],times[-1]
            u=[(t-t0)/(t1-t0) for t in times]
            fractions=[max(r*r*(3-2*r),.0001) for r in u]
            if i==0:
                tag=scene.objects['Tag | '+word]
                offset=last(hub,'location')
                for fc in tag.animation_data.action.fcurves:
                    if fc.data_path!='location': continue
                    axis=fc.array_index
                    for point in fc.keyframe_points:
                        t=round(point.co.x)
                        if t0<=t<=t1:
                            point.co.y=offset[axis]+tip[axis]*fractions[times.index(t)]
                    fc.update()
            if primary and not plural:
                keep_pair(scene,word)
                # Same x-height for all three comparisons in the wide view.
                tag=scene.objects['Tag | '+word]
                size=34.5*1.10/scene.objects['Text | '+word].scale.x
                channel(tag,'["pixel_size"]',0,[(10085,34.5),(10120,size)])

            for obj in (h,s):
                obj.parent=hub
                obj['design']=obj.data.name
                obj['family_word']=word
                obj.color=(*rgb,1)
                visible(obj,windows)
                channel(obj,'color',3,exposure)
            vector(h,'location',times,[base*g for g in fractions])
            vector(h,'scale',times,[profile*g for g in fractions])
            vector(s,'scale',times,[(g,)*3 for g in fractions])
            if side:
                label(scene,hub,x,word,side,tip,rgb,times[-1]-3,spec['label_end'],26 if plural else 29)


def audit(scene):
    """Evaluate the final poses in world coordinates on the active camera rail."""
    original=scene.frame_current
    groups=[]
    shared=set()
    try:
        for spec,frame in zip(settings(),(9906,9999,10083,10467,10467),strict=True):
            x,y=spec['pair']
            scene.frame_set(frame)
            hub=scene.objects['Raised hub | '+x]
            arrows=[o for o in hub.children if o.name.endswith(' · head')]
            assert len(arrows)==13,x
            assert len({o['family_word'] for o in arrows})==13,x
            named=[]
            bends=[]
            for i in range(13):
                prefix=f'{x} | local {i} · '
                h,s=scene.objects[prefix+'head'],scene.objects[prefix+'shaft']
                w=h['family_word']
                assert w==s['family_word'] and h.parent==s.parent==hub
                assert not h.hide_render and not s.hide_render
                shared.add(h.data.name)
                p=s.data.splines[0].bezier_points
                assert len(p)==4 and s.data.bevel_depth>0.0001
                assert (s.matrix_world@p[-1].co-h.matrix_world.translation).length<.000003
                assert max(p[1].co.length,p[2].co.length)<.00231
                # Distinguish the localized curve from the collinear outer leg.
                v=(p[-1].co-p[-2].co).normalized()
                assert v.dot(h.rotation_quaternion@Z)>.99998
                bends.append(round((p[1].co-p[0].co).angle(v)*180/3.14159265,1))
                anchor=w if i in (0,4) else x+' · '+w
                text=scene.objects.get('Text | '+anchor)
                if text is not None:
                    assert not text.hide_render and text.color[3]>.42,(x,w)
                    tag=scene.objects['Tag | '+anchor]
                    assert (tag.matrix_world.translation-h.matrix_world@Z).length<.000003,(x,w)
                    named.append(w)
            assert len(named)==5,(x,named)
            assert min(bends)>=70 and max(bends)<=110,(x,bends)
            start=scene.objects['Step | '+x+' · shaft'].matrix_world.translation
            end=scene.objects['Step | '+x+' · head'].matrix_world@Z
            assert (start-scene.objects['Tag | '+x].matrix_world.translation).length<.000003
            assert (end-scene.objects['Tag | '+y].matrix_world.translation).length<.000003
            groups.append(dict(family=spec['family'],frame=frame,named=named,spokes=len(arrows),bend_degrees=bends))
        scene.frame_set(10240)
        for spec in settings()[:3]:
            for word in spec['pair']:
                name=scene.objects['Text | '+word]
                assert not name.hide_render and name.color[3]>.9
        assert len(shared)==1,shared
        return groups
    finally:
        scene.frame_set(original)
