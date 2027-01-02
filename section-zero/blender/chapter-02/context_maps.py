"""Follow the same bearings from watercraft to concepts through the transparent sphere."""
from math import sin,cos,radians
from mathutils import Vector
from animate import channel,visible,vector
from families import link,fillet,Z
import motion
# Azimuth, reach, depth, and label side. The open sectors carry the golden route.
sectors=(
    [('speedboat',14,179,14,''),('canoe',37,254,-23,'right'),('cutter',59,210,28,''),
     ('trireme',81,170,-40,''),('kayak',108,263,8,'left'),('coracle',130,192,16,''),
     ('longship',152,250,-27,'left'),('runabout',173,158,20,''),('hovercraft',196,184,11,''),
     ('galleon',244,185,-20,''),('yacht',270,220,20,''),('carrack',292,144,-32,''),
     ('houseboat',319,197,23,'')],
    [('sport',22,268,-19,'right'),('patrol',49,192,41,''),('brick',71,148,25,''),
     ('size',89,244,-13,''),('speed',115,174,-21,''),('glass',134,202,25,''),
     ('age',179,143,1,''),('boat',205,267,10,'left'),('stone',223,166,25,''),
     ('water',241,224,-8,''),('wood',261,172,23,''),('house',282,263,-22,'right'),
     ('transport',321,194,19,'')])
templates=['size','patrol','sport','transport','stone','age','speed','wood']

def caption(scene,hub,key,word,side,tip,ink,start,end):
    # Reuse optical rig with a new target in world space.
    def clone(part):
        src=scene.objects[part+' | man']
        obj=link(src,src.copy())
        obj.name=part+' | Inside '+key
        if part!='Optical size':obj.animation_data_clear()
        return obj
    tag=clone('Tag');tag.parent=hub;tag.location=tip;tag['pixel_size']=25
    dist=clone('Range');dist.constraints[0].target=tag
    lens=clone('Optical size');lens.parent=tag
    for fc in lens.animation_data.drivers:
        for v in fc.driver.variables:
            t=v.targets[0]
            if v.type=='TRANSFORMS':t.id=dist
            elif t.data_path=='["pixel_size"]':t.id=tag
    txt=clone('Text');txt.data=txt.data.copy()
    txt.data.name='Inside • '+key
    txt['design']=txt.data.name
    txt.data.body=word;txt.parent=lens
    txt.scale=(1.,)*3;txt.location=(.34 if side=='right' else -.34,.05,0)
    txt.data.align_x='LEFT' if side=='right' else 'RIGHT'
    txt.color=tuple(.26+.74*c for c in ink)+(1,)
    visible(txt,[(start,end-1)])
    channel(txt,'color',3,[(start,0),(start+10,1),(end-13,1),(end,0)])

def install(scene,cfg):
    for t,obj in enumerate([o for o in scene.objects if o.name.startswith('Type | score ')]):
        obj.data=obj.data.copy();obj['design']=obj.data.name
        obj.data.size*=1.24
        obj.color=tuple(.19+.81*k for k in obj.color[:3])+(obj.color[3],)
        for p in obj.animation_data.action.fcurves.find('color',index=3).keyframe_points:
            if p.co[1]>.1:p.co[1]=min(1,p.co[1]*1.22)
    assert t==11
    # Read the actual identities, including any colour changes in the current build.
    for n,group in enumerate(sectors,1):
        assert set(row[0] for row in group)==set(motion.BOATS if n==1 else motion.CONCEPTS)
        namespace='boat.' if n==1 else 'concept.'
        hub=scene.objects['Interior map | '+str(n)]
        stem='Interior '+str(n)+' | '
        H=[scene.objects[stem+w+' · head'] for w in templates]
        S=[scene.objects[stem+w+' · shaft'] for w in templates]
        for o in H+S:o.name='interior template'
        start,end=(9379,9516) if n==1 else (9417,9520)
        for i,(word,angle,reach,depth,side) in enumerate(group):
            key=namespace+word
            origin=scene.objects['arrow/'+key+'/head']
            rgb=[]
            for axis in range(3):
                c=origin.animation_data.action.fcurves.find('color',index=axis)
                rgb.append(c.evaluate(1780 if n==1 else 8314) if c else origin.color[axis])
            direction=Vector((reach*cos(radians(angle)),reach*sin(radians(angle)),depth))*.001
            arrow=direction.normalized()
            size=Vector((.0156,.0156,.041))*(1 if side else .78)
            foot=direction-size.z*arrow
            h=H[i] if i<8 else link(H[0],H[0].copy())
            s=S[i] if i<8 else link(S[0],S[0].copy())
            s.data=fillet('Inside • '+key,Vector((.0015,-.0006,.0108)),foot*0.2,.00082 if side else .00063)
            level=.98 if side else .71
            for obj,part in ((h,'head'),(s,'shaft')):
                obj.name=stem+word+' · '+part
                obj.animation_data_clear()
                obj['reference']=key;obj['design']=obj.data.name
                obj.color=(*rgb,1)
                visible(obj,[(start,end-1)])
                channel(obj,'color',3,[(start,0),(start+16,level),(end-22,level),(end,0)])
            s.location=(0.,)*3;s.rotation_mode='QUATERNION';s.rotation_quaternion=(1,0,0,0)
            h.rotation_mode='QUATERNION';h.rotation_quaternion=Z.rotation_difference(arrow)
            times=list(range(start,start+33))
            growth=[max(.0001,(t/32)**2*(3-2*t/32)) for t in range(33)]
            vector(h,'location',times,[foot*g for g in growth])
            vector(h,'scale',times,[size*g for g in growth])
            vector(s,'scale',times,[(5*g,)*3 for g in growth])
            if side:caption(scene,hub,key,word,side,direction,rgb,start+25,end-6)
