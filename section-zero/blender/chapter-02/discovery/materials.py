"""Teach the three material groups on the twelve existing dwelling bearings.

The wood step is the actual traveling step, exposed earlier at its measured
length. The local marker and moving head both use the same world-space mean.
"""
import bpy
from mathutils import Vector as V
import motion
from animate import channel, visible, vector

WOOD=(1., .631, .312)
STONE=(.65, .87, 1.)
BRICK=(1., .422, .315)
GOLD=(1., .823, .453)
CREAM=(1., .933, .699)


def tick(t):
    return round(t*30)+1


def keys(o,field,index,rows):
    channel(o,field,index,[(tick(t),v) for t,v in rows])


def _new(s,name,data,group):
    ob=bpy.data.objects.new('Material | '+name,data)
    bpy.data.collections[group].objects.link(ob)
    return ob


def track(o,field,i):
    return o.animation_data.action.fcurves.find(field,index=i)


def replace(o,field,i,a,b,rows):
    """Edit just the active interval of this existing linear motion channel."""
    fc=track(o,field,i)
    start,stop=tick(a),tick(b)
    first,last=fc.evaluate(start),fc.evaluate(stop)
    for j in reversed(range(len(fc.keyframe_points))):
        if start <= fc.keyframe_points[j].co.x <= stop:
            fc.keyframe_points.remove(fc.keyframe_points[j],fast=True)
    fc.update()
    for t,v in [(a,first),*rows,(b,last)]:
        fc.keyframe_points.insert(tick(t),v).interpolation='LINEAR'
    fc.update()


def ring(s,anchor,ink,name,start,end,radius,opacity=.83):
    o=_new(s,'around '+name,s.objects['Compare cabin'].data,'Drawing')
    o.parent=anchor
    o.rotation_mode='QUATERNION'
    o.rotation_quaternion=s.camera.matrix_world.to_quaternion()
    o.color=(*ink,1.)
    visible(o,[(tick(start),tick(end))])
    keys(o,'color',3,[(start,0),(start+.2,opacity),(start+.4,.80*opacity),(end-.3,.76*opacity),(end,0)])
    for j in range(3):
        keys(o,'scale',j,[(start,.35*radius),(start+.25,1.09*radius),
            (start+.4,radius),(end-.3,radius),(end,.72*radius)])
    return o


def caption(s,anchor,ink,body,start,end,offset,align='LEFT',size=41):
    """Use a world anchor and a parallel type plane at the same depth."""
    plane=_new(s,'at '+body,None,'Lettering')
    plane.parent=anchor
    plane.rotation_mode='QUATERNION'
    plane.rotation_quaternion=s.camera.matrix_world.to_quaternion()
    depth=-(s.camera.matrix_world.inverted()@anchor.matrix_world.translation).z
    px=depth*s.camera.data.sensor_width/(s.camera.data.lens*s.render.resolution_x)
    assert px>0
    text=bpy.data.curves.new('Material • '+body,'FONT')
    text.font=bpy.data.fonts['Lora Bold']
    text.align_x=align
    text.align_y='CENTER'
    text.size=size*px
    text.resolution_u=12
    text.body=body
    text.materials.append(s.objects['Type | pair hut'].active_material)
    o=_new(s,body,text,'Lettering')
    o.parent=plane
    o.location=(offset[0]*px,offset[1]*px,0)
    o.color=(*ink,1.)
    visible(o,[(tick(start),tick(end))])
    keys(o,'color',3,[(start,0),(start+.24,1),(end-.3,1),(end,0)])
    return o


def focus(s,word,ink,start,end,delta,align,size):
    tip=s.objects['Tip | Home %02d'%motion.HOMES.index(word)]
    ring(s,tip,ink,word,start,end,.00345)
    caption(s,tip,ink,word,start,end,delta,align,size)


def install(s):
    was=s.frame_current
    s.frame_set(tick(216.7))
    _,centers=motion._dwelling_map()
    wood=[n for n in motion.HOMES if motion.M['dwellings']['examples'][n][3]=='wood']
    assert set(wood)=={'hut','cabin','bungalow','cottage'}
    all12=s.objects['arrow/home.cabin/shaft'].matrix_world.translation
    mean=s.objects['Mean of words | wood']
    def average(names):
        return sum((s.objects['arrow/home.'+n+'/head'].matrix_world.translation for n in names),V())/len(names)
    assert (all12-average(motion.HOMES)).length<2.e-6
    assert (mean.matrix_world.translation-average(wood)).length<2.e-6
    assert (mean.matrix_world.translation-all12-V(centers['wood'])).length<2.e-6
    focus(s,'castle',STONE,210.62,213.36,(37,-8),'LEFT',47)
    focus(s,'townhouse',BRICK,212.62,215.04,(32,-20),'LEFT',37)
    focus(s,'bungalow',WOOD,215.00,217.62,(43,2),'LEFT',46)
    focus(s,'cottage',WOOD,215.21,217.62,(58,-1),'LEFT',46)

    # Carry the original hut pulse onto the two other wood words.
    for n,lag in [('bungalow',5),('cottage',10)]:
        for suffix in ['']+[' shine '+str(i) for i in range(4)]:
            source=s.objects['Find hut'+suffix]
            o=source.copy()
            source.users_collection[0].objects.link(o)
            o.name='Material | Find '+n+suffix
            o.parent=s.objects['Tip | Home %02d'%motion.HOMES.index(n)]
            o.animation_data.action=source.animation_data.action.copy()
            for fc in o.animation_data.action.fcurves:
                for pt in fc.keyframe_points:
                    if pt.co.x>1: pt.co.x+=lag
                fc.update()
    # Let all four have the same emphasis as the existing cabin and hut.
    for n in wood:
        idx=motion.HOMES.index(n)
        for suffix in ('head','shaft'):
            o=s.objects['arrow/home.'+n+'/'+suffix]
            replace(o,'color',3,214.52,221.7,[(215.26,.99),(217.54,.99),(218.36,.32),(220.9,.32)])
        replace(s.objects['Type | word '+n],'color',3,214.52,221.13,
                [(215.26,1.),(219.88,1.)])
        for part in ('detail','gold','line','rim'):
            replace(s.objects['Home %02d | '%idx+part],'color',3,214.52,221.65,
                    [(215.26,.99),(219.88,.99)])

    # The original hold compares two words. Retire these accents with
    # the other two as all four highlighted tips meet at their mean.
    for n in ('cabin','hut'):
        for o in (s.objects['Compare '+n],s.objects['Type | pair '+n]):
            replace(o,'color',3,217.21,220.2,[(217.60,0)])
    for n in wood:
        o=_new(s,'average '+n,s.objects['Mean light | wood'].data,'Drawing')
        o.color=(*CREAM,1.)
        o.scale=(.00086,)*3
        first,last=tick(216.67),tick(217.77)
        visible(o,[(first,last)])
        keys(o,'color',3,[(216.67,0),(216.93,.99),(217.57,.99),(217.77,0)])
        a=s.objects['arrow/home.'+n+'/head'].matrix_world.translation.copy()
        b=mean.matrix_world.translation.copy()
        times=range(first,last+1)
        u=[max(0,min(1,(f-first-5)/(last-first-7))) for f in times]
        vector(o,'location',list(times),[a.lerp(b,g*g*(3-2*g)) for g in u])
    origin=_new(s,'mean of 12',None,'Drawing')
    origin.location=all12
    origin['members']=', '.join(motion.HOMES)
    mean['members']=', '.join(wood)
    bpy.context.view_layer.update()
    ring(s,mean,CREAM,'mean of 4',217.28,220.32,.0029,1.)
    ring(s,origin,GOLD,'mean of 12',218.13,221.10,.00255,.95)
    caption(s,mean,CREAM,'average of 4',217.58,220.70,(-67,-2),'RIGHT',42)
    caption(s,origin,GOLD,'average of 12',218.18,220.97,(-66,-49),'RIGHT',42)
    for mark,ink,start,stop in [(mean,CREAM,217.62,220.88),(origin,GOLD,218.35,221.44)]:
        lit=_new(s,'center '+mark.name,s.objects['Mean light | wood'].data,'Drawing')
        lit.parent=mark
        lit.color=(*ink,1)
        lit.scale=(.00098,)*3
        visible(lit,[(tick(start),tick(stop))])
        keys(lit,'color',3,[(start,0),(start+.23,1),(stop-.25,1),(stop,0)])

    for name in ('head','shaft'):
        part=s.objects['arrow/step.wood/'+name]
        for path in ('hide_render','hide_viewport'):
            fc=track(part,path,0)
            assert fc.keyframe_points[1].co.y==0
            fc.keyframe_points[1].co.x=tick(218.9)
            fc.update()
        replace(part,'color',3,218.9,221.2,[(219.4,1),(221.,1)])
        for i,c in enumerate(CREAM):
            normal=part.color[i]
            keys(part,'color',i,[(218.9,c),(221.,c),(221.67,normal)])
    s.frame_set(tick(220.))
    assert (s.objects['arrow/step.wood/head'].matrix_world.translation-mean.matrix_world.translation).length<2.e-6
    assert (s.objects['arrow/step.wood/shaft'].matrix_world.translation-all12).length<2.e-6
    s.frame_set(was)
